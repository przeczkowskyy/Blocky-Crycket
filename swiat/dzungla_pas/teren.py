# -*- coding: utf-8 -*-
"""Grunt Dżungli: płyta z kolizją (wierzch 0), plamy gruntu (łąka, ciemne runo, wilgotna ziemia Kwietnika, piasek Gaju,
łąka Kręgu), turkusowe strumienie przejść i sadzawka Kręgu bez kolizji (brodzi się), polanki pod kojcami, grządki
i żywopłoty kwiatowe Kwietnika, posadzka ruin, Dróżka (ubita ziemia, w ruinach kamienne płyty), wydeptane pętle,
plamy światła, mgiełka nad wodą i liście na wodzie.

Poziomy wierzchów (odstęp ≥ 0,02 między płaszczyznami różnych kolorów, jak w lesie i Bagnie): plama gruntu 0,06;
grządka 0,10; kałuża 0,13; woda 0,18; brzeg polanki 0,23; polanka / posadzka 0,28; pętla 0,32; plama światła 0,34;
Dróżka 0,35/0,40 na przemian (z kolizją, koleiny i płyty +0,05 ≤ 0,45 = grunt w zasadach), mostki wypukłe 0,47–0,95, posadzka Kręgu 0,30.
Gracz stoi na płycie (y 0), na Dróżce albo na mostku; tafla wody sięga mu do kostek. Prymitywy płaskie (wstęga, dysk,
wielokąt) i plama — z modułów starego lasu.
"""
import functools
import math
import os
import sys

_TU = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(os.path.dirname(_TU))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)

from swiat.biom_las.lokacje import wspolne  # noqa: E402
from swiat.biom_las.paleta import cien  # noqa: E402
from swiat.biom_las.teren import dysk, wielokat, wstega  # noqa: E402
from swiat.dzungla_pas import rosliny  # noqa: E402
from swiat.dzungla_pas.kontekst import D, ODCINKI_SCIEZKI, ROWY, U_PLYTY, V_MAX, ZERA_OSI, ZERA_WYBIEG, v_sciezki  # noqa: E402
from swiat.las_pas.kontekst import SZER_SCIEZKI  # noqa: E402
from swiat.las_pas.zasady import postaw  # noqa: E402

Y_PLAMA, Y_GRZADKA, Y_KALUZA, Y_WODA, Y_BRZEG, Y_POLANKA, Y_TROP, Y_SWIATLO = 0.06, 0.10, 0.13, 0.18, 0.23, 0.28, 0.32, 0.34
POLE_V = 37.5
WODA_NAZWY = ("Woda", "Toń", "Brzeg wody", "Kałuża woda", "Sadzawka", "Kaskada", "Wodospad", "Piana", "Blik", "Mgiełka")
# odcinki u z wodą na całej szerokości (pole gry + kulisy do |v| 62): (u od, u do, nazwa, kolor)
WODY = [
    (1004.0 + D, 1016.0 + D, "Woda", "dz_woda"),          # Turkusowy strumyk (sam nurt: ROWY[0])
    (1208.0 + D, 1228.0 + D, "Woda", "dz_woda"),          # Mostek nad Kaskadą
    (1756.0 + D, 1850.0 + D, "Sadzawka", "dz_woda"),      # Krąg Stu Lian — wyspa w sadzawce
]
# grunt bez wody (plamy na płycie): (u od, u do, nazwa, kolor)
PLAMY = [
    (936.0 + D, 1004.0 + D, "Plama trawy", "dz_trawa"),         # Taras Przybycia: łąka
    (1016.0 + D, 1208.0 + D, "Plama runa", "dz_runo"),          # Polana Zwijogonów: ciemne runo, jasne polanki
    (1228.0 + D, 1420.0 + D, "Plama ziemi", "dz_ziemia"),       # Kwietnik Gębokwiatów: wilgotna ziemia
    (1420.0 + D, 1436.0 + D, "Plama runa", "dz_runo"),          # bambusowa przesieka
    (1436.0 + D, 1628.0 + D, "Plama piasku", "dz_piasek_gaju"),  # Gaj Kokosów
    (1628.0 + D, 1756.0 + D, "Plama runa", "dz_runo_jasne"),    # schody, Ruiny Pancernika, Brama Posągów
    (1850.0 + D, 1906.0 + D, "Plama trawy", "dz_trawa"),        # przedbramie i zapowiedź Pustyni (piasek w zapowiedzi)
]


