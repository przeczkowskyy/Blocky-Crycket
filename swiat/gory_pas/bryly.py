# -*- coding: utf-8 -*-
"""Bryły Gór z części Roblox (blok, klin, klin narożny, walec, kula) — własny język krainy, pisany od zera.

    glaz         poszarpany głaz: obrócony, pochylony blok z przyrośniętymi odłamkami (każdy inny)
    turnia       szczyt z krzywym czubkiem (4 kliny narożne o różnych podstawach) i czapą śniegu o nierównej linii
    lawa_skalna  taras ściany: blok skręcony wokół pionu, warstwy łupka na czole, wierzch z mchu / trawy / śniegu
    kopczyk      szlakowy kopczyk z płaskich kamieni (opcjonalnie patyk z chorągiewką)
    swierk       świerk z ostrosłupów w piętrach;  kosowka — kosodrzewina z niskich kul
    choragiewki  sznur z trójkątnymi chorągiewkami (zwis), bez kolizji i cienia
    szalas       szałas pasterski z czerwonym dachem;  dzwon, slup_dzwonka, sopel, menhir, plotek, murek, owca
"""
import math

from swiat.gory_pas.kontekst import FLAGI, SKALY


def _los_obrot(rnd, pochyl=16.0):
    return (rnd.uniform(-pochyl, pochyl), rnd.uniform(0, 360), rnd.uniform(-pochyl, pochyl))


def glaz(s, rnd, x, z, r, wys=None, y=0.0, kolor=None, mech=None, snieg=False, nazwa="Głaz", odlamki=1, pochyl=16.0):
    """Głaz o promieniu ok. r: wierzch na ok. y + 0,9·wys, spód wpuszczony w grunt."""
    wys = wys or r * rnd.uniform(1.0, 1.45)
    k = kolor or rnd.choice(SKALY)
    with s.uklad(pos=(x, y + wys * 0.36, z), obrot=_los_obrot(rnd, pochyl)):
        s.blok(nazwa, (0, 0, 0), (r * 1.7, wys, r * 1.35), k)
        if mech:
            s.blok(nazwa + " mech", (r * 0.1, wys / 2.0 + 0.1, -r * 0.05), (r * 1.25, 0.4, r * 1.0), mech)
        if snieg:
            s.blok(nazwa + " śnieg", (0, wys / 2.0 + 0.18, 0), (r * 1.5, 0.5, r * 1.2), "go_snieg")
    for _ in range(odlamki):
        a, rr = rnd.uniform(0, 2 * math.pi), r * rnd.uniform(0.5, 0.75)
        s.blok(nazwa, (x + math.cos(a) * r * 0.85, y + rr * 0.3, z + math.sin(a) * r * 0.75), (rr * 1.5, rr * 1.15, rr * 1.2),
               rnd.choice([c for c in SKALY if c != k] or SKALY), rot=_los_obrot(rnd, 22))


def _piramida(s, nazwa, y0, h, aL, aR, bF, bB, kolory, mat="SmoothPlastic"):
    """Ostrosłup o wierzchołku nad (0, 0) bieżącego układu i podstawie sięgającej −aL…+aR (X) i −bB…+bF (Z)."""
    y = y0 + h / 2.0
    s.naroznik(nazwa, (-aL / 2.0, y, bF / 2.0), (aL, h, bF), kolory[0], mat, (0, 0, 0))
    s.naroznik(nazwa, (aR / 2.0, y, bF / 2.0), (bF, h, aR), kolory[1], mat, (0, 90, 0))
    s.naroznik(nazwa, (aR / 2.0, y, -bB / 2.0), (aR, h, bB), kolory[2], mat, (0, 180, 0))
    s.naroznik(nazwa, (-aL / 2.0, y, -bB / 2.0), (bB, h, aL), kolory[3], mat, (0, 270, 0))


