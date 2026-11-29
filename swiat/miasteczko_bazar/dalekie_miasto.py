# -*- coding: utf-8 -*-
"""Dalekie miasto — tło za murami i kulisami bazaru (29.11.2026, Karol po graniu: „obecnie to jest po prostu platforma
zabudowana budynkami… chciałbym, żeby gracz czuł się, że jest pośrodku miasta… dodać w tle więcej miast”).

Tanio, pod telefon: same proste bryły (blok, klin, klin narożny, walec) w płaskich kolorach low poly, bez tekstur,
bez kolizji i bez cienia, poza zasięgiem gracza (za niewidzialnymi ścianami, za kulisami). Głębia bez mgły: każda
bryła jest tym jaśniejsza i bardziej niebieskawa, im dalej stoi (kolor mieszany z barwą nieba `MGLA`) — Lighting
i Atmosphere zostają nietknięte. Warstwy (odległość od prostokąta miasta = pole części z uklad.json):
  1. przedmieścia 12–48 st: domy (bryła + dach dwuspadowy z dwóch klinów, czasem komin), kamienice z płaskim dachem,
     wieże z ostrym hełmem — wyższe niż kulisy, więc z kamery gracza widać nad murem dachy i wieże;
  2. dalsze dzielnice 120–250 st: skupiska wysokich brył, wieże, zamek na wzgórzu, katedra z dwiema wieżami;
  3. horyzont 420–560 st: wzgórza i góry (ostrosłupy z czterech klinów narożnych), prawie w kolorze nieba;
  pod spodem płyty ziemi (miasto nie wisi w pustce: płyta Baseplate jest przezroczysta).
Omija: pas Lasu (x > 60 i |z| < 100), podglądy low poly stojące w Studio na południe od bazaru (`OMIJAJ`).
Za wschodnim brzegiem miasteczka (x > `BOK_LASU` = 72, na całej szerokości, także na bokach pasa Lasu) tła miasta nie ma:
tam, po obu stronach Lasu, stoi dalekie tło krain (swiat/biomy/dalekie_tlo.py — las, wzgórza, góry zalesione). Rzeczy
z tej strefy są budowane jak dawniej i odcinane (`odetnij_bok_lasu`), więc losowanie reszty tła się nie zmienia.
Losowanie z własnym ziarnem — reszta miasteczka się nie zmienia. Status: propozycja (do oceny Karola).
"""
import math
import random

# barwa „powietrza” na horyzoncie (niebo przy ziemi w świetle miejsca)
MGLA = "C3D6E8"
# prostokąt miasta (układ bazaru) = uklad.json granice.czesci_* ; tło stoi na zewnątrz
MIASTO = (-112.0, 72.0, -110.0, 110.0)
# pas Lasu na wschodzie (z kulisami) — tu tła nie stawiamy
LAS = (60.0, 1e9, -100.0, 100.0)
# 29.11.2026: boki Lasu — za wschodnim brzegiem miasteczka (x > BOK_LASU = prawa krawędź MIASTO) stoi dalekie tło krain;
# tło miasta (przedmieścia, dzielnice, wzgórza i góry) zostaje wokół samego miasteczka
BOK_LASU = 72.0
# skrzynka całego tła (układ bazaru) — sprawdz.py pilnuje, żeby nic z niej nie wyszło; na zachodzie kończy się przed
# miejscem zarezerwowanym dla Krzywego Miasteczka (plan_pasa.json: X ≤ 392 świata = x ≤ −602 bazaru), na północy
# przed dawnym BiomLas (Z ≤ −1300 świata = z ≤ −600 bazaru)
TLO = (-600.0, 712.0, -595.0, 750.0)
# 29.11.2026: w Studio na południe od bazaru stoją podglądy low poly (Workspace/MiasteczkoLowPolyPodglad,
# LasLowPolyPodglad — cudza praca, nie ruszamy) — tło ich nie dotyka (zapas 8 st)
OMIJAJ = ((-251.0, -85.0, 146.0, 253.0), (-88.0, 54.0, 150.0, 250.0))
SCIANY = ("FFE6A8", "F2E2D0", "E8D2F0", "CFE8C8", "F6C9A8", "F4F0E6", "D8E4F0", "FFD9B0")
DACHY = ("C8503A", "C8503A", "4A6FB0", "3F8F5A", "8A5AB0", "D9802E", "D9608E", "3FA0A0", "B0463A")
TRAWA = "6DB33F"
SKALA = "8E889C"