def plyta_i_plamy(s, K):
    """Płyta z kolizją od u 1906 (Bagno ma swoją do 1906) i plamy gruntu pola gry; pod kulisami ciemne runo."""
    u0, u1 = U_PLYTY
    with s.grupa("Teren/Grunt"), s.cechy(cien=False):
        s.blok("Płyta", ((u0 + u1) / 2.0, -1.0, 0.0), (u1 - u0, 2.0, 2 * V_MAX), "dz_podloze")
    with s.grupa("Teren/Plamy"), s.cechy(kolizja=False, cien=False):
        for a, b, nazwa, kol in PLAMY:
            s.blok(nazwa, ((a + b) / 2.0, Y_PLAMA - 0.1, 0.0), (b - a, 0.2, 2 * POLE_V), kol)
        for a, b, _, _ in PLAMY + [(w[0], w[1], 0, 0) for w in WODY]:
            for zn in (-1, 1):
                s.blok("Plama runa", ((a + b) / 2.0, Y_PLAMA - 0.1, zn * 62.0), (b - a, 0.2, 49.0), "dz_runo_ciemne")


def wody(s, K):
    """Tafle turkusowej wody bez kolizji przez pole gry i kulisy (|v| ≤ 62) i bliki; nurty strumieni (głębszy kolor)."""
    rnd = K.rnd_woda
    with s.grupa("Teren/Woda"), s.cechy(kolizja=False, cien=False):
        for a, b, nazwa, kol in WODY:
            s.blok(nazwa, ((a + b) / 2.0, Y_WODA - 0.1, 0.0), (b - a, 0.2, 124.0), kol)
            for i in range(max(2, int((b - a) / 6))):
                s.blok("Blik", (rnd.uniform(a + 2, b - 2), Y_WODA + 0.03, rnd.uniform(-34, 34)),
                       (0.5, 0.06, rnd.uniform(2.0, 3.2)), "dz_piana", rot=(0, rnd.uniform(-25, 25), 0))
    with s.grupa("Przejscia/Strumienie"), s.cechy(kolizja=False, cien=False):
        for a, b in ROWY:
            s.blok("Woda", ((a + b) / 2.0, Y_WODA + 0.035, 0.0), (b - a, 0.2, 124.0), "dz_woda_gleboka")
            for i in range(6):                                 # smugi nurtu w poprzek (woda płynie od kaskad do środka)
                s.blok("Blik", ((a + b) / 2.0 + rnd.uniform(-2, 2), Y_WODA + 0.07, rnd.uniform(-30, 30)),
                       (0.45, 0.06, rnd.uniform(3.0, 5.0)), "dz_woda_jasna", rot=(0, rnd.uniform(-8, 8), 0))


def polanki(s, K):
    """Polanki pod kojcami (wyspy jaśniejszego gruntu z brzegiem): słoneczne pod Zwijogonami, mchowe pod Gębokwiatami,
    trawiaste pod Kokosowymi Siłaczami; pod Pancernikiem spękana kamienna posadzka z mchem. Wejście i przedbramie mają
    zwartą łąkę."""
    rnd = K.rnd_teren
    kol = {"zwijogony": ("dz_trawa_jasna", "dz_trawa"), "gebokwiaty": ("dz_mech", "dz_grzadka"),
           "kokosy": ("dz_runo_jasne", "dz_palma")}
    for st in K.strefy:
        cu, cv = st["srodek"]
        if st["podbiom"] == "ruiny":
            posadzka_ruin(s, K, st)
            continue
        k_w, k_b = kol[st["podbiom"]]
        w = wspolne.plama(rnd, cu, cv, 25.0, 30.5, 12, 0.12)
        w = [(x, max(-35.5, min(35.5, z))) for x, z in w]
        wb = [(cu + (x - cu) * 1.07, max(-36.5, min(36.5, cv + (z - cv) * 1.07))) for x, z in w]
        with s.grupa("Teren/Polanki/%s" % st["id"]), s.cechy(kolizja=False, cien=False):
            wielokat(s, "Polanka brzeg", wb, Y_BRZEG, 0.12, k_b)
            wielokat(s, "Polanka", w, Y_POLANKA, 0.12, k_w)
    for nazwa, cu, r0, r1 in (("wejscie", 978.0 + D, 30.0, 34.0), ("przedbramie", 1868.0 + D, 14.0, 18.0)):
        w = [(x, max(-35.5, min(35.5, z))) for x, z in wspolne.plama(rnd, cu, 0.0, r0, r1, 12, 0.1)]
        with s.grupa("Teren/Polanki/%s" % nazwa), s.cechy(kolizja=False, cien=False):
            wielokat(s, "Polanka", w, Y_POLANKA - 0.06, 0.12, "dz_trawa_jasna" if nazwa == "wejscie" else "dz_trawa")


