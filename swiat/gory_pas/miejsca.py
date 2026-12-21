# -*- coding: utf-8 -*-
"""Miejsca Gór-pasa: Obóz pod Przełęczą, Furtka Hali, zagrody czterech potworów, Drzewo Dzwonków, Zębata Skała,
Skalne Wrota, Półka Lawin (jaskinia, nawis, kule śniegu), Brama Kopczyków, Krąg Pasterza z Wielkim Dzwonem,
Brama Lodowca z zapowiedzią Lodowca. Wszystko zaprojektowane dla Gór — bez brył i układów Pustyni."""
import math

from swiat.gory_pas import bryly
from swiat.gory_pas.kontekst import FLAGI, POLE, U, U0


def _osmiokat(s, nazwa, u, v, a, b, kolor, y_wierzch, ry=6.0):
    """Płaska łata o obrysie „zaokrąglonego prostokąta”: dwa skręcone bloki."""
    s.blok(nazwa, (u, y_wierzch - 0.1, v), (2 * a + 4, 0.2, 2 * b - 3), kolor, rot=(0, ry, 0))
    s.blok(nazwa, (u, y_wierzch - 0.1, v), (2 * a - 4, 0.2, 2 * b + 4), kolor, rot=(0, -ry * 1.4, 0))


# =========================================================================== strefa 0: Base Camp
def oboz(s, K):
    rnd = K.rnd
    P = {m["id"]: m for m in K.P["miejsca"]}
    with s.grupa("Oboz/Plac"), s.cechy(kolizja=False, cien=False):
        _osmiokat(s, "Plac obozu", U(30), 0, 22, 19, "go_ubita", 0.08, ry=5)
        _osmiokat(s, "Plac obozu", U(30), 2, 12, 10, "go_ubita_cien", 0.11, ry=-9)
    with s.grupa("Punkty/Przybycie"), s.cechy(cien=False):                 # płyta przybycia ze spiralą (znak krainy)
        pu = P["przybycie"]["u"]
        s.blok("Płyta przybycia", (pu, 0.15, 0), (9.5, 0.3, 9.5), "go_plyta_jasna", rot=(0, 22, 0))
        s.blok("Płyta przybycia", (pu, 0.15, 0), (9.5, 0.3, 9.5), "go_plyta", rot=(0, 67, 0))
        with s.cechy(kolizja=False):
            for i in range(11):
                t = i / 10.0
                a = 2 * math.pi * 1.5 * t
                r = 0.7 + 3.0 * t
                s.blok("Spirala przybycia", (pu + r * math.cos(a), 0.33, r * math.sin(a)), (1.3, 0.1, 0.5), "gr_lod", "Neon",
                       rot=(0, -math.degrees(a) + 90, 0))
    # Kamień Powrotu: granitowy monolit ze śnieżną czapą i runą, na dwóch stopniach
    kp = P["kamien_powrotu"]
    with s.grupa("Punkty/KamienPowrotu"):
        s.blok("Kamień Powrotu stopień", (kp["u"], 0.25, kp["v"]), (7.5, 0.7, 6.5), "go_skala_cien", rot=(0, 14, 0))
        s.blok("Kamień Powrotu stopień", (kp["u"], 0.8, kp["v"]), (5.6, 0.6, 4.8), "go_skala_jasna", rot=(0, -8, 0))
        bryly.menhir(s, rnd, kp["u"], kp["v"], 6.8, 180, szer=3.4, snieg=True, mech=True, runa=True, y0=1.0, nazwa="Kamień Powrotu")
        bryly.kopczyk(s, rnd, kp["u"] + 4.6, kp["v"] + 2.4, 2.0, flaga="go_f1")
    K.zajmij(kp["u"], kp["v"], 5.5)
    # stanowisko jajka: podest 12 × 12 (wierzch 0,5) i gniazdo z kopczyka
    j = P["jajko"]
    with s.grupa("Punkty/StanowiskoJajka"):
        s.blok("Podest jajka", (j["u"], 0.15, j["v"]), (12, 0.7, 12), "go_plyta_jasna", rot=(0, 0, 0))
        s.blok("Podest jajka rant", (j["u"], 0.08, j["v"]), (13.2, 0.5, 13.2), "go_skala_cien")
        for i in range(10):
            a = 2 * math.pi * i / 10.0
            s.blok("Gniazdo kamień", (j["u"] + 3.3 * math.cos(a), 0.85, j["v"] + 3.3 * math.sin(a)), (1.7, rnd.uniform(0.7, 1.1), 1.2),
                   ("gr_granit_jasny", "go_skala", "gr_granit")[i % 3], rot=(rnd.uniform(-8, 8), -math.degrees(a), rnd.uniform(-8, 8)))
        s.walec("Gniazdo wyściółka", (j["u"], 0.62, j["v"]), 2.7, 0.3, "go_siano")
        for dx, dz, f in ((-5.2, -5.2, "go_f2"), (5.2, -5.2, "go_f6")):
            bryly.kopczyk(s, rnd, j["u"] + dx, j["v"] + dz, 1.8, y=0.5, flaga=f)
        for dx, dz in ((-4.6, 4.6), (4.8, 4.2)):
            bryly.wrzos(s, rnd, j["u"] + dx, j["v"] + dz, 0.5, szarotka=True)
    K.zajmij(j["u"], j["v"], 9.0)
    with s.grupa("Oboz/Szalas"):
        bryly.szalas(s, rnd, U(18), -27.5, 0.0, 14, sk=1.3)
        s.blok("Stos drewna", (U(26.5), 0.8, -30.5), (3.2, 1.6, 1.6), "go_bal_jasny", rot=(0, 10, 0))
        s.blok("Stos drewna", (U(26.5), 1.9, -30.5), (2.4, 0.8, 1.5), "go_bal", rot=(0, 16, 0))
    K.zajmij(U(18), -27.5, 8.5)
    with s.grupa("Oboz/Ognisko"):
        ou, ov = U(27), 15.0
        for i in range(7):
            a = 2 * math.pi * i / 7.0
            s.blok("Ognisko kamień", (ou + 1.7 * math.cos(a), 0.3, ov + 1.7 * math.sin(a)), (1.0, 0.7, 0.8), ("gr_granit", "gr_granit_jasny")[i % 2],
                   rot=(0, -math.degrees(a), 0))
        for ry in (20, 85, 140):
            s.walec("Ognisko polano", (ou, 0.45, ov), 0.22, 2.4, "go_bal_ciemny", os="x", rot=(0, ry, 12))
        with s.cechy(kolizja=False, cien=False):
            with s.uklad(pos=(ou, 0.4, ov), obrot=(0, 30, 0)):
                bryly._piramida(s, "Ognisko płomień", 0.0, 1.5, 0.45, 0.45, 0.45, 0.45, ("go_ogien",) * 4, "Neon")
        for a in (200, 290, 20):                                             # ławki z bali
            bx, bz = ou + 4.2 * math.cos(math.radians(a)), ov + 4.2 * math.sin(math.radians(a))
            s.walec("Ławka z bala", (bx, 0.55, bz), 0.5, 3.4, "go_bal", os="x", rot=(0, -a + 90, 0))
    K.zajmij(U(27), 15, 6.0)
    # dolna stacja kolejki linowej (landmark strefy): kamienna podstawa, drewniana wieża, czerwony dach, koło
    with s.grupa("Punkty/Kolejka/Stacja"):
        su, sv = U(42), 27.0
        with s.uklad(pos=(su, 0, sv), obrot=(0, -42, 0)):                    # −Z stacji patrzy na pierwszy słup kolejki
            s.blok("Stacja podstawa", (0, 0.7, 0), (9.5, 1.8, 8.0), "go_skala_jasna")
            s.blok("Stacja podstawa łupek", (0, 1.45, 0), (10.1, 0.4, 8.6), "go_lupek_warstwa")
            s.blok("Stacja peron", (0, 1.85, 0), (8.6, 0.4, 7.2), "go_bal_jasny")
            for dx in (-3.4, 3.4):
                for dz in (-2.6, 2.6):
                    s.belka("Stacja słup", (dx, 1.9, dz), (dx * 0.72, 9.2, dz * 0.7), 0.6, "go_bal", "SmoothPlastic")
            s.blok("Stacja belka", (0, 9.0, 0), (6.4, 0.6, 5.0), "go_bal_ciemny")
            s.dach_dwuspadowy("Stacja dach", (0, 9.3, 0), 8.6, 3.2, 2.6, 0.5, "go_dach", "SmoothPlastic", okap=1.0, kalenica="go_dach_cien")
            s.walec("Stacja koło", (0, 7.6, -1.2), 2.0, 0.5, "go_wagonik", os="x")
            s.walec("Stacja koło oś", (0, 7.6, -1.2), 0.45, 1.3, "go_krem", os="x")
            s.blok("Stacja szyld", (0, 4.6, 3.7), (4.2, 1.4, 0.3), "go_krem")
            s.blok("Stacja szyld pas", (0, 4.6, 3.88), (3.4, 0.4, 0.1), "go_dach")
            for i in range(3):
                s.blok("Stacja schodek", (0, 0.3 + i * 0.5, 4.9 - i * 0.5), (3.6, 0.5, 1.2), "go_skala")
    K.zajmij(U(42), 27, 8.0)
    with s.grupa("Oboz/Ozdoby"):
        bryly.choragiewki(s, rnd, (U(18) + 2, 8.6, -25), (U(38) - 5, 3.0, -26.5), zwis=1.0, n=6)
        s.walec("Maszt chorągiewek", (U(6.5), 4.2, 31), 0.3, 9.0, "go_bal")
        bryly.choragiewki(s, rnd, (U(6.5), 8.5, 31), (U(38.6), 10.6, 26.4), zwis=1.6, n=9)
        bryly.choragiewki(s, rnd, (U(6.5), 8.3, 31), (kp["u"], 7.6, kp["v"]), zwis=0.8, n=4)
        with s.uklad(pos=(U(58), 0, K.os(U(58)) - 6.6), obrot=(0, 8, 0)):   # drogowskaz przy Szlaku
            s.walec("Drogowskaz", (0, 2.3, 0), 0.24, 5.2, "go_bal")
            s.blok("Drogowskaz deska", (1.1, 4.3, 0), (2.8, 0.8, 0.2), "go_krem", rot=(0, 0, 4))
            s.blok("Drogowskaz deska", (-1.0, 3.3, 0), (2.4, 0.7, 0.2), "go_f2", rot=(0, 0, -5))
        for o, v, h in ((9, -32, 9.0), (34, -33, 7.0), (50, -30, 10.0), (60, 31, 8.0), (52, 33, 6.5)):
            bryly.swierk(s, rnd, U(o), v, 0.0, h, pietra=2)
            K.zajmij(U(o), v, 2.6)
        for o, v in ((12, 9), (47, -11), (55, 14), (40, 10)):
            bryly.wrzos(s, rnd, U(o), v, szarotka=True)
        for o, v, r in ((47, 33.5, 1.6), (8.5, -21, 1.8), (62, -33, 1.4)):
            bryly.glaz(s, rnd, U(o), v, r, mech="gr_mech_jasny")