def mgla(kolor, f):
    """Kolor zmieszany z barwą horyzontu (f = 0 bez zmian, 1 = sam kolor nieba)."""
    f = max(0.0, min(1.0, f))
    a = [int(kolor[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(MGLA[i:i + 2], 16) for i in (0, 2, 4)]
    return "%02X%02X%02X" % tuple(int(round(x + (y - x) * f)) for x, y in zip(a, b))


def odl(x, z):
    """Odległość punktu od prostokąta miasta (0 w środku)."""
    x0, x1, z0, z1 = MIASTO
    dx = max(x0 - x, 0.0, x - x1)
    dz = max(z0 - z, 0.0, z - z1)
    return math.hypot(dx, dz)


def f_mgly(d):
    """Ile „powietrza” przy odległości d od miasta: przedmieścia ok. 0,12–0,25, dzielnice 0,35–0,5, góry 0,7."""
    return min(0.78, 0.08 + d * 0.00125 + (0.1 if d > 90 else 0.0))


def w_prostokacie(x, z, r, zapas=0.0):
    return r[0] - zapas <= x <= r[1] + zapas and r[2] - zapas <= z <= r[3] + zapas


def wolne(x, z, zapas):
    if w_prostokacie(x, z, LAS, zapas):
        return False
    return not any(w_prostokacie(x, z, o, zapas) for o in OMIJAJ)


def odetnij_bok_lasu(s, n0, x):
    """Odcina rzecz zbudowaną od części n0, gdy jej środek (x) leży na boku Lasu (x > BOK_LASU). Rzecz jest najpierw
    budowana (z jej losowaniami), więc strumień liczb losowych i reszta tła zostają bez zmian. Zwraca liczbę odciętych."""
    if x <= BOK_LASU:
        return 0
    n = len(s.czesci) - n0
    del s.czesci[n0:]
    return n


def kat_ku_miastu(x, z):
    """Obrót ry, przy którym front (+Z) patrzy na najbliższy punkt prostokąta miasta (domy stoją frontem do miasta)."""
    x0, x1, z0, z1 = MIASTO
    nx, nz = min(max(x, x0), x1), min(max(z, z0), z1)
    return math.degrees(math.atan2(nx - x, nz - z))


def ostroslup(s, nazwa, pos, a, h, kolor):
    """Ostrosłup o kwadratowej podstawie a × a i wysokości h z czterech klinów narożnych; pos = środek podstawy."""
    with s.uklad(pos=pos):
        for q in range(4):
            with s.uklad(obrot=(0, 90 * q, 0)):
                s.naroznik(nazwa, (-a / 4.0, h / 2.0, a / 4.0), (a / 2.0, h, a / 2.0), kolor)


def dach(s, w, d, h0, rh, kolor, okap=0.6):
    """Dach dwuspadowy z dwóch klinów (kalenica wzdłuż X) na wysokości h0."""
    s.klin("Daleki dach", (0, h0 + rh / 2.0, -d / 4.0 - okap / 4.0), (w + okap, rh, d / 2.0 + okap / 2.0), kolor)
    s.klin("Daleki dach", (0, h0 + rh / 2.0, d / 4.0 + okap / 4.0), (w + okap, rh, d / 2.0 + okap / 2.0), kolor,
           rot=(0, 180, 0))


def dom(s, rnd, x, z, y, d_od, wys_min=10.0, wys_max=16.0):
    """Dom przedmieścia: bryła + stromy dach (czasem komin) albo kamienica z płaskim dachem i attyką. Części: 2–4.
    Szerszy niż wyższy, z wysokim dachem — z daleka ma czytać się jak dom, nie jak wieżowiec."""
    f = f_mgly(d_od)
    w, d = rnd.uniform(11.0, 17.0), rnd.uniform(9.0, 13.0)
    h = rnd.uniform(wys_min, wys_max) + d_od * 0.06
    ry = kat_ku_miastu(x, z) + rnd.uniform(-8.0, 8.0)
    sc, dc = mgla(rnd.choice(SCIANY), f), mgla(rnd.choice(DACHY), f)
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        s.blok("Daleki dom", (0, h / 2.0, 0), (w, h, d), sc)
        if rnd.random() < 0.18:                                   # kamienica: płaski dach z attyką w kolorze dachu
            s.blok("Daleka attyka", (0, h + 0.6, 0), (w + 0.6, 1.2, d + 0.6), dc)
            return
        rh = d * rnd.uniform(0.6, 0.85)
        dach(s, w, d, h, rh, dc)
        if rnd.random() < 0.35:
            s.blok("Daleki komin", (w * 0.25, h + rh * 0.7, -d * 0.15), (1.2, rh * 0.9, 1.2), mgla("BE6852", f))


def wieza(s, rnd, x, z, y, d_od, wys, a=None, kolor_dachu=None, kula=False):
    """Wieża z ostrym hełmem (ostrosłup); kula = złota gałka na czubku. Części: 5–7."""
    f = f_mgly(d_od)
    a = a or rnd.uniform(6.0, 8.0)
    dc = mgla(kolor_dachu or rnd.choice(DACHY), f)
    with s.uklad(pos=(x, y, z), obrot=(0, kat_ku_miastu(x, z), 0)):
        s.blok("Daleka wieża", (0, wys / 2.0, 0), (a, wys, a), mgla(rnd.choice(("F4F0E6", "E8DCC8", "D8D0E0")), f))
        s.blok("Daleka wieża gzyms", (0, wys + 0.4, 0), (a + 1.0, 0.8, a + 1.0), mgla(SKALA, f))
        ostroslup(s, "Daleki hełm", (0, wys + 0.8, 0), a + 1.4, a * 1.6, dc)
        if kula:
            s.kula("Daleka gałka", (0, wys + 0.8 + a * 1.6 + 0.5, 0), 1.2, mgla("F2B030", f * 0.6))


def wzgorze(s, x, z, szer, wys, kolor, f, rnd):
    """Wzgórze ze schodkowych brył (jak pagórki miasteczka) — trzy bloki coraz węższe. Części: 3."""
    with s.uklad(pos=(x, 0.0, z), obrot=(0, rnd.uniform(-20, 20), 0)):
        y = 0.0
        for j, (k, hh) in enumerate(((1.0, 0.45), (0.66, 0.33), (0.36, 0.22))):
            s.blok("Dalekie wzgórze", (rnd.uniform(-1, 1) * j * 2, y + wys * hh / 2.0, 0), (szer * k, wys * hh, szer * k * 0.8),
                   mgla(kolor, f - 0.03 * j), rot=(0, 12 * j, 0))
            y += wys * hh


def zamek(s, rnd, x, z, d_od):
    """Zamek na wzgórzu: wzgórze, mur z czterema okrągłymi basztami i stożkowymi hełmami, donżon z dachem."""
    f = f_mgly(d_od)
    ry = kat_ku_miastu(x, z)
    wzgorze(s, x, z, 70.0, 30.0, "5E9E48", f, rnd)
    y = 30.0
    with s.uklad(pos=(x, y, z), obrot=(0, ry, 0)):
        kam = mgla("D8CFC4", f)
        for zx, zz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            s.walec("Daleka baszta", (zx * 9.0, 8.0, zz * 7.0), 2.6, 16.0, kam, os="y")
            ostroslup(s, "Daleki hełm", (zx * 9.0, 16.0, zz * 7.0), 6.0, 7.0, mgla("4A6FB0", f))
        s.blok("Daleki mur", (0, 5.0, 7.0), (18.0, 10.0, 1.6), kam)
        s.blok("Daleki mur", (0, 5.0, -7.0), (18.0, 10.0, 1.6), kam)
        s.blok("Daleki mur", (9.0, 5.0, 0), (1.6, 10.0, 14.0), kam)
        s.blok("Daleki mur", (-9.0, 5.0, 0), (1.6, 10.0, 14.0), kam)
        s.blok("Daleki donżon", (0, 11.0, -1.0), (8.0, 22.0, 7.0), mgla("E8DCC8", f))
        dach(s, 8.0, 7.0, 22.0, 5.0, mgla("C8503A", f), okap=1.0)
        s.blok("Daleka chorągiew", (0, 30.0, -1.0), (0.4, 6.0, 0.4), mgla("3E2A22", f))
        s.klin("Daleka chorągiew płat", (1.4, 32.0, -1.0), (0.3, 1.6, 2.6), mgla("D9302E", f * 0.8), rot=(0, 90, 0))


def katedra(s, rnd, x, z, d_od):
    """Katedra: nawa z wysokim dachem i dwie wieże z hełmami od frontu (front ku miastu)."""
    f = f_mgly(d_od)
    with s.uklad(pos=(x, 0.1, z), obrot=(0, kat_ku_miastu(x, z), 0)):
        sc = mgla("F2ECDC", f)
        s.blok("Daleka nawa", (0, 14.0, -12.0), (16.0, 28.0, 30.0), sc)
        with s.uklad(obrot=(0, 90, 0)):
            dach(s, 30.0, 16.0, 28.0, 11.0, mgla("4A6FB0", f), okap=1.0)
        for zx in (-1, 1):
            s.blok("Daleka wieża", (zx * 6.5, 22.0, 5.0), (7.0, 44.0, 7.0), sc)
            ostroslup(s, "Daleki hełm", (zx * 6.5, 44.0, 5.0), 8.0, 16.0, mgla("3F8F5A", f))
        s.walec("Daleka rozeta", (0, 22.0, 3.2), 3.2, 0.4, mgla("D9608E", f * 0.8), os="z")


def gora(s, x, z, a, h, kolor, f):
    ostroslup(s, "Daleka góra", (x, 0.0, z), a, h, mgla(kolor, f))


def ziemia(s, prostokaty, y0=0.0, y1=0.1):
    """Płyty ziemi pod tłem — prostokąty (x0, x1, z0, z1, kolor) w płaszczyźnie gruntu miasteczka."""
    for x0, x1, z0, z1, kol in prostokaty:
        s.blok("Daleka ziemia", ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0), (x1 - x0, y1 - y0, z1 - z0), kol)


def buduj(s, ziarno):
    """Całe tło dalekiego miasta (części bez kolizji i cienia). Zwraca słownik {grupa: liczba części}."""
    rnd = random.Random(ziarno)
    raport = {}
    x0, x1, z0, z1 = MIASTO
    with s.cechy(kolizja=False, cien=False):
        # --- 0. ziemia: od brzegu gruntu miasteczka do horyzontu; bliżej zielona, dalej coraz bardziej niebieskawa
        n = len(s.czesci)
        with s.grupa("Tlo/Miasto/Ziemia"):
            R1 = 160.0
            blisko, daleko = mgla(TRAWA, 0.12), mgla(TRAWA, 0.42)
            tx0, tx1, tz0, tz1 = TLO
            ziemia(s, [
                # pierścień bliski (przedmieścia): północ, zachód, południe (z wycięciem na podglądy), skrawki przy Lesie
                (x0 - R1, x1 + 40.0, z0 - R1, z0, blisko),
                (x0 - R1, x0, z0, z1, blisko),
                (x0 - R1, -251.0, z1, z1 + R1, blisko),
                (-251.0, x1 + 40.0, z1, 146.0, blisko),
                (54.0, x1 + 40.0, 146.0, z1 + R1, blisko),
                (-251.0, 54.0, 253.0, z1 + R1, blisko),
                (x1, x1 + 40.0, 90.0, z1, blisko),
                (x1, x1 + 40.0, z0, -90.0, blisko),
                # daleko: wielkie płyty do horyzontu; na wschodzie tylko poza pasem Lasu (|z| ≥ 90)
                (tx0, x1 + 40.0, tz0, z0 - R1, daleko),
                (tx0, x0 - R1, z0 - R1, z1 + R1, daleko),
                (tx0, x1 + 40.0, z1 + R1, tz1, daleko),
                (x1 + 40.0, tx1, tz0, -90.0, daleko),
                (x1 + 40.0, tx1, 90.0, tz1, daleko),
            ])
        raport["Tlo/Miasto/Ziemia"] = len(s.czesci) - n

        # --- 1. przedmieścia: siatka komórek 17 × 17 w pasie 12–48 st od prostokąta miasta
        n = len(s.czesci)
        with s.grupa("Tlo/Miasto/Przedmiescia"):
            K = 17.0
            x = x0 - 60.0
            while x < x1 + 60.0:
                z = z0 - 60.0
                while z < z1 + 60.0:
                    cx, cz = x + rnd.uniform(-3.0, 3.0), z + rnd.uniform(-3.0, 3.0)
                    d = odl(cx, cz)
                    if 12.0 <= d <= 48.0 and wolne(cx, cz, 10.0) and rnd.random() < 0.86:
                        n1 = len(s.czesci)
                        if rnd.random() < 0.08:
                            wieza(s, rnd, cx, cz, 0.1, d, rnd.uniform(34.0, 46.0), kula=True)
                        else:
                            dom(s, rnd, cx, cz, 0.1, d)
                        odetnij_bok_lasu(s, n1, cx)
                    z += K
                x += K
        raport["Tlo/Miasto/Przedmiescia"] = len(s.czesci) - n

        # --- 2. dalsze dzielnice: skupiska brył i wież, zamek, katedra
        n = len(s.czesci)
        with s.grupa("Tlo/Miasto/Dzielnice"):
            skupiska = [(-40.0, -270.0), (90.0, -250.0), (-200.0, -230.0), (-330.0, -60.0), (-320.0, 80.0),
                        (190.0, -170.0), (200.0, 190.0), (120.0, 300.0), (-300.0, 300.0), (-150.0, 330.0)]
            for sx, sz in skupiska:
                d = odl(sx, sz)
                for _ in range(rnd.randint(4, 6)):
                    px, pz = sx + rnd.uniform(-22, 22), sz + rnd.uniform(-16, 16)
                    if wolne(px, pz, 12.0):
                        n1 = len(s.czesci)
                        dom(s, rnd, px, pz, 0.1, d, wys_min=16.0, wys_max=26.0)
                        odetnij_bok_lasu(s, n1, px)
                if wolne(sx, sz, 12.0):
                    n1 = len(s.czesci)
                    wx = sx + rnd.uniform(-6, 6)
                    wieza(s, rnd, wx, sz + rnd.uniform(-6, 6), 0.1, d, rnd.uniform(50.0, 68.0),
                          a=rnd.uniform(8.0, 10.0))
                    odetnij_bok_lasu(s, n1, wx)
            zamek(s, rnd, -150.0, -330.0, odl(-150.0, -330.0))
            katedra(s, rnd, 40.0, 290.0, odl(40.0, 290.0))
        raport["Tlo/Miasto/Dzielnice"] = len(s.czesci) - n

        # --- 3. horyzont: wzgórza i góry dookoła (poza wschodem, gdzie jest Las)
        n = len(s.czesci)
        with s.grupa("Tlo/Miasto/Horyzont"):
            tx0, tx1, tz0, tz1 = TLO

            def miesci(gx, gz, pol):
                if gx - pol < tx0 or gx + pol > tx1 or gz - pol < tz0 or gz + pol > tz1:
                    return False
                return not (gx + pol > LAS[0] and abs(gz) - pol < 95.0) and all(
                    gx + pol < o[0] or gx - pol > o[1] or gz + pol < o[2] or gz - pol > o[3] for o in OMIJAJ)

            for i in range(18):                                   # góry dookoła, co ok. 20°
                kat = math.radians(i * 20.0 + rnd.uniform(-6, 6))
                r = rnd.uniform(470.0, 560.0)
                gx, gz = -20.0 + r * math.sin(kat), -r * math.cos(kat)
                a, h = rnd.uniform(140.0, 220.0), rnd.uniform(55.0, 110.0)
                while a > 60.0 and not miesci(gx, gz, a / 2.0):
                    a *= 0.8
                if miesci(gx, gz, a / 2.0):
                    n1 = len(s.czesci)
                    gora(s, gx, gz, a, min(h, a * 0.7), rnd.choice(("5E8F6A", "6E8FA0", "5A7F70")),
                         0.66 + rnd.uniform(-0.04, 0.04))
                    odetnij_bok_lasu(s, n1, gx)
            for i in range(12):                                   # bliżej: niższe zielone wzgórza
                kat = math.radians(i * 30.0 + rnd.uniform(-8, 8))
                r = rnd.uniform(330.0, 400.0)
                gx, gz = -20.0 + r * math.sin(kat), -r * math.cos(kat)
                szer = rnd.uniform(70.0, 110.0)
                if miesci(gx, gz, szer / 2.0):
                    n1 = len(s.czesci)
                    wzgorze(s, gx, gz, szer, rnd.uniform(20.0, 34.0), "5E9E48", 0.5, rnd)
                    odetnij_bok_lasu(s, n1, gx)
        raport["Tlo/Miasto/Horyzont"] = len(s.czesci) - n
    return raport