def _od_odcinka(u, v, a, b):
    du, dv = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((u - a[0]) * du + (v - a[1]) * dv) / (du * du + dv * dv or 1.0)))
    return math.hypot(u - a[0] - t * du, v - a[1] - t * dv)


def posadzka_ruin(s, K, st):
    """Spękana posadzka ruin pod pętlą Pancernika: siatka płyt 5,5 st w trzech kamieniach (część brakuje, część
    przekrzywiona w poziomie), łaty mchu. Wszystko płaskie (wierzch 0,28), bez kolizji."""
    rnd = K.rnd_teren
    cu, cv = st["srodek"]
    with s.grupa("Teren/Posadzka/%s" % st["id"]), s.cechy(kolizja=False, cien=False):
        krok = 5.6
        n = 0
        for i in range(-6, 7):
            for j in range(-6, 7):
                u, v = cu + i * krok + rnd.uniform(-0.3, 0.3), cv + j * krok + rnd.uniform(-0.3, 0.3)
                if abs(v) > 34.5 or ((u - cu) / 32.0) ** 2 + ((v - cv) / 31.0) ** 2 > 1.0 or rnd.random() < 0.18:
                    continue
                kol = rnd.choice(("dz_kamien", "dz_kamien", "dz_kamien_jasny", "dz_kamien_ciemny"))
                # 24.12.2026: węższe wzdłuż pasa — po ściśnięciu (0,83) sąsiednie płyty zachodziły na siebie i migotały
                s.blok("Posadzka", (u, Y_POLANKA - 0.06, v), (krok * 0.73 - 0.1, 0.12, krok - 0.9), kol, rot=(0, rnd.uniform(-6, 6) * 0.5, 0))
                n += 1
                if rnd.random() < 0.22:
                    mu, mv = u + rnd.uniform(-1, 1), v + rnd.uniform(-1, 1)
                    wym, kat = (rnd.uniform(1.6, 3.2), 0.06, rnd.uniform(1.4, 2.8)), rnd.uniform(0, 90)
                    petla = st["trasa"] + [st["trasa"][0]]
                    if min(_od_odcinka(mu, mv, a, b) for a, b in zip(petla, petla[1:])) > 3.4:   # pętla leży wyżej: bez mchu
                        s.blok("Mech", (mu, Y_POLANKA - 0.0, mv), wym, "dz_mech", rot=(0, kat, 0))
    return n


def kwietnik(s, K):
    """Kwietnik Gębokwiatów: grządki (ciemna ziemia z rzędem kwiatów) między kojcami i pod ścianami, niskie żywopłoty
    kwiatowe 0,8 dzielą trzy kojce (przerwa 24 na środku — jak trzcina Trzęsawiska Bagna)."""
    rnd = K.rnd_teren
    q = K.przegrody["gebokwiaty"]
    granice = [q["u_od"] + 64.0, q["u_od"] + 128.0]
    with s.grupa("Kwietnik/Przegrodki"), s.cechy(kolizja=False):
        for u in granice:
            for zn in (-1, 1):
                v = 12.0
                while v < 36.0:
                    dl = rnd.uniform(3.2, 4.4)
                    s.blok("Żywopłot", (u + rnd.uniform(-0.3, 0.3), 0.4, zn * (v + dl / 2.0)), (1.6, 0.8, dl),
                           rnd.choice(("dz_lisc_ciemny", "dz_korona", cien(s, "dz_lisc_ciemny", 0.9))),
                           rot=(0, rnd.uniform(-6, 6), rnd.uniform(-3, 3)))
                    with s.cechy(cien=False):
                        s.blok("Kwiat", (u + rnd.uniform(-0.4, 0.4), 0.85, zn * (v + dl * rnd.uniform(0.2, 0.8))), (0.8, 0.25, 0.8),
                               rnd.choice(("dz_kwiat_czerwony", "dz_kwiat_zolty")), rot=(0, 45, 0))
                    v += dl * 0.9
                K.zajmij(u, zn * 24.0, 2.0)
    # grządki pod ścianami: po obu stronach żywopłotów i na skrajach Kwietnika (|v| 26–35), na nich kępy kwiatów
    pasy = [u + du for u in granice for du in (-2.6, 2.6)] + [q["u_od"] + 3.0, q["u_do"] - 3.0]
    for u in pasy:
        for zn in (-1, 1):
            with s.grupa("Kwietnik/Grzadki"), s.cechy(kolizja=False, cien=False):
                s.blok("Grządka", (u, Y_GRZADKA - 0.06, zn * 30.5), (2.2, 0.12, 9.0), "dz_grzadka")
                for v in (27.5, 30.5, 33.5):
                    rosliny.kepa_kwiatow(s, rnd, (u + rnd.uniform(-0.3, 0.3), Y_GRZADKA, zn * (v + rnd.uniform(-0.6, 0.6))),
                                         rnd.choice((("dz_kwiat_czerwony", "dz_kwiat_zolty"), ("dz_kwiat_czerwony", "dz_kwiat_czerwony"),
                                                     ("dz_kwiat_zolty", "dz_owoc"))))
            K.zajmij(u, zn * 30.5, 2.0)