# =========================================================================== przejście 1: Furtka Hali
def furtka_hali(s, K):
    rnd = K.rnd
    u = U(76)
    with s.grupa("Przejscia/FurtkaHali"):
        for zn in (-1, 1):
            pts = [(u + rnd.uniform(-1.2, 1.2), zn * v) for v in (10.5, 17, 24, 31, 37.5)]
            bryly.murek(s, rnd, pts, wys=1.5, grub=1.5)
            with s.uklad(pos=(u, 0, zn * 9.6), obrot=(0, 90 if zn > 0 else -90, 0)):
                s.walec("Furtka słup", (0, 4.2, 0), 0.5, 9.0, "go_bal")
                s.blok("Furtka słup głowica", (0, 8.9, 0), (1.5, 0.5, 1.5), "go_bal_ciemny")
                s.blok("Furtka ramię", (1.1, 7.6, 0), (2.8, 0.36, 0.36), "go_bal_ciemny")
                s.blok("Furtka wstążka", (2.2, 7.1, 0), (0.16, 0.7, 0.16), "gr_sznur")
                bryly.dzwon(s, 2.2, 6.85, 0, 0.95)
                s.blok("Furtka kamień", (0, 0.5, 0), (2.4, 1.4, 2.4), "go_skala_cien", rot=(0, 20, 0))
            bryly.choragiewki(s, rnd, (u, 8.6, zn * 9.9), (u + rnd.uniform(-1, 1), 2.0, zn * 30), zwis=0.9, n=7)


# =========================================================================== zagrody potworów
def _obwod(K, st, da, db, n):
    (uc, vc), (a, b) = st["srodek"], st["polosie"]
    return [(uc + (a + da) * math.cos(2 * math.pi * i / n), vc + (b + db) * math.sin(2 * math.pi * i / n)) for i in range(n)]