def turnia(s, rnd, x, z, y0, szer, gl, wys, czubek=(0.0, 0.0), kolory=("go_skala_jasna", "go_skala", "go_skala_cien", "go_skala"),
           snieg=0.4, ry=0.0, pochyl=(0.0, 0.0), nazwa="Turnia", snieg_kolor="go_snieg"):
    """Szczyt: (x, y0, z) = punkt pod wierzchołkiem; czubek = przesunięcie wierzchołka w ułamku półszerokości (−0,8…0,8)
    — krzywy róg; snieg = jaka część wysokości od góry jest biała (None = goła skała), linia śniegu nierówna."""
    aL, aR = szer / 2.0 * (1 + czubek[0]), szer / 2.0 * (1 - czubek[0])
    bB, bF = gl / 2.0 * (1 + czubek[1]), gl / 2.0 * (1 - czubek[1])
    with s.uklad(pos=(x, y0, z), obrot=(pochyl[0], ry, pochyl[1])):
        _piramida(s, nazwa, 0.0, wys, aL, aR, bF, bB, kolory)
        if snieg:
            for i, (pos_zn, rot) in enumerate((((-1, 1), 0), ((1, 1), 90), ((1, -1), 180), ((-1, -1), 270))):
                k = snieg * rnd.uniform(0.72, 1.28)
                a = (aL if pos_zn[0] < 0 else aR) * k * 1.07
                b = (bF if pos_zn[1] > 0 else bB) * k * 1.07
                h = wys * k
                size = (a, h, b) if rot in (0, 180) else (b, h, a)
                s.naroznik(nazwa + " śnieg", (pos_zn[0] * a / 2.0, wys - h / 2.0 + 0.12, pos_zn[1] * b / 2.0), size, snieg_kolor,
                           "SmoothPlastic", (0, rot, 0))


def lawa_skalna(s, rnd, u0, u1, v_przod, v_tyl, wys, kolor, wierzch=None, warstwy=1, skret=None, nazwa="Taras", y_spod=-1.0,
                wierzch_gr=0.7, okap=0.5):
    """Jeden człon tarasu: blok od v_przod (czoło, bliżej pola gry) do v_tyl, skręcony o kilka stopni wokół pionu.
    Zwraca (środek u, środek v, kąt skrętu) — do stawiania rzeczy na wierzchu."""
    cu, cv = (u0 + u1) / 2.0, (v_przod + v_tyl) / 2.0
    dl, gl = abs(u1 - u0), abs(v_tyl - v_przod)
    ry = rnd.uniform(-5.5, 5.5) if skret is None else skret
    zn = 1.0 if v_przod > v_tyl else -1.0                      # czoło po stronie +v (lewa ściana) albo −v (prawa)
    with s.uklad(pos=(cu, 0.0, cv), obrot=(0, ry, 0)):
        s.blok(nazwa, (0, (wys + y_spod) / 2.0, 0), (dl, wys - y_spod, gl), kolor)
        for i in range(warstwy):
            yy = wys * rnd.uniform(0.25, 0.8)
            ll = dl * rnd.uniform(0.35, 0.8)
            s.blok(nazwa + " łupek", (rnd.uniform(-0.5, 0.5) * (dl - ll), yy, zn * (gl / 2.0 - 0.6)), (ll, rnd.uniform(0.6, 1.1), 2.0),
                   "go_lupek_warstwa")
        if wierzch:
            s.blok(nazwa + " wierzch", (0, wys + wierzch_gr / 2.0 - 0.15, zn * (okap / 2.0 - 0.1)), (dl + 0.6, wierzch_gr, gl + okap + 0.2), wierzch)
    return cu, cv, ry