# mostki (24.12.2026, Paweł: „mosty do poprawy”): wypukłe — wierzch od MOST_Y0 na brzegach do MOST_Y1 nad nurtem
# (≤ 1,0, żeby poręcze zmieściły się w otwarciu przejścia 1,6); najazd od u0 = nurt − 2,5 do nurt + 0,5
MOST_Y0, MOST_Y1, MOST_NAJAZD, MOST_WEJSCIE = 0.47, 0.95, 2.5, 0.5


def _profil(a, b):
    """Odcinki (u, wierzch) → (u, wierzch) pomostu nad nurtem a…b: najazd, grzbiet, zjazd."""
    u0, u1, g0, g1 = a - MOST_NAJAZD, b + MOST_NAJAZD, a + MOST_WEJSCIE, b - MOST_WEJSCIE
    return [((u0, MOST_Y0), (g0, MOST_Y1)), ((g0, MOST_Y1), (g1, MOST_Y1)), ((g1, MOST_Y1), (u1, MOST_Y0))]


def _wierzch_mostu(a, b, u):
    for (ua, ya), (ub, yb) in _profil(a, b):
        if u <= ub:
            return ya + (yb - ya) * (max(u, ua) - ua) / (ub - ua)
    return MOST_Y0


def _pomost(s, nazwa, p, q, v, szer, grub, kolor, mat="SmoothPlastic"):
    """Płyta, której WIERZCH idzie od p = (u, y) do q = (u, y), na osi v."""
    zej = grub / 2.0 / math.cos(math.atan2(q[1] - p[1], q[0] - p[0]))
    s.belka(nazwa, (p[0], p[1] - zej, v), (q[0], q[1] - zej, v), grub, kolor, mat, szer=szer)


def _deski(s, nazwa, a, b, v, szer, grub, krok, szpara, kolory, mat="SmoothPlastic"):
    """Poprzeczne deski (albo rzędy płyt) po profilu mostu; między nimi szpara, w której widać ciemniejszy spód."""
    n = 0
    for (ua, ya), (ub, yb) in _profil(a, b):
        ile = max(1, int(round((ub - ua) / krok)))
        for i in range(ile):
            t0, t1 = i / ile, (i + 1) / ile
            odst = szpara / 2.0 / (ub - ua)
            p = (ua + (ub - ua) * (t0 + odst), ya + (yb - ya) * (t0 + odst))
            q = (ua + (ub - ua) * (t1 - odst), ya + (yb - ya) * (t1 - odst))
            _pomost(s, nazwa, p, q, v, szer, grub, kolory[n % len(kolory)], mat)
            n += 1


# dojście do mostu (jedzie z mostem jako całość, więc styka się z nim w obu mapach): prosty pas o szerokości Dróżki
# i po bokach płaskie kliny, które rozszerzają go ku pomostowi — trapez bez schodków. Długości od końca pomostu.
DOJSCIE_DL = 6.6          # tyle sięga pas dojścia
DOJSCIE_POD = 0.8         # tyle wchodzi pod najazd
DOJSCIE_SZER = 10.8       # szerokość przy pomoście (pomost 12)
DOJSCIE_POZA = 4.0        # tu (od końca pomostu, długi projekt) kończą się odcinki Dróżki — po ściśnięciu wciąż na dojściu
SZER_DROGI = SZER_SCIEZKI + 0.4   # jedna szerokość na całej Dróżce: brzeg bez uskoków
SCISK = 0.826             # skala krótkiej mapy wzdłuż pasa (przycinarka): zakładki na łukach liczone dla niej