def _znak_zagrody(s, K, rnd, sid, u, v, i):
    """Znak na obrzeżu zagrody, 3–4 st wysokości, stoi poza kołem walki (≥ 13,6 st od węzłów). Zwraca True, gdy stanął."""
    o = u - U0
    if K.od_wezla(u, v) < 13.6 or abs(v) > POLE - 2.0 or abs(v - K.os(u)) < 6.2 or 482 < o < 506 or 806 < o < 830:
        return False
    if not K.wolne(u, v, 1.6, wys=1.0, od_szlaku=5.0):
        return False
    if sid == "hala":                                                     # palik z dzwonkiem i czerwoną wstążką
        ry = 90 if v < K.os(u) else -90                                   # ramię od Szlaku
        bryly.slup_dzwonka(s, rnd, u, v, wys=3.9, ry=ry, dzwonek=0.5)
        s.blok("Palik zagrody kamień", (u, 0.3, v), (1.5, 0.7, 1.3), "go_skala_jasna", rot=(0, rnd.uniform(0, 90), 0))
    elif sid == "nory":
        bryly.kopczyk(s, rnd, u, v, 3.2, flaga=FLAGI[i % len(FLAGI)])
    elif sid == "przelecz":
        bryly.kopczyk(s, rnd, u, v, 3.6, flaga=FLAGI[(i + 2) % len(FLAGI)], snieg=True)
    else:                                                                 # Półka Lawin: tyczka lawinowa w czerwono-białe pasy
        with s.uklad(pos=(u, 0.0, v), obrot=(rnd.uniform(-5, 5), rnd.uniform(0, 360), rnd.uniform(-5, 5))):
            for k in range(4):
                s.walec("Tyczka lawinowa", (0, 0.5 + k * 1.0, 0), 0.2, 1.02, ("gr_sznur", "go_snieg")[k % 2])
            with s.cechy(kolizja=False, cien=False):
                s.klin("Tyczka lawinowa flaga", (0, 3.9, 0.6), (0.1, 0.9, 1.2), "gr_sznur", rot=(180, 0, 0))
        s.kula("Tyczka lawinowa zaspa", (u, -0.5, v), 2.2, "go_snieg")
    K.zajmij(u, v, 1.9)
    return True


# podłoga zagrody ma kontrastować z potworem: (środek, obrzeże)
PODLOGI = {"hala": ("go_wybieg", "go_wybieg_cien"),                    # Bellhorn Ram (liliowy granit) → wydeptany wybieg
           "nory": ("go_darn", "go_darn_cien"),                          # Cragtooth Marmot (liliowy, ciemny) → soczysta darń
           "przelecz": ("go_firn", "go_lupek_cien"),                     # Windcairn (liliowy, ciemny) → jasny firn
           "polka": ("go_lod_ciemny_grunt", "go_lod_ciemny_grunt_cien")}  # Rimebeard Yeti (biały) → ciemny lód


def zagrody(s, K):
    """Zagroda leży po JEDNEJ stronie Szlaku (pętla potworów 36–44 × 24–25 st); druga strona zostaje na wysokie rzeczy.
    W promieniu 12 od węzłów pętli nic wyższego niż 1,6 — obrzeża są niskie; czytelność z kamery gracza dają podłoga
    w kolorze kontrastującym z potworem i cztery znaki 3–4 st na obrzeżu, już poza kołem walki (szkic 2)."""
    rnd = K.rnd
    licz = {"znaki": 0}
    for st in K.P["strefy"]:
        sid, (uc, vc), (a, b) = st["podbiom"], st["srodek"], st["polosie"]
        strona = -1 if vc < 0 else 1
        with s.grupa("Zagrody/" + st["id"]):
            podloga, obrzeze = PODLOGI[sid]
            with s.cechy(kolizja=False, cien=False):
                _osmiokat(s, "Zagroda obrzeże", uc, vc, a + 4.5, b + 4.0, obrzeze, 0.07, ry=7 * strona)
                _osmiokat(s, "Zagroda podłoga", uc, vc, a + 2.5, b + 2.2, podloga, 0.12, ry=7 * strona)
                if sid == "polka":                                        # pęknięcia w lodzie
                    for i in range(7):
                        x, z = uc + rnd.uniform(-a, a) * 0.75, vc + rnd.uniform(-b, b) * 0.6
                        s.blok("Zagroda pęknięcie lodu", (x, 0.15, z), (rnd.uniform(5, 10), 0.1, 0.4), "go_lod", rot=(0, rnd.uniform(0, 180), 0))
                elif sid == "przelecz":                                   # smugi wiatru na firnie
                    for i in range(5):
                        x, z = uc + rnd.uniform(-a, a) * 0.7, vc + rnd.uniform(-b, b) * 0.6
                        s.blok("Zagroda smuga firnu", (x, 0.15, z), (rnd.uniform(6, 11), 0.1, 0.7), "go_firn_cien", rot=(0, 14, 0))
                elif sid == "hala":                                       # siano rozrzucone po wybiegu
                    for i in range(5):
                        x, z = uc + rnd.uniform(-a, a) * 0.75, vc + rnd.uniform(-b, b) * 0.6
                        s.blok("Zagroda siano", (x, 0.15, z), (rnd.uniform(2.5, 4.5), 0.1, rnd.uniform(1.5, 2.6)), "go_siano", rot=(0, rnd.uniform(0, 180), 0))
            # cztery znaki poza kołem walki: dwa zewnętrzne naroża i dwa końce zagrody
            for i, (du, dv) in enumerate(((-(a + 5.5), b + 7.5), (a + 5.5, b + 7.5), (-(a + 13.6), 2.0), (a + 13.6, 2.0))):
                if _znak_zagrody(s, K, rnd, sid, uc + du, vc + strona * dv, i + int(uc)):
                    licz["znaki"] += 1
            obw = _obwod(K, st, 6.5, 5.5, 18)
            if sid == "hala":                                             # murek na sucho z przerwami
                kaw, n = [], 0
                for i, (x, z) in enumerate(obw + obw[:1]):
                    blisko = abs(z - K.os(x)) < 7.0 or abs(z) > POLE - 1.0 or i % 9 == 4
                    if blisko:
                        if len(kaw) > 1:
                            bryly.murek(s, rnd, kaw, wys=1.0)
                            n += 1
                        kaw = []
                    else:
                        kaw.append((x + rnd.uniform(-0.5, 0.5), z + rnd.uniform(-0.5, 0.5)))
                if len(kaw) > 1:
                    bryly.murek(s, rnd, kaw, wys=1.0)
            elif sid == "nory":                                           # niskie głazy na obwodzie + kopce nor z ziemi
                for i, (x, z) in enumerate(obw):
                    if abs(z - K.os(x)) < 7.0 or abs(z) > POLE - 1.5 or i % 5 == 2:
                        continue
                    bryly.glaz(s, rnd, x + rnd.uniform(-1, 1), z + rnd.uniform(-1, 1), rnd.uniform(0.9, 1.3), wys=rnd.uniform(0.9, 1.2),
                               odlamki=i % 2, pochyl=10, mech="gr_mech_jasny" if i % 3 == 0 else None)
                for i in range(6):                                        # nory: kopiec ziemi z ciemnym otworem
                    aa = 2 * math.pi * (i + 0.5) / 6.0
                    x, z = uc + a * 0.55 * math.cos(aa) + rnd.uniform(-2, 2), vc + b * 0.5 * math.sin(aa) + rnd.uniform(-1.5, 1.5)
                    if abs(z - K.os(x)) < 6.0:
                        continue
                    s.kula("Nora kopiec", (x, -0.55, z), 3.4, "go_ziemia")
                    with s.cechy(kolizja=False, cien=False):
                        s.walec("Nora otwór", (x + 0.25, 1.13, z + 0.2), 0.78, 0.12, "go_jama", rot=(rnd.uniform(-12, 12), 0, rnd.uniform(-12, 12)))
            elif sid == "przelecz":                                       # stojące płyty łupka (wiatrochrony) i zaspy
                for i, (x, z) in enumerate(obw):
                    if abs(z - K.os(x)) < 7.0 or abs(z) > POLE - 1.5 or i % 6 == 1:
                        continue
                    ry = -math.degrees(2 * math.pi * i / 18.0)
                    s.blok("Płyta łupka", (x, 0.5, z), (0.5, rnd.uniform(1.3, 1.7), rnd.uniform(2.2, 3.2)), ("go_lupek_warstwa", "gr_granit", "go_skala_przel_cien")[i % 3],
                           rot=(rnd.uniform(-6, 6), ry + rnd.uniform(-12, 12), rnd.uniform(-14, 14)))
                for i in range(3):
                    x, z = uc + rnd.uniform(-a, a) * 0.6, vc + rnd.uniform(-b, b) * 0.5
                    bryly.kopczyk(s, rnd, x, z, 1.3)
            else:                                                         # Półka Lawin: zaspy na obwodzie
                for i, (x, z) in enumerate(obw):
                    if abs(z - K.os(x)) < 7.0 or abs(z) > POLE - 1.5 or i % 4 == 3:
                        continue
                    s.kula("Zaspa", (x, -0.7, z), rnd.uniform(3.4, 4.2), "go_snieg")
            for du, dv in st["dom"]["pts"]:                               # „domy” potworów po stronie ściany / urwiska
                if sid == "hala":                                         # niskie (≤ 1,6): legowisko z siana i koryto
                    s.walec("Legowisko z siana", (du, 0.3, dv), 2.0, 0.7, "go_siano")
                    s.walec("Legowisko z siana", (du + 0.4, 0.75, dv - strona * 0.3), 1.3, 0.4, "go_siano_pas")
                    s.blok("Koryto", (du + 3.6, 0.5, dv), (1.1, 1.0, 2.8), "go_bal", rot=(0, rnd.uniform(-20, 20), 0))
                elif sid == "nory":
                    s.kula("Nora kopiec", (du, -1.0, dv), 4.8, "go_ziemia")
                    with s.cechy(kolizja=False, cien=False):
                        s.walec("Nora otwór", (du, 0.55, dv - strona * 1.95), 0.85, 0.3, "go_jama", os="z")
                elif sid == "przelecz":
                    bryly.kopczyk(s, rnd, du, dv, 1.25)
                K.zajmij(du, dv, 3.0)
        licz[sid] = licz.get(sid, 0) + 1
    return licz