def kopczyk(s, rnd, x, z, wys, y=0.0, flaga=None, snieg=False, nazwa="Kopczyk"):
    """Kopczyk z płaskich kamieni, coraz mniejszych ku górze; flaga = klucz koloru chorągiewki na patyku."""
    n = max(3, min(8, int(round(wys / 0.8))))
    w = max(1.4, wys * 0.72)
    kol = ["gr_granit_jasny", "gr_granit", "go_skala_cien", "go_skala"]
    yy = y - 0.15
    for i in range(n):
        t = i / float(n - 1)
        g = wys / n * rnd.uniform(0.9, 1.12)
        ww = w * (1 - 0.62 * t) * rnd.uniform(0.9, 1.1)
        s.blok(nazwa, (x + rnd.uniform(-0.07, 0.07) * w, yy + g / 2.0, z + rnd.uniform(-0.07, 0.07) * w),
               (ww, g + 0.08, ww * rnd.uniform(0.72, 0.95)), kol[(i + int(x)) % len(kol)], rot=(rnd.uniform(-5, 5), rnd.uniform(0, 180), rnd.uniform(-5, 5)))
        yy += g
    if snieg:
        s.blok(nazwa + " śnieg", (x, yy + 0.12, z), (w * 0.42, 0.3, w * 0.36), "go_snieg", rot=(0, rnd.uniform(0, 90), 0))
    if flaga:
        with s.cechy(kolizja=False, cien=False):
            s.walec(nazwa + " patyk", (x, yy + 1.0, z), 0.09, 2.4, "go_bal_ciemny")
            with s.uklad(pos=(x, yy + 2.1, z), obrot=(0, rnd.uniform(0, 360), 0)):
                s.klin(nazwa + " flaga", (0, -0.4, 0.55), (0.1, 0.8, 1.1), flaga, rot=(180, 0, 0))
    return yy


def swierk(s, rnd, x, z, y0, wys, pietra=2, snieg=False, nazwa="Świerk"):
    """Świerk: pień-walec i piętra z ostrosłupów skręcone względem siebie (kanciasty, jak na plecach Pasterza)."""
    pien = wys * 0.2
    s.walec(nazwa + " pień", (x, y0 + pien / 2.0 - 0.3, z), 0.14 + wys * 0.035, pien + 0.6, "go_bal_ciemny")
    r0 = wys * 0.25
    kol = ["go_igly", "go_igly_jasne", "go_igly_ciemne"]
    k0 = rnd.randrange(3)
    for i in range(pietra):
        t = i / float(pietra)
        r = r0 * (1.0 - 0.42 * t)
        yb = y0 + pien + (wys - pien) * t * 0.62
        h = (wys - pien) * (1.0 - 0.62 * t) if i == pietra - 1 else (wys - pien) * 0.62
        with s.uklad(pos=(x, yb, z), obrot=(0, rnd.uniform(0, 90) + 45 * i, 0)):
            c = kol[(k0 + i) % 3]
            _piramida(s, nazwa, 0.0, h, r, r, r, r, (c, c, c, c))
    if snieg:
        s.kula(nazwa + " śnieg", (x, y0 + wys - wys * 0.07, z), wys * 0.16, "go_snieg")


def kosowka(s, rnd, x, z, y0=0.0, sk=1.0):
    """Kosodrzewina: trzy niskie kule w trójkąt (jedna większa)."""
    for i, (dx, dz, d) in enumerate(((0, 0, 2.6), (1.5, 0.6, 1.9), (-0.7, 1.4, 1.6))):
        s.kula("Kosodrzewina", (x + dx * sk, y0 + d * sk * 0.18, z + dz * sk), d * sk * rnd.uniform(0.9, 1.1),
               "go_kosowka" if i != 1 else "go_kosowka_jasna")


def wrzos(s, rnd, x, z, y0=0.0, szarotka=False):
    """Kępa wrzosu: trzy małe liliowe kule; szarotka = biała gwiazdka z żółtym środkiem obok."""
    for dx, dz, d in ((0, 0, 1.1), (0.8, 0.3, 0.8), (-0.3, 0.8, 0.7)):
        s.kula("Wrzos", (x + dx, y0 + d * 0.22, z + dz), d, rnd.choice(("go_wrzos", "go_wrzos_jasny")))
    if szarotka:
        s.kula("Szarotka", (x - 0.9, y0 + 0.28, z - 0.5), 0.6, "go_szarotka")
        s.kula("Szarotka środek", (x - 0.9, y0 + 0.5, z - 0.5), 0.28, "go_zolty")