def _dojscia(s, a, b):
    skrzydlo = (DOJSCIE_SZER - SZER_DROGI) / 2.0
    for koniec, zn in ((a - MOST_NAJAZD, -1.0), (b + MOST_NAJAZD, 1.0)):
        with s.cechy(cien=False):
            wstega(s, "Dróżka", (koniec - zn * DOJSCIE_POD, 0.40, 0.0), (koniec + zn * DOJSCIE_DL, 0.40, 0.0), SZER_DROGI,
                   0.3, "dz_droga")
            for vs in (-1.0, 1.0):                  # klin leżący płasko: kąt prosty przy pomoście, czubek na brzegu drogi
                s.klin("Dróżka", (koniec + zn * DOJSCIE_DL / 2.0, 0.25, vs * (SZER_DROGI + skrzydlo) / 2.0),
                       (0.3, skrzydlo, DOJSCIE_DL), "dz_droga", rot=(0, -90.0 * zn, 90.0 if vs * zn < 0 else -90.0))
        with s.cechy(kolizja=False, cien=False):
            for dv in (-1.9, 1.9):
                wstega(s, "Koleina", (koniec, 0.45, dv), (koniec + zn * DOJSCIE_DL, 0.45, dv), 0.5, 0.05,
                       "dz_droga_ciemna")


def _kierunek(p, q):
    """Kierunek odcinka (u, v) → (u, v) w krótkiej mapie (u ściśnięte)."""
    du, dv = (q[0] - p[0]) * SCISK, q[1] - p[1]
    dl = math.hypot(du, dv)
    return du / dl, dv / dl


def _zakladki(pkt, pol):
    """Odcinki łamanej pkt (u, v) jako pary końców wydłużonych na załamaniach o pol·tg(kąt/2): zewnętrzne brzegi
    sąsiadów schodzą się w jednym rogu (nic nie wystaje, nie ma wcięć), wewnętrzne chowają się w sąsiedzie."""
    kier = [_kierunek(p, q) for p, q in zip(pkt, pkt[1:])]
    tg = [0.0] * len(pkt)
    for i in range(1, len(pkt) - 1):
        (ax, ay), (bx, by) = kier[i - 1], kier[i]
        tg[i] = pol * math.tan(abs(math.atan2(ax * by - ay * bx, ax * bx + ay * by)) / 2.0)
    wyn = []
    for i, (p, q) in enumerate(zip(pkt, pkt[1:])):
        dl = math.hypot((q[0] - p[0]) * SCISK, q[1] - p[1])
        du, dv = (q[0] - p[0]) / dl, (q[1] - p[1]) / dl        # długi projekt na 1 stud krótkiej mapy
        wyn.append(((p[0] - du * tg[i], p[1] - dv * tg[i]), (q[0] + du * tg[i + 1], q[1] + dv * tg[i + 1])))
    return wyn


def _rownolegla(pkt, odl):
    """Łamana równoległa do pkt w odległości odl (rogi w przecięciu brzegów) — koleiny biegną ciągłą linią."""
    kier = [_kierunek(p, q) for p, q in zip(pkt, pkt[1:])]
    wyn = []
    for i, p in enumerate(pkt):
        (ax, ay), (bx, by) = kier[max(i - 1, 0)], kier[min(i, len(kier) - 1)]
        k = odl / (1.0 + ax * bx + ay * by)
        wyn.append((p[0] - (ay + by) * k / SCISK, p[1] + (ax + bx) * k))
    return wyn


def _ciagi(odcinki):
    """[(u0, u1, cechy)] → ciągi między mostkami: (wierzchołki (u, v), cechy kolejnych kawałków). Załamania osi przy
    mostkach dostają własne wierzchołki; pod mostkami nie ma drogi po wodzie (są dojścia)."""
    zal = sorted({u for lo, hi in ZERA_OSI for u in (lo - ZERA_WYBIEG, lo, hi, hi + ZERA_WYBIEG)})
    przerwy = [(a - MOST_NAJAZD - DOJSCIE_POZA, b + MOST_NAJAZD + DOJSCIE_POZA) for a, b in ROWY]
    ciagi = []
    for u0, u1, cechy in odcinki:
        ciecia = [u0] + [u for u in zal if u0 + 0.8 < u < u1 - 0.8] + [u1]
        for x, y in zip(ciecia, ciecia[1:]):
            kawalki = [(x, y)]
            for c, d in przerwy:
                kawalki = [(m, n) for k, l in kawalki for m, n in ((k, min(l, c)), (max(k, d), l)) if n - m > 0.3]
            for m, n in kawalki:
                if not ciagi or abs(ciagi[-1][0][-1][0] - m) > 1e-6:
                    ciagi.append(([(m, v_sciezki(m))], []))
                ciagi[-1][0].append((n, v_sciezki(n)))
                ciagi[-1][1].append(cechy)
    return ciagi