# =========================================================================== strefa 1: Drzewo Dzwonków
def drzewo_dzwonkow(s, K):
    rnd = K.rnd
    L = next(z for z in K.P["punkty_orientacyjne"] if z["id"] == "drzewo_dzwonkow")
    x, z = L["u"], L["v"]
    with s.grupa("Punkty/DrzewoDzwonkow"):
        for i, (w, h) in enumerate(((8.4, 1.0), (6.4, 0.9), (4.6, 0.8))):   # cokół z płaskich głazów
            s.blok("Drzewo Dzwonków cokół", (x, 0.3 + i * 0.8, z), (w, h, w * 0.86), ("go_skala_cien", "go_skala", "go_skala_jasna")[i],
                   rot=(rnd.uniform(-2, 2), 17 + i * 31, rnd.uniform(-2, 2)))
        with s.uklad(pos=(x, 2.3, z), obrot=(2.5, 0, -2.0)):
            s.walec("Drzewo Dzwonków maszt", (0, 7.6, 0), 0.55, 15.6, "go_bal")
            for y, dl, ry, sk in ((6.0, 10.0, 12, 1.15), (9.3, 7.6, 74, 1.0), (12.2, 5.4, 133, 0.85)):
                with s.uklad(pos=(0, y, 0), obrot=(0, ry, 0)):
                    s.blok("Drzewo Dzwonków poprzeczka", (0, 0, 0), (dl, 0.42, 0.42), "go_bal_ciemny")
                    for zn in (-1, 1):
                        s.blok("Drzewo Dzwonków wstążka", (zn * (dl / 2.0 - 0.4), -0.45, 0), (0.16, 0.6, 0.16), "gr_sznur")
                        bryly.dzwon(s, zn * (dl / 2.0 - 0.4), -0.7, 0, sk, serce=(y < 7 and zn > 0))
            s.blok("Drzewo Dzwonków daszek", (0, 15.6, 0), (2.6, 0.4, 2.6), "go_dach", rot=(0, 45, 0))
            bryly._piramida(s, "Drzewo Dzwonków daszek", 15.8, 1.6, 1.5, 1.5, 1.5, 1.5, ("go_dach", "go_dach_cien", "go_dach", "go_dach_cien"))
            bryly.dzwon(s, 0, 15.2, 1.0, 0.8)
        for k, (dx, dz) in enumerate(((-13, -5.5), (-9, 8.2), (4, 9.2), (13, 3.5), (11, -7))):
            px, pz = x + dx, min(z + dz, POLE - 0.8)
            s.walec("Drzewo Dzwonków kołek", (px, 1.1, pz), 0.2, 2.8, "go_bal_ciemny")
            bryly.choragiewki(s, rnd, (x + 0.3, 17.2, z - 0.4), (px, 2.4, pz), zwis=1.4, n=8, nazwa="Drzewo Dzwonków flagi", k0=k)
        bryly.bela_siana(s, rnd, x - 6.5, z + 5.5)
        bryly.bela_siana(s, rnd, x + 7.0, z + 6.0, ry=70)
    K.zajmij(x, z, 6.5)