def choragiewki(s, rnd, p1, p2, zwis=1.2, n=6, nazwa="Chorągiewki", wys_flagi=1.0, k0=None):
    """Sznur od p1 do p2 (x, y, z) ze zwisem i n trójkątnymi chorągiewkami w barwach cukierków."""
    segm = 4
    pts = []
    for i in range(segm + 1):
        t = i / float(segm)
        pts.append((p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t - zwis * 4 * t * (1 - t), p1[2] + (p2[2] - p1[2]) * t))
    ry = math.degrees(math.atan2(p2[0] - p1[0], p2[2] - p1[2]))
    k = rnd.randrange(len(FLAGI)) if k0 is None else k0
    with s.cechy(kolizja=False, cien=False):
        for a, b in zip(pts, pts[1:]):
            s.belka(nazwa + " sznur", a, b, 0.12, "gr_sznur", "SmoothPlastic")
        for i in range(n):
            t = (i + 0.5) / n
            px = p1[0] + (p2[0] - p1[0]) * t
            py = p1[1] + (p2[1] - p1[1]) * t - zwis * 4 * t * (1 - t)
            pz = p1[2] + (p2[2] - p1[2]) * t
            with s.uklad(pos=(px, py, pz), obrot=(0, ry, 0)):
                s.klin(nazwa, (0, -wys_flagi / 2.0 - 0.04, 0), (0.1, wys_flagi, wys_flagi * 0.85), FLAGI[(k + i) % len(FLAGI)], rot=(180, 0, 0))


def szalas(s, rnd, x, z, y0, ry, sk=1.0, snieg=False, nazwa="Szałas"):
    """Szałas pasterski: podmurówka z kamienia, ściany z bali, stromy czerwony dach (front z drzwiami po +Z)."""
    with s.uklad(pos=(x, y0, z), obrot=(0, ry, 0), skala=sk):
        s.blok(nazwa + " podmurówka", (0, 0.35, 0), (7.6, 1.5, 5.8), "go_skala_jasna")
        s.blok(nazwa + " ściany", (0, 2.3, 0), (6.8, 2.6, 5.0), "go_bal")
        s.dach_dwuspadowy(nazwa + " dach", (0, 3.5, 0), 8.2, 2.9, 3.7, 0.5, "go_dach", "SmoothPlastic", okap=1.1, kalenica="go_dach_cien")
        for zn in (-1, 1):
            s.szczyt(nazwa + " szczyt", (zn * 3.35, 3.5, 0), 2.5, 3.2, 0.3, "go_bal_jasny")
        s.blok(nazwa + " drzwi", (-1.2, 2.0, 2.56), (1.5, 2.3, 0.2), "go_bal_ciemny")
        s.blok(nazwa + " okno", (1.6, 2.6, 2.56), (1.2, 1.0, 0.2), "go_krem")
        s.blok(nazwa + " komin", (2.1, 6.3, -0.9), (0.9, 2.2, 0.9), "go_skala_cien")
        if snieg:
            s.blok(nazwa + " śnieg", (0, 7.55, 0), (8.4, 0.5, 1.6), "go_snieg")


def dzwon(s, x, y, z, sk=1.0, serce=False, nazwa="Dzwon"):
    """Dzwon z brązu; (x, y, z) = punkt zawieszenia (góra). sk = 1 → ok. 1,9 studa wysokości."""
    s.kula(nazwa, (x, y - 0.55 * sk, z), 1.25 * sk, "gr_braz")
    s.walec(nazwa, (x, y - 1.05 * sk, z), 0.66 * sk, 1.1 * sk, "gr_braz")
    s.walec(nazwa + " rant", (x, y - 1.66 * sk, z), 0.9 * sk, 0.26 * sk, "gr_braz_ciemny")
    if serce:
        s.kula(nazwa + " serce", (x, y - 1.95 * sk, z), 0.42 * sk, "gr_lod", "Neon")