def drozka(s, K, Z):
    """Dróżka: ubita ziemia po osi (v_sciezki) odcinkami ok. 10–13 st o jednej szerokości, złączonymi na styk rogami
    (brzeg i koleiny ciągłe), w jednym kolorze i na jednej wysokości, z kolizją (gracz po niej chodzi); w ruinach i przed Kręgiem
    kamienne płyty zamiast ziemi. Nad strumieniami mostki (grupa Przejscia/Mostki): z desek nad Turkusowym strumykiem,
    kamienny z balustradą do 1,4 nad Kaskadą. Zwraca liczbę odcinków."""
    rnd = K.rnd_sciezka
    n = 0
    u_kamien = 1628.0 + D                                    # od omszałych schodów Dróżka jest z kamiennych płyt
    with s.grupa("Sciezka"):
        for a, b in ODCINKI_SCIEZKI:
            pts = [a]
            u = a
            while u < b - 1e-6:
                u = min(b, u + rnd.uniform(10.0, 13.0))
                if b - u < 4.0:
                    u = b
                pts.append(u)
            odcinki = []
            for u0, u1 in zip(pts, pts[1:]):
                rnd.uniform(0.2, 0.6), rnd.uniform(-1.5, 1.5)   # dawna losowa szerokość i skręt (ten sam ciąg losowy)
                kamien = u0 >= u_kamien
                y = 0.37 if kamien else 0.40
                odcinki.append((u0, u1, kamien))
                with s.cechy(kolizja=False, cien=False):
                    if kamien:
                        x = u0 + 0.8
                        while x < u1 - 1.0:
                            dl = rnd.uniform(1.8, 2.8)
                            for dv in (-2.1, 2.1):
                                vv = v_sciezki(x + dl / 2.0) + dv + rnd.uniform(-0.3, 0.3) * 0.6
                                s.blok("Płyta ścieżki", (x + dl / 2.0, y + 0.02, vv), (dl * 0.76 - 0.1, 0.06, 3.5),
                                       rnd.choice(("dz_kamien", "dz_kamien_jasny", "dz_kamien")), rot=(0, rnd.uniform(-5, 5), 0))
                            x += dl
                n += 1
            for pkt, cechy in _ciagi(odcinki):
                # cała droga w jednym kolorze i na jednej wysokości: zakładki w rogach nie migoczą (ten sam kolor) i nie
                # rosną w krótkiej mapie, więc koleiny leżą wszędzie równo
                for (p, q), kamien in zip(_zakladki(pkt, SZER_DROGI / 2.0), cechy):
                    y, kolor = (0.35, "dz_kamien_ciemny") if kamien else (0.40, "dz_droga")
                    with s.cechy(cien=False):
                        wstega(s, "Dróżka kamienna" if kamien else "Dróżka", (p[0], y, p[1]), (q[0], y, q[1]), SZER_DROGI,
                               0.3, kolor)
                for dv in (-1.9, 1.9):
                    for (p, q), kamien in zip(_zakladki(_rownolegla(pkt, dv), 0.25), cechy):
                        if not kamien:
                            with s.cechy(kolizja=False, cien=False):
                                wstega(s, "Koleina", (p[0], 0.45, p[1]), (q[0], 0.45, q[1]), 0.5, 0.05, "dz_droga_ciemna")
    # mostki nad strumieniami
    for k, (a, b) in enumerate(ROWY):
        # każdy most w swojej podgrupie: przycinarka przenosi ją w całości (sztywne_grupy), deski się nie zsuwają
        with s.grupa("Przejscia/Mostki/%s" % ("Strumyk", "Kaskada")[min(k, 1)]):
            u0, u1 = a - MOST_NAJAZD, b + MOST_NAJAZD
            gora = functools.partial(_wierzch_mostu, a, b)
            _dojscia(s, a, b)
            if k == 0:                                          # drewniany: deski, słupki, poręcz i liana
                with s.cechy(cien=False):
                    for p, q in _profil(a, b):
                        _pomost(s, "Kładka deska", (p[0], p[1] - 0.09), (q[0], q[1] - 0.09), 0.0, 12.0, 0.3,
                                "drewno_ciemne", "Wood")
                    _deski(s, "Kładka deska", a, b, 0.0, 11.7, 0.13, 1.15, 0.14, ("drewno", cien(s, "drewno", 0.9)))
                    for uu in (a - 0.35, b + 0.35):             # belki na brzegach i pod grzbietem
                        s.walec("Kładka pal", (uu, 0.28, 0.0), 0.34, 11.4, "drewno_ciemne", "Wood", os="z")
                    for uu in (a + 1.2, b - 1.2):
                        for vv in (-4.0, 4.0):
                            s.walec("Kładka pal", (uu, 0.28, vv), 0.35, 0.56, "drewno_ciemne", "Wood", os="y")
                slupki = (u0 + 0.45, a + MOST_WEJSCIE, b - MOST_WEJSCIE, u1 - 0.45)
                for vv in (-5.75, 5.75):
                    for uu in slupki:
                        h = gora(uu) + 0.55
                        s.walec("Kładka pal", (uu, (h - 0.1) / 2.0, vv), 0.34, h + 0.1, "drewno_ciemne", "Wood", os="y")
                        with s.cechy(kolizja=False):
                            s.blok("Kładka pal", (uu, h + 0.07, vv), (0.85, 0.2, 0.85), "drewno", "Wood")
                    with s.cechy(kolizja=False):
                        for p, q in zip(slupki, slupki[1:]):
                            s.belka("Kładka deska", (p, gora(p) + 0.5, vv), (q, gora(q) + 0.5, vv), 0.22, "drewno", "Wood")
                            rosliny.liana(s, rnd, (p, gora(p) + 0.28, vv), (q, gora(q) + 0.28, vv), zwis=0.12, grub=0.16,
                                          liscie=0)
            else:                                               # kamienny: płyty po łuku, murek z gzymsem, filar
                with s.cechy(cien=False):
                    for p, q in _profil(a, b):
                        _pomost(s, "Mostek kamień", (p[0], p[1] - 0.07), (q[0], q[1] - 0.07), 0.0, 12.0, 0.4,
                                "dz_kamien_ciemny", "Slate")
                    for vv in (-3.5, 0.0, 3.5):
                        _deski(s, "Płyta ścieżki", a, b, vv, 3.3, 0.12, 2.3, 0.2, ("dz_kamien_jasny", "dz_kamien"))
                    for uu in (a - 0.4, b + 0.4):               # przyczółki na brzegach i filar w nurcie
                        s.blok("Mostek kamień", (uu, 0.25, 0.0), (1.5, 0.7, 11.6), "dz_kamien", "Slate")
                    s.blok("Mostek kamień", ((a + b) / 2.0, 0.28, 0.0), (1.6, 0.76, 11.6), "dz_kamien", "Slate")
                for vv in (-5.65, 5.65):
                    for p, q in _profil(a, b):
                        _pomost(s, "Mostek balustrada", (p[0], p[1] + 0.48), (q[0], q[1] + 0.48), vv, 0.6, 0.62,
                                "dz_kamien", "Slate")
                        with s.cechy(kolizja=False, cien=False):
                            _pomost(s, "Mostek balustrada", (p[0], p[1] + 0.62), (q[0], q[1] + 0.62), vv, 0.85, 0.18,
                                    "dz_kamien_jasny", "Slate")
                    for uu in (u0 + 0.55, u1 - 0.55):
                        s.blok("Mostek słupek", (uu, 0.7, vv), (1.1, 1.6, 1.1), "dz_kamien", "Slate")
                        with s.cechy(kolizja=False, cien=False):
                            s.blok("Mostek słupek", (uu, 1.58, vv), (1.35, 0.2, 1.35), "dz_kamien_jasny", "Slate")
                            s.blok("Znak", (uu, 1.12, vv - math.copysign(0.57, vv)), (0.42, 0.42, 0.06), "dz_znak", "Neon",
                                   rot=(0, 0, 45))
                    with s.cechy(kolizja=False, cien=False):
                        s.blok("Mech", ((a + b) / 2.0 + rnd.uniform(-3, 3), MOST_Y1 + 0.64, vv),
                               (rnd.uniform(3, 5), 0.1, 0.9), "dz_mech")
        K.zajmij((a + b) / 2.0, 0.0, 7.0)
    return n