# =========================================================================== strefa 2: Zębata Skała
def zebata_skala(s, K):
    rnd = K.rnd
    L = next(z for z in K.P["punkty_orientacyjne"] if z["id"] == "zebata_skala")
    with s.grupa("Punkty/ZebataSkala"), s.uklad(pos=(L["u"], 0, L["v"]), obrot=(0, -24, 0)):
        s.blok("Zębata Skała", (0, 4.0, -1.5), (13.5, 9.5, 9.5), "go_skala", rot=(4, 0, -5))
        s.blok("Zębata Skała", (-7.2, 2.6, -0.4), (6.4, 6.6, 7.5), "go_skala_cien", rot=(0, 20, 12))
        s.blok("Zębata Skała", (7.0, 2.2, 0.2), (5.8, 5.6, 6.8), "go_skala_jasna", rot=(0, -15, -11))
        s.blok("Zębata Skała czoło", (0, 10.6, 1.4), (9.6, 4.6, 7.0), "go_skala_jasna", rot=(-9, 0, 3))
        s.blok("Zębata Skała łupek", (0, 8.4, 1.9), (10.4, 0.7, 7.2), "go_lupek_warstwa", rot=(-6, 0, 2))
        s.blok("Zębata Skała policzek", (-3.6, 6.2, 2.6), (3.6, 3.4, 3.0), "go_skala", rot=(8, 18, 10))
        s.blok("Zębata Skała policzek", (3.7, 6.0, 2.7), (3.4, 3.2, 3.0), "go_skala_cien", rot=(6, -20, -12))
        for zn in (-1, 1):                                                 # dwa kryształowe „siekacze” pod nawisem
            s.blok("Zębata Skała siekacz", (zn * 0.98, 5.5, 4.55), (1.7, 4.4, 1.0), "gr_lod", "Neon", rot=(-5, 0, zn * 2.5))
            s.blok("Zębata Skała oko", (zn * 2.5, 11.3, 4.95), (1.3, 0.9, 0.4), "go_jama", rot=(-9, 0, zn * 14))
            s.blok("Zębata Skała ucho", (zn * 3.7, 13.4, 0.2), (1.9, 1.9, 1.5), "go_skala_cien", rot=(0, 0, zn * 16))
        s.blok("Zębata Skała nos", (0, 9.4, 5.0), (1.5, 1.0, 0.5), "go_jama", rot=(-9, 0, 0))
        s.blok("Zębata Skała mech", (0.4, 13.1, 0.8), (7.6, 0.5, 5.2), "gr_mech_jasny", rot=(-9, 6, 3))
        for dx, dz, r in ((-5.5, 5.6, 1.5), (5.2, 5.9, 1.3), (-9.5, 3.5, 1.9), (9.6, 3.2, 1.6), (1.8, 7.4, 1.0), (-2.6, 7.2, 0.9)):
            bryly.glaz(s, rnd, dx, dz, r, odlamki=0, mech="gr_mech_jasny" if r > 1.4 else None)
        for dx, dz in ((-11.5, 5.5), (11.0, 6.5)):
            bryly.kosowka(s, rnd, dx, dz, sk=1.0)
        with s.cechy(kolizja=False, cien=False):
            for dx in (-6.9, 6.6):
                s.walec("Nora otwór", (dx, 1.5, 3.5), 0.95, 0.3, "go_jama", os="z")
    K.zajmij(L["u"], L["v"], 13.0)


# =========================================================================== przejście 3: Skalne Wrota
def _plyta_wrot(s, rnd, u, vc, wys, grub, dl, pochyl, skret, kolor, snieg=True):
    """Jedna wielka płyta łupka Skalnych Wrót, pochylona ku Szlakowi (góra bliżej osi pasa); spód 1,2 st pod gruntem."""
    zn = -1.0 if vc < 0 else 1.0
    th = math.radians(pochyl)
    yc = wys / 2.0 * math.cos(th) + grub / 2.0 * math.sin(th) - 1.2
    with s.uklad(pos=(u, yc, vc), obrot=(-zn * pochyl, skret, 0)):
        s.blok("Skalne Wrota płyta", (0, 0, 0), (dl, wys, grub), kolor)
        k = rnd.choice((-1, 1))                                           # wyszczerbiony wierzch: dwa stopnie różnej wysokości
        s.blok("Skalne Wrota płyta", (k * dl * 0.22, wys / 2.0 + wys * 0.05, 0), (dl * 0.52, wys * 0.14, grub * 0.92), kolor, rot=(0, 0, k * 5))
        s.blok("Skalne Wrota płyta", (-k * dl * 0.3, wys / 2.0 + wys * 0.015, 0), (dl * 0.3, wys * 0.07, grub * 0.8), "go_skala_jasna", rot=(0, 0, -k * 8))
        # ciemna warstwa łupka po zewnętrznej stronie (szczelina między płytami) i dwie żyły na licu od strony Szlaku
        s.blok("Skalne Wrota łupek", (0, -wys * 0.03, zn * (grub / 2.0 + 0.3)), (dl * 0.94, wys * 0.9, 0.6), "go_lupek_warstwa")
        for j in range(2):
            s.blok("Skalne Wrota żyła", (rnd.uniform(-0.2, 0.2) * dl, wys * (-0.2 + 0.36 * j), -zn * (grub / 2.0 + 0.06)),
                   (dl * rnd.uniform(0.45, 0.8), rnd.uniform(0.5, 0.9), 0.12), "go_lupek_warstwa", rot=(0, 0, rnd.uniform(-7, 7)))
        if snieg:
            s.blok("Skalne Wrota śnieg", (k * dl * 0.22, wys / 2.0 + wys * 0.12 + 0.2, 0), (dl * 0.46, 0.6, grub * 1.04), "go_snieg", rot=(0, 0, k * 5))


def skalne_wrota(s, K):
    """Skalne Wrota (szkic 2): po obu stronach Szlaku wachlarz wielkich płyt łupka opartych o siebie i pochylonych ku
    przejściu; nad Szlakiem zaklinowany głaz (spód ≥ 12,5 st). Bez ostrosłupów — ma być skała, nie piramida."""
    rnd = K.rnd
    u = U(494)
    # (środek v, wysokość, grubość, długość wzdłuż pasa, pochylenie ku Szlakowi, skręt, przesunięcie u, kolor)
    lewe = ((-10.0, 21.0, 4.4, 13.0, 15, 3, 0.0, "go_skala_cien"), (-16.6, 28.0, 5.0, 16.0, 8, -5, 1.6, "go_skala"),
            (-22.6, 21.5, 5.0, 14.0, 20, 6, -1.6, "go_skala_jasna"), (-28.6, 15.5, 5.0, 15.5, 28, -4, 1.0, "go_skala_cien"),
            (-33.6, 10.0, 4.4, 12.0, 36, 5, -0.6, "go_skala"))
    prawe = ((9.7, 18.5, 4.6, 12.0, 13, -3, 0.6, "go_skala"), (16.8, 24.0, 5.2, 15.0, 9, 5, -1.2, "go_skala_cien"),
             (23.2, 17.0, 5.0, 13.5, 23, -7, 1.6, "go_skala_jasna"), (30.0, 11.5, 5.0, 14.5, 33, 3, 0.0, "go_skala"))
    with s.grupa("Przejscia/SkalneWrota"):
        for i, (vc, wys, grub, dl, pochyl, skret, du, kolor) in enumerate(lewe + prawe):
            _plyta_wrot(s, rnd, u + du, vc, wys, grub, dl, pochyl, skret, kolor, snieg=i not in (4, 8))
        # zaklinowany głaz nad przejściem + mniejszy kamień i czapa śniegu
        s.blok("Zaklinowany głaz", (u + 0.4, 18.1, 0.2), (8.6, 7.0, 11.4), "gr_granit_jasny", rot=(7, 10, -5))
        s.blok("Zaklinowany głaz", (u - 1.2, 21.6, -1.8), (5.4, 3.4, 5.6), "go_skala_cien", rot=(-9, 35, 6))
        s.blok("Zaklinowany głaz łupek", (u + 0.4, 16.6, 0.2), (8.7, 0.7, 11.5), "go_lupek_warstwa", rot=(7, 10, -5))
        with s.cechy(kolizja=False):
            s.blok("Zaklinowany głaz śnieg", (u + 0.9, 21.9, 1.4), (7.0, 0.7, 6.4), "go_snieg", rot=(7, 10, -5))
        for zn in (-1, 1):                                                 # odłamki u stóp płyt (poza Szlakiem)
            bryly.glaz(s, rnd, u - 8.5, zn * 8.4, 1.5, mech="gr_mech_jasny")
            bryly.glaz(s, rnd, u + 9.0, zn * 8.8, 1.2, snieg=True)
            s.blok("Skalne Wrota odłamek", (u + zn * 6.0, 1.0, zn * 37.0), (6.0, 4.0, 3.0), "go_skala_cien", rot=(zn * 8, zn * 20, 6))
        bryly.choragiewki(s, rnd, (u - 6.0, 19.6, -5.6), (u - 5.8, 17.6, 5.8), zwis=1.4, n=9, nazwa="Skalne Wrota flagi")
    K.zajmij(u, -22.0, 16.0)
    K.zajmij(u, 21.0, 15.0)