def slup_dzwonka(s, rnd, x, z, wys=5.2, ry=0.0, y0=0.0, wstazka=True, dzwonek=0.62):
    """Słup z dzwonkiem: pal, ramię i dzwonek z brązu na czerwonej wstążce."""
    with s.uklad(pos=(x, y0, z), obrot=(rnd.uniform(-3, 3), ry, rnd.uniform(-3, 3))):
        s.walec("Słup dzwonka", (0, wys / 2.0 - 0.3, 0), 0.26, wys + 0.6, "go_bal")
        s.blok("Słup dzwonka ramię", (0.75, wys - 0.35, 0), (2.1, 0.3, 0.3), "go_bal_ciemny")
        if wstazka:
            s.blok("Słup dzwonka wstążka", (1.5, wys - 0.75, 0), (0.14, 0.6, 0.14), "gr_sznur")
        dzwon(s, 1.5, wys - 0.95, 0, dzwonek)


def porost(s, rnd, x, y, z_lico, zn, kolor, rozrzut=(0.9, 0.7), n=None, nazwa="Porost"):
    """Plama porostu na pionowym licu skały: kępka 3–6 małych, nieregularnych kawałków (0,5–1,4 st, różne proporcje
    i obroty, zachodzą na siebie), wtopionych w skałę na 0,1 st i wystających 0,1–0,3 st. Lico leży w płaszczyźnie
    z = z_lico bieżącego układu; zn = +1, gdy patrzy w +z. Jedna barwa na kępkę (bez migotania)."""
    for i in range(n or rnd.randint(3, 6)):
        w = rnd.uniform(0.5, 1.4)
        h = max(0.5, w * rnd.uniform(0.45, 1.1))
        g = 0.2 + 0.04 * i
        s.blok(nazwa, (x + rnd.uniform(-1, 1) * rozrzut[0], y + rnd.uniform(-1, 1) * rozrzut[1], z_lico + zn * (g / 2.0 - 0.1)), (w, h, g), kolor,
               rot=(0, 0, rnd.uniform(0, 90)))


def sopel(s, rnd, x, y, z, gr, dl, kolor="go_lod", nazwa="Sopel"):
    """Sopel wiszący w dół z punktu (x, y, z): odwrócony ostrosłup."""
    with s.uklad(pos=(x, y, z), obrot=(180, rnd.uniform(0, 90), 0)):
        _piramida(s, nazwa, 0.0, dl, gr / 2.0, gr / 2.0, gr / 2.0, gr / 2.0, (kolor, kolor, "go_lod_ciemny", kolor))


def menhir(s, rnd, x, z, wys, ry, szer=2.6, snieg=False, mech=False, runa=False, y0=0.0, nazwa="Menhir"):
    """Stojący kamień, lekko pochylony; runa = świecąca kanciasta spirala po stronie +Z (do środka kręgu)."""
    with s.uklad(pos=(x, y0 - 0.5, z), obrot=(rnd.uniform(-7, 7), ry, rnd.uniform(-7, 7))):
        s.blok(nazwa, (0, wys / 2.0, 0), (szer, wys + 1.0, szer * 0.62), "gr_granit")
        s.blok(nazwa + " bark", (szer * 0.2, wys * 0.42, -szer * 0.12), (szer * 0.95, wys * 0.84, szer * 0.74), "gr_granit_jasny",
               rot=(0, rnd.uniform(8, 20), rnd.uniform(-4, 4)))
        if snieg:
            s.blok(nazwa + " śnieg", (0, wys + 0.62, 0), (szer * 1.08, 0.5, szer * 0.72), "go_snieg")
        if mech:
            s.blok(nazwa + " mech", (-szer * 0.2, wys * 0.2, szer * 0.3), (szer * 0.7, wys * 0.4, 0.3), "gr_mech_jasny")
        if runa:
            zf, a = szer * 0.31 + 0.05, min(szer * 0.26, 0.7)
            yc = wys * 0.66
            for cx, cy, sx, sy in ((0, a, 2 * a + 0.2, 0.2), (a, 0, 0.2, 2 * a), (0, -a, 2 * a + 0.2, 0.2), (-a, -a * 0.25, 0.2, 1.5 * a),
                                   (-a * 0.3, a * 0.5, 1.4 * a, 0.2), (a * 0.4, a * 0.1, 0.2, 0.8 * a)):
                s.blok(nazwa + " runa", (cx, yc + cy, zf), (sx, sy, 0.12), "gr_lod", "Neon")