def tropy(s, K):
    """Wydeptana pętla 2,4 st po węzłach każdej strefy (widać, gdzie chodzą potwory)."""
    kol = {"zwijogony": cien(s, "dz_trawa", 0.8), "gebokwiaty": cien(s, "dz_grzadka", 0.95),
           "kokosy": cien(s, "dz_piasek_gaju", 0.82), "ruiny": cien(s, "dz_kamien_ciemny", 0.9)}
    for st in K.strefy:
        with s.grupa("Teren/Tropy/%s" % st["id"]), s.cechy(kolizja=False, cien=False):
            pts = st["trasa"] + [st["trasa"][0]]
            for a, b in zip(pts, pts[1:]):
                wstega(s, "Bruzda", (a[0], Y_TROP, a[1]), (b[0], Y_TROP, b[1]), 2.4, 0.06, kol[st["podbiom"]])
            for a in st["trasa"]:
                dysk(s, "Bruzda", a[0], Y_TROP - 0.002, a[1], 1.2, 0.06, kol[st["podbiom"]])


def plamy_swiatla(s, K, ile=70):
    """Plamy światła na ziemi (słońce przez dziury w koronach): płaskie jasnożółte łaty bez Neonu w polu gry, najwięcej
    na Polanie Zwijogonów i w Gaju. Płaskie, więc mogą leżeć na placach walki. Zwraca liczbę."""
    rnd = K.rnd_teren
    wagi = {"zwijogony": 3.0, "kokosy": 2.0, "gebokwiaty": 1.2, "ruiny": 1.5, "wejscie": 1.0, "krag": 0.6}
    n = 0
    for _ in range(ile * 8):
        if n >= ile:
            break
        u = rnd.uniform(944.0 + D, 1846.0 + D)
        v = rnd.uniform(-33.0, 33.0)
        o = K.odcinek(u)
        if rnd.random() * 3.0 > wagi.get(o, 0.0) or K.w_wodzie(u, 3.0) or K.min_pole("d_sciezka", u, v, 3.5) < 0.5:
            continue
        if any(a <= u <= b for a, b, _, _ in WODY):
            continue
        with s.grupa("Teren/Swiatlo"), s.cechy(kolizja=False, cien=False):
            r = rnd.uniform(1.6, 3.4)
            dysk(s, "Plama światła", u, Y_SWIATLO, v, r, 0.06, "dz_swiatlo")
        n += 1
    return n