# =========================================================================== strefa 4: Półka Lawin
def polka_lawin(s, K):
    """Jaskinia Sopli w lewej ścianie pod nawisem śniegu, wielkie kule śniegu i połamane świerki."""
    rnd = K.rnd
    L = next(z for z in K.P["punkty_orientacyjne"] if z["id"] == "jaskinia")
    x = L["u"]
    h1 = K.tarasy(x)[0]
    with s.grupa("Punkty/JaskiniaSopli"):
        s.blok("Jaskinia wnętrze", (x, 5.4, -38.35), (14.0, 11.0, 1.0), "go_jaskinia")
        s.blok("Jaskinia głąb", (x + 0.6, 4.4, -38.0), (9.0, 8.4, 0.5), "go_jaskinia_glab")
        s.blok("Jaskinia węgar", (x - 8.2, 5.6, -37.4), (4.0, 12.4, 3.0), "gr_granit", rot=(0, 8, -7))
        s.blok("Jaskinia węgar", (x + 8.4, 5.2, -37.3), (4.4, 11.6, 3.2), "gr_granit_jasny", rot=(0, -6, 8))
        s.blok("Jaskinia nadproże", (x, 11.9, -37.2), (19.5, 3.0, 3.4), "gr_granit", rot=(0, 2, -3))
        s.blok("Jaskinia łupek", (x, 10.2, -36.9), (16.5, 0.6, 3.2), "go_lupek_warstwa", rot=(0, 1, -3))
        with s.cechy(kolizja=False):
            for dx, dl, gr in ((-6.2, 2.2, 1.1), (-4.2, 3.6, 1.3), (-2.0, 2.0, 0.9), (0.2, 4.4, 1.5), (2.4, 2.6, 1.1), (4.4, 3.4, 1.2), (6.3, 1.8, 0.9)):
                bryly.sopel(s, rnd, x + dx, 10.1 - dx * 0.05, -36.4, gr, dl)
            for dx, r in ((-5.5, 1.7), (5.6, 1.5)):                        # dolne „kły” z lodu
                with s.uklad(pos=(x + dx, 0.0, -36.6)):
                    bryly._piramida(s, "Jaskinia kieł", 0.0, 2.6, r / 2, r / 2, r / 2, r / 2, ("go_lod", "go_lod", "go_lod_ciemny", "go_lod"))
        # nawis śniegu nad jaskinią (wyżej niż 12, wysunięty nad skraj pola)
        s.blok("Nawis śniegu", (x, h1 + 1.6, -38.6), (27.0, 3.6, 11.0), "go_snieg", rot=(0, 2, -2))
        s.klin("Nawis śniegu wspornik", (x, h1 - 1.4, -35.5), (25.0, 2.6, 5.0), "go_snieg_cien", rot=(180, 2, 0))
        with s.cechy(kolizja=False, cien=False):
            for i in range(7):
                s.kula("Nawis śniegu kłąb", (x - 12 + i * 4.0 + rnd.uniform(-0.8, 0.8), h1 + 0.6 + rnd.uniform(-0.4, 0.6), -33.9), rnd.uniform(2.2, 2.8), "go_snieg")
            for dx, dl in ((-10.5, 2.4), (-3.5, 3.2), (4.5, 2.6), (11.0, 2.0)):
                bryly.sopel(s, rnd, x + dx, h1 - 1.3, -33.6, 1.0, dl)
    K.zajmij(x, -36, 9.0)
    n = 0
    with s.grupa("Polka/KuleSniegu"):
        for o, v, d in ((722, -26, 6.5), (731, 24, 5.0), (742, 30, 8.0), (792, -27, 7.5), (800, 22, 5.5), (778, 31, 6.5), (716, 31, 4.0)):
            if K.wolne(U(o), v, d / 2.0 - 0.5, wys=d):
                s.kula("Kula śniegu", (U(o), d * 0.42, v), d, "go_snieg")
                s.kula("Kula śniegu", (U(o) + d * 0.5, d * 0.2, v + d * 0.35), d * 0.45, "go_snieg_cien")
                K.zajmij(U(o), v, d / 2.0 + 1.0)
                n += 1
    with s.grupa("Polka/PolamaneSwierki"):
        for o, v, ry in ((726, 33, 100), (787, -31, 90), (806, 31, 80), (735, -31, 270)):
            if not K.wolne(U(o), v, 1.5, wys=3.0):
                continue
            s.walec("Złamany świerk pień", (U(o), 1.1, v), 0.5, 2.8, "go_bal_ciemny")
            with s.uklad(pos=(U(o), 0.9, v), obrot=(0, ry, 0)):
                s.walec("Złamany świerk kłoda", (0, 0, 3.0), 0.42, 5.0, "go_bal", os="z", rot=(-8, 0, 0))
                with s.uklad(pos=(0, 0.6, 5.0), obrot=(84, 0, 0)):
                    bryly._piramida(s, "Złamany świerk korona", 0.0, 5.5, 1.5, 1.5, 1.5, 1.5, ("go_igly", "go_igly_ciemne", "go_igly", "go_igly_jasne"))
                s.blok("Złamany świerk śnieg", (0, 1.8, 6.6), (2.0, 0.5, 3.4), "go_snieg", rot=(0, 10, 0))
            K.zajmij(U(o), v, 3.0)
    return n


# =========================================================================== przejście 5: Brama Kopczyków
def brama_kopczykow(s, K):
    rnd = K.rnd
    u = U(818)
    with s.grupa("Przejscia/BramaKopczykow"):
        tops = []
        for zn, wys in ((-1, 11.5), (1, 9.8)):
            y = bryly.kopczyk(s, rnd, u + zn * 0.8, zn * 19.5, wys, snieg=True, nazwa="Wielki kopczyk")
            s.walec("Wielki kopczyk maszt", (u + zn * 0.8, y + 2.6, zn * 19.5), 0.3, 5.6, "go_bal")
            s.kula("Wielki kopczyk gałka", (u + zn * 0.8, y + 5.5, zn * 19.5), 0.9, "gr_braz")
            tops.append((u + zn * 0.8, y + 5.0, zn * 19.5))
            bryly.kopczyk(s, rnd, u + zn * 3.0 - 4, zn * 29.5, 4.6, snieg=True, flaga="go_f5" if zn < 0 else "go_f6")
            bryly.glaz(s, rnd, u + 4.5, zn * 26.0, 1.8, snieg=True)
            bryly.choragiewki(s, rnd, tops[-1], (u + zn * 3.0 - 4, 5.2, zn * 29.5), zwis=0.8, n=5)
        bryly.choragiewki(s, rnd, tops[0], tops[1], zwis=2.0, n=15, nazwa="Brama Kopczyków flagi")