def plotek(s, pts, wys=2.2, nazwa="Barierka", kolor="go_bal", slupki=True):
    """Drewniany płotek po łamanej pts [(x, z), …]: słupek w każdym punkcie i dwie żerdzie na przęsło."""
    for i, (x, z) in enumerate(pts):
        if slupki:
            s.walec(nazwa + " słupek", (x, wys / 2.0 - 0.3, z), 0.24, wys + 0.6, kolor)
        if i:
            a = pts[i - 1]
            for h in (wys * 0.48, wys * 0.9):
                s.belka(nazwa + " żerdź", (a[0], h, a[1]), (x, h, z), 0.2, "go_bal_jasny", "SmoothPlastic", szer=0.2)


def murek(s, rnd, pts, wys=1.25, grub=1.3, nazwa="Murek", kolory=("go_skala_jasna", "go_skala", "go_skala_cien")):
    """Murek z kamieni na sucho po łamanej pts [(x, z), …]: nierówne bloki, co któryś z kamieniem na wierzchu."""
    n = 0
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        dl = math.hypot(x2 - x1, z2 - z1)
        ry = math.degrees(math.atan2(x2 - x1, z2 - z1))
        t = 0.0
        while t < dl - 0.4:
            ll = min(rnd.uniform(2.6, 4.2), dl - t)
            m = (t + ll / 2.0) / dl
            h = wys * rnd.uniform(0.82, 1.15)
            s.blok(nazwa, (x1 + (x2 - x1) * m, h / 2.0 - 0.2, z1 + (z2 - z1) * m), (grub * rnd.uniform(0.9, 1.12), h + 0.4, ll + 0.25),
                   kolory[n % len(kolory)], rot=(0, ry + rnd.uniform(-5, 5), rnd.uniform(-3, 3)))
            if n % 4 == 1:
                s.blok(nazwa + " kamień", (x1 + (x2 - x1) * m, h + 0.12, z1 + (z2 - z1) * m), (grub * 0.8, 0.4, ll * 0.5),
                       kolory[(n + 1) % len(kolory)], rot=(0, ry + rnd.uniform(-12, 12), 0))
            t += ll
            n += 1


def bela_siana(s, rnd, x, z, ry=None):
    """Bela siana jak pianka: leżący kremowy walec z różowym paskiem."""
    ry = rnd.uniform(0, 180) if ry is None else ry
    s.walec("Bela siana", (x, 1.15, z), 1.3, 2.3, "go_siano", os="x", rot=(0, ry, 0))
    s.walec("Bela siana pasek", (x, 1.15, z), 1.34, 0.5, "go_siano_pas", os="x", rot=(0, ry, 0))


def owca(s, rnd, x, z, ry, sk=1.0):
    """Kamienna owca-głaz: tułów z jasnego głazu, ciemny łeb, cztery krótkie nogi, mech na grzbiecie."""
    with s.uklad(pos=(x, 0.0, z), obrot=(0, ry, 0), skala=sk):
        s.blok("Kamienna owca", (0, 1.9, 0), (2.6, 2.2, 3.6), "go_skala_jasna", rot=(rnd.uniform(-6, 6), 0, rnd.uniform(-8, 8)))
        s.blok("Kamienna owca", (0.2, 2.5, -0.4), (2.2, 1.6, 2.4), "go_skala_dal", rot=(rnd.uniform(-10, 10), 25, 8))
        s.blok("Kamienna owca łeb", (0, 2.1, 2.2), (1.3, 1.3, 1.5), "gr_granit_ciemny", rot=(14, 0, 0))
        s.blok("Kamienna owca mech", (0, 3.25, -0.3), (1.8, 0.35, 2.2), "gr_mech_jasny", rot=(0, 20, 0))
        for dx in (-0.8, 0.8):
            for dz in (-1.1, 1.1):
                s.blok("Kamienna owca noga", (dx, 0.4, dz), (0.6, 1.2, 0.6), "gr_granit")