def mgla(s, K, Z, ile=12):
    """Mgiełka nad wodą: płaskie półprzezroczyste ławice (0,75–1,25 nad gruntem — poniżej placu walki 1,6) nad
    strumieniami, przy kaskadach, pod wodospadem i nad sadzawką Kręgu. Zwraca liczbę."""
    rnd = K.rnd_mgla
    miejsca = []
    for a, b in ROWY:
        for zn in (-1, 1):
            miejsca.append(((a + b) / 2.0, zn * rnd.uniform(14, 28), rnd.uniform(6, 9), 1.0))
            miejsca.append(((a + b) / 2.0, zn * rnd.uniform(44, 52), rnd.uniform(8, 11), 1.8))
    zk = K.znaki["kaskada_gaju"]
    miejsca.append((zk["u"] + rnd.uniform(-2, 2), zk["v"] - 1.0, 6.5, 1.1))
    for i in range(5):
        a = math.radians(30 + 72 * i + rnd.uniform(-15, 15))
        cu, cv = K.straznik["arena"]["srodek"]
        miejsca.append((cu + 33.0 * math.cos(a), cv + 33.0 * math.sin(a), rnd.uniform(7, 10), 1.0))
    n = 0
    with s.grupa("Mgla"), s.cechy(kolizja=False, cien=False):
        for u, v, r, y in miejsca[:ile]:
            def bud(u=u, v=v, r=r, y=y):
                s.walec("Mgiełka", (u, y, v), r, 0.5, "dz_mgla", os="y", alfa=0.72)
            n += 1 if postaw(s, Z, bud) else 0
    return n


def lilie(s, K, Z):
    """Liście na wodzie (strumienie poza mostkami, sadzawka Kręgu poza posadzką), czasem z kwiatem. Zwraca liczbę."""
    rnd = K.rnd_woda
    n = 0
    cu, cv = K.straznik["arena"]["srodek"]
    for a, b, _, _ in WODY:
        for i in range(int((b - a) / 2.2)):
            u = rnd.uniform(a + 1, b - 1)
            v = rnd.uniform(-58, 58)
            if abs(v) < 8.0 or math.hypot(u - cu, v - cv) < 29.0:
                continue
            with s.grupa("Detale/Lilie"):
                rosliny.lisc_wodny(s, rnd, (u, Y_WODA, v), rnd.uniform(0.7, 1.4),
                                   kwiat=rnd.choice((None, None, "biel", "dz_kwiat_rozowy", "dz_kwiat_zolty")))
            n += 1
    return n