# =========================================================================== strefa 5: Krąg Pasterza
def krag_pasterza(s, K):
    rnd = K.rnd
    cu, cv = K.P["straznik"]["arena"]["srodek"]
    with s.grupa("Krag/Posadzka"), s.cechy(cien=False):
        for ry in (4, 34, 64):                                             # posadzka z płyt łupka: dwunastokąt z trzech bloków
            s.blok("Posadzka Kręgu", (cu, 0.05, cv), (47, 0.5, 47), "go_plyta", rot=(0, ry, 0))
        with s.cechy(kolizja=False):
            # szkic 2: jasna, wzorzysta posadzka — ciemnogranitowy Strażnik ma się od niej odcinać
            for ry in (19, 49, 79):
                s.blok("Posadzka Kręgu jasna", (cu, 0.34, cv), (38.0, 0.14, 38.0), "go_arena", rot=(0, ry, 0))
            for i in range(12):                                            # dwanaście ciemnych promieni z łupka
                a = 2 * math.pi * (i + 0.5) / 12.0
                s.blok("Posadzka Kręgu promień", (cu + 16.6 * math.cos(a), 0.44, cv + 16.6 * math.sin(a)), (3.6, 0.1, 1.2), "go_plyta",
                       rot=(0, -math.degrees(a), 0))
            for ry in (4, 49):
                s.blok("Posadzka Kręgu środek", (cu, 0.44, cv), (20.0, 0.1, 20.0), "go_arena_cien", rot=(0, ry, 0))
            for i in range(30):                                            # spirala z kamieni — znak krainy
                t = i / 29.0
                a = 2 * math.pi * 1.9 * t + 0.6
                r = 1.6 + 8.4 * t
                s.blok("Spirala Kręgu", (cu + r * math.cos(a), 0.54, cv + r * math.sin(a)), (1.6 + 0.4 * t, 0.1, 1.0 + 0.2 * t),
                       "go_plyta" if i % 5 else "gr_lod", "SmoothPlastic", rot=(0, -math.degrees(a) + 90 + 12, 0))
            for i in range(12):                                            # mech w fugach na brzegu
                a = 2 * math.pi * i / 12.0 + 0.2
                s.blok("Posadzka Kręgu mech", (cu + 21.8 * math.cos(a), 0.42, cv + 21.8 * math.sin(a)), (rnd.uniform(2.5, 4.5), 0.1, 0.7), "gr_mech_jasny",
                       rot=(0, -math.degrees(a) + rnd.uniform(-25, 25), 0))
    with s.grupa("Krag/Menhiry"):
        katy = [(34, 9.5, True), (63, 7.5, False), (96, 11.0, False), (127, 8.0, True), (153, 10.0, False),
                (207, 8.5, False), (236, 11.5, True), (266, 7.8, False), (297, 10.5, False), (326, 8.6, True)]
        for i, (kat, wys, runa) in enumerate(katy):
            a = math.radians(kat)
            x, z = cu + 30.0 * math.cos(a), cv + 30.0 * math.sin(a)
            bryly.menhir(s, rnd, x, z, wys, math.degrees(math.atan2(cu - x, cv - z)), szer=rnd.uniform(2.6, 3.4), snieg=i % 2 == 0,
                         mech=i % 3 == 1, runa=runa)
            K.zajmij(x, z, 2.5)
        for kat in (48, 111, 140, 221, 251, 311):
            a = math.radians(kat)
            bryly.kopczyk(s, rnd, cu + 31.5 * math.cos(a), cv + 31.5 * math.sin(a), rnd.uniform(2.2, 3.4), y=0.2, snieg=True)
    with s.grupa("Krag/KamienneOwce"):
        for kat, r, sk in ((128, 20.5, 1.15), (228, 21.0, 1.0), (318, 20.0, 1.25)):
            a = math.radians(kat)
            x, z = cu + r * math.cos(a), cv + r * math.sin(a)
            with s.uklad(pos=(0, 0.3, 0)):
                bryly.owca(s, rnd, x, z, math.degrees(math.atan2(cu - x, cv - z)) + rnd.uniform(-25, 25), sk=sk)
    # Wielki Dzwon na drewnianej wieży — na pierwszym tarasie lewej ściany, nad areną
    L = next(z for z in K.P["punkty_orientacyjne"] if z["id"] == "dzwonnica")
    h1 = K.tarasy(L["u"])[0]
    with s.grupa("Punkty/WielkiDzwon"), s.uklad(pos=(L["u"], h1 + 0.4, L["v"]), obrot=(0, 14, 0)):
        s.blok("Dzwonnica podstawa", (0, 0.6, 0), (10.5, 1.6, 10.5), "go_skala_jasna")
        s.blok("Dzwonnica podstawa łupek", (0, 1.5, 0), (11.2, 0.4, 11.2), "go_lupek_warstwa")
        for dx in (-1, 1):
            for dz in (-1, 1):
                s.belka("Dzwonnica noga", (dx * 4.4, 1.4, dz * 4.4), (dx * 3.0, 20.0, dz * 3.0), 0.9, "go_bal", "SmoothPlastic")
        for y, a in ((7.0, 4.0), (13.5, 3.5), (20.0, 3.1)):
            for ry in (0, 90):
                with s.uklad(obrot=(0, ry, 0)):
                    for zn in (-1, 1):
                        s.blok("Dzwonnica rygiel", (0, y, zn * a), (2 * a + 0.8, 0.6, 0.6), "go_bal_ciemny")
        for dx in (-1, 1):
            for dz in (-1, 1):
                s.walec("Dzwonnica słupek", (dx * 3.1, 23.0, dz * 3.1), 0.36, 5.6, "go_bal")
        s.blok("Dzwonnica okap", (0, 25.9, 0), (9.4, 0.5, 9.4), "go_dach_cien")
        bryly._piramida(s, "Dzwonnica dach", 26.1, 6.2, 4.4, 4.4, 4.4, 4.4, ("go_dach", "go_dach_cien", "go_dach", "go_dach_cien"))
        s.blok("Dzwonnica śnieg", (0, 31.4, 0), (2.4, 1.6, 2.4), "go_snieg", rot=(0, 45, 0))
        s.blok("Dzwonnica jarzmo", (0, 25.2, 0), (6.6, 0.8, 0.8), "go_bal_ciemny")
        bryly.dzwon(s, 0, 25.0, 0, 2.8, serce=True, nazwa="Wielki Dzwon")
        s.blok("Wielki Dzwon wstążka", (0, 24.4, 0.55), (0.5, 1.6, 0.2), "gr_sznur")


# =========================================================================== strefa 6: Brama Lodowca
def brama_lodowca(s, K):
    rnd = K.rnd
    u = U(940)
    with s.grupa("BramaLodowca/Palisada"):                                 # mur z głazów od filarów do kulis
        for zn in (-1, 1):
            for v0, v1, h in ((11.5, 20.5, 11.0), (19.5, 30.0, 8.4), (29.0, 41.0, 12.5)):
                bryly.lawa_skalna(s, rnd, u - 3.4 + rnd.uniform(-0.6, 0.6), u + 3.4 + rnd.uniform(-0.6, 0.6), zn * v0, zn * v1, h * rnd.uniform(0.95, 1.08),
                                  rnd.choice(("go_skala", "go_skala_cien")), wierzch="go_snieg", warstwy=0, skret=rnd.uniform(-7, 7), nazwa="Mur bramy")
            s.blok("Mur bramy łupek", (u - 3.1, 5.2, zn * 22), (1.4, 0.8, 19.0), "go_lupek_warstwa", rot=(0, zn * 2, 0))
            with s.cechy(kolizja=False):
                for v, dl in ((14, 2.2), (18.5, 3.0), (24, 1.8), (33, 2.8)):
                    bryly.sopel(s, rnd, u - 3.9, 5.0, zn * v, 0.9, dl)
            # filary: poszarpane słupy z trzech głazów i kryształ lodu
            for i, (w, h, y) in enumerate(((7.0, 7.4, 3.2), (5.8, 6.4, 9.4), (4.6, 5.2, 14.6))):
                s.blok("Filar bramy", (u + rnd.uniform(-0.3, 0.3), y, zn * (10.4 + rnd.uniform(-0.3, 0.3))), (w, h, w * 0.92),
                       ("gr_granit", "gr_granit_jasny", "gr_granit")[i], rot=(rnd.uniform(-4, 4), 12 + 23 * i * zn, rnd.uniform(-4, 4)))
            s.blok("Filar bramy śnieg", (u, 17.3, zn * 10.4), (4.9, 0.6, 4.6), "go_snieg", rot=(0, 30, 0))
            with s.uklad(pos=(u, 17.4, zn * 10.4), obrot=(zn * 5, 20, 4)):
                bryly._piramida(s, "Filar bramy kryształ", 0.0, 5.0, 1.0, 1.0, 1.0, 1.0, ("gr_lod", "go_lod", "go_lod_ciemny", "go_lod"), "Neon")
    with s.grupa("BramaLodowca/Luk"):                                      # łuk z brył lodu (półelipsa, 7 segmentów)
        n, a, b, ys = 7, 8.6, 6.6, 12.0
        pts = [(-a * math.cos(math.pi * i / n), ys + b * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for i, ((v1, y1), (v2, y2)) in enumerate(zip(pts, pts[1:])):
            dv, dy = v2 - v1, y2 - y1
            dl = math.hypot(dv, dy)
            e = 0.45
            s.belka("Łuk lodu", (u, y1 - dy / dl * e, v1 - dv / dl * e), (u, y2 + dy / dl * e, v2 + dv / dl * e), 2.4 - 0.5 * math.sin(math.pi * (i + 0.5) / n),
                    ("go_lod", "go_lod_ciemny")[i % 2], "SmoothPlastic", szer=3.6)
        s.blok("Łuk lodu zwornik", (u, ys + b + 1.2, 0), (4.0, 3.0, 3.2), "gr_lod_jasny", rot=(0, 0, 45))
        with s.cechy(kolizja=False):
            for v, dl in ((-4.5, 2.0), (-1.5, 2.8), (2.0, 2.2), (5.0, 1.6)):
                bryly.sopel(s, rnd, u - 0.6, ys + b * math.sqrt(max(0.0, 1 - (v / a) ** 2)) - 0.4, v, 0.9, dl)
    with s.grupa("BramaLodowca/Wrota"):                                    # wrota z tafli lodu z kłódką (zamknięte)
        for zn in (-1, 1):
            s.blok("Wrota", (u, 7.4, zn * 3.7), (1.0, 15.0, 7.3), "go_lod_ciemny")
            s.blok("Wrota tafla", (u - 0.56, 7.6, zn * 3.7), (0.12, 12.0, 5.2), "go_lod")
            for y in (3.2, 11.6):
                s.blok("Wrota okucie", (u - 0.62, y, zn * 3.7), (0.2, 0.7, 7.0), "gr_braz")
        s.blok("Kłódka Lodowca", (u - 1.0, 7.0, 0), (0.7, 2.8, 2.6), "gr_braz")
        s.blok("Kłódka Lodowca dziurka", (u - 1.38, 6.8, 0), (0.1, 1.0, 0.6), "gr_braz_ciemny")
        s.walec("Kłódka Lodowca pałąk", (u - 1.0, 8.7, 0), 1.2, 0.5, "gr_lod_jasny", os="x")
    with s.grupa("Przedbramie"):
        for zn in (-1, 1):
            bryly.kopczyk(s, rnd, U(926), zn * 12.5, 4.2, snieg=True, flaga="go_f6" if zn > 0 else "go_f4")
            bryly.glaz(s, rnd, U(933), zn * 22, 2.4, wys=3.6, snieg=True)
            bryly.swierk(s, rnd, U(922), zn * 31, 0.0, 8.5, pietra=2, snieg=True)
            with s.uklad(pos=(U(931), 0.0, zn * 30)):
                bryly._piramida(s, "Serak", -0.5, 7.5, 2.6, 2.0, 2.2, 2.6, ("go_lod", "gr_lod_jasny", "go_lod_ciemny", "go_lod"))
    with s.grupa("ZapowiedzLodowca"):                                      # za bramą: błękitny jęzor lodu
        s.klin("Jęzor lodu", (U(959), 4.2, 0), (34.0, 9.4, 24.0), "go_lod", rot=(0, 90, 0))
        s.klin("Jęzor lodu", (U(960), 2.6, -24), (16.0, 6.2, 16.0), "go_lod_ciemny", rot=(0, 82, 0))
        s.klin("Jęzor lodu", (U(960), 2.9, 25), (17.0, 6.8, 16.0), "gr_lod_jasny", rot=(0, 98, 0))
        for o, v, w, h in ((950, -30, 9, 17), (957, 31, 10, 21), (964, -14, 8, 24), (964, 12, 9, 19), (948, 20, 6, 10), (951, -16, 6, 12)):
            bryly.turnia(s, rnd, U(o), v, -0.5, w, w * 0.9, h, czubek=(rnd.uniform(-0.4, 0.4), rnd.uniform(-0.3, 0.3)), snieg=0.22, ry=rnd.uniform(0, 90),
                         kolory=("go_lod", "gr_lod_jasny", "go_lod_ciemny", "go_lod"), nazwa="Serak")
