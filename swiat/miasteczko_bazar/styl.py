# -*- coding: utf-8 -*-
"""Styl „kreskówka low poly” miasteczka (D-168, Karol podpisał 28.11.2026: „Duża przeróbka, lecimy”).

Wzór: podgląd Pawła tools/studio/miasteczko_lowpoly_podglad.luau (Workspace/MiasteczkoLowPolyPodglad) — proste bryły,
czyste kolory, kamienny cokół, parter z tynku z łatami cegieł, piętro wysunięte nad parter z muru pruskiego z GŁADKIEGO
ciemnego drewna, grube kolorowe dachy z wiatrownicami i kalenicą, lukarny, ceglane kominy, świecące okna (Neon) z ramą
i krzyżem szczebliny, skrzynki z kwiatami. Tekstury: te same materiały własne (MaterialVariant) co dotąd — reguły
w tekstury.json dobierają je po NAZWIE części: „Ściana*”/„Piętro”/„Dach szczyt” → tynk z cegłami (CsTex03),
„Cokół kamienny*” → kamień (CsTex01), „Dach połać”/„Lukarna daszek” → dachówka, „Komin” → cegła, „Drzwi skrzydło”,
„Okiennica”, „Kwiaty skrzynka” → deski. Mur pruski („Szachulec*”), ramy okien i futryny są celowo bez reguły —
gładkie ciemne drewno, które czyta się jak kontur. Nowe tekstury z Higgsfield (gont, drewno bez słojów) — etap 2.
Kontur: ciemne listwy z geometrii (wiatrownice, okapy, szachulec), bez Highlight (limit 31 w silniku).

Układ każdej funkcji: lokalny układ Sceny, front = +Z, y w górę. Wszystkie wymiary w studach.
"""
import math

DREWNO_CIEMNE = "3E2A22"     # mur pruski, ramy, futryny (gładkie, bez tekstury)
DREWNO = "6B4630"
DREWNO_JASNE = "A8744A"
KAMIEN = "B4AEBE"
KAMIEN_C = "8E889C"
CEGLA = "BE6852"
OKNO = "FFD068"
TUSZ = "2E2022"
LISCIE = "4F8F4A"
KWIATY = ("EC5460", "FAC846", "F6F0EC", "D66EC8")
OKIENNICE = "56806A"
# kolory dachów domów z uklad.json → grube, czyste kolory jak na referencjach Pawła
DACHY_DOMOW = {"dach_dom_ceglasty": "C8503A", "dach_dom_lupek": "4A6FB0", "drewno": "3F8F5A"}
DACHY_DODATKOWE = ("8A5AB0", "D9802E", "D9608E", "3FA0A0", "C9A43A")   # co trzeci dom: fiolet, pomarańcz, róż, turkus, ochra


def rodzaj_dachu(s, kolor):
    """Przyrostek nazwy połaci wg barwy (etap 2, 28.11.2026): czerwień i pomarańcz → dachówka Lp01 (""), błękit
    i turkus → gont Lp12 (" gont"), reszta (róż, fiolet, zieleń, żółć) → dachówka z mapy do barwienia w kolorze
    budynku (" barwiona") — kod koloru budynku zostaje widoczny."""
    import colorsys
    h = s._kolor(kolor)
    r_, g_, b_ = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    hue = colorsys.rgb_to_hsv(r_, g_, b_)[0] * 360.0
    if hue < 40 or hue >= 345:
        return ""
    if 170 <= hue < 250:
        return " gont"
    return " barwiona"


def ciemniej(s, kolor, f=0.62):
    h = s._kolor(kolor)
    return "%02X%02X%02X" % tuple(int(int(h[i:i + 2], 16) * f) for i in (0, 2, 4))


def jasniej(s, kolor, f=0.35):
    h = s._kolor(kolor)
    return "%02X%02X%02X" % tuple(int(int(h[i:i + 2], 16) + (255 - int(h[i:i + 2], 16)) * f) for i in (0, 2, 4))


# --------------------------------------------------------------------------- drobne elementy
def skrzynka_kwiatow(s, pos, szer, k=0):
    """Skrzynka z kwiatami pod oknem: pos = środek tylnej krawędzi na ścianie (front +Z). Bez kolizji. Części: 2 + n."""
    x, y, z = pos
    with s.cechy(kolizja=False):
        s.blok("Kwiaty skrzynka", (x, y, z + 0.5), (szer, 0.7, 0.9), DREWNO)
        s.blok("Liście", (x, y + 0.45, z + 0.5), (szer - 0.3, 0.4, 0.7), LISCIE)
        n = max(2, int(szer / 1.15))
        with s.cechy(cien=False):
            for i in range(n):
                px = x - szer / 2.0 + (i + 0.5) * szer / n
                s.blok("Kwiat", (px, y + 0.8, z + 0.5), (0.5, 0.5, 0.5), KWIATY[(i + k) % 4], rot=(0, 25 + 20 * i, 0))


def okno(s, pos, sw=2.8, sh=3.0, skrzynka=False, okiennice=None, k=0):
    """Świecące okno: pos = środek na powierzchni ściany, front +Z. Rama i krzyż z gładkiego ciemnego drewna, szyba
    Neon, parapet; opcjonalnie okiennice i skrzynka z kwiatami. Bez kolizji. Części: 5 (+2 okiennice, +2+n skrzynka)."""
    x, y, z = pos
    with s.cechy(kolizja=False):
        s.blok("Rama okna", (x, y, z + 0.1), (sw + 0.8, sh + 0.8, 0.3), DREWNO_CIEMNE)
        with s.cechy(cien=False):
            s.blok("Okno szyba", (x, y, z + 0.2), (sw, sh, 0.3), OKNO, "Neon")
        s.blok("Szczeblina okna", (x, y, z + 0.33), (0.25, sh, 0.25), DREWNO_CIEMNE)
        s.blok("Szczeblina okna", (x, y, z + 0.33), (sw, 0.25, 0.25), DREWNO_CIEMNE)
        s.blok("Okno parapet", (x, y - sh / 2.0 - 0.55, z + 0.4), (sw + 1.4, 0.35, 0.8), DREWNO_JASNE)
        if okiennice:
            for sx in (-1, 1):
                s.blok("Okiennica", (x + sx * (sw / 2.0 + 0.45 + sw * 0.23), y, z + 0.2), (sw * 0.46, sh + 0.5, 0.25), okiennice)
    if skrzynka:
        skrzynka_kwiatow(s, (x, y - sh / 2.0 - 1.25, z), sw + 0.8, k)


def cokol(s, dl, pos, gl=0.5, wys=2.4, ry=0.0, kolizja=False):
    """Kamienny cokół (pas u dołu ściany) długości dl: pos = środek dołu, ry = obrót. Części: 2."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)), s.cechy(kolizja=kolizja):
        s.blok("Cokół kamienny", (0, wys / 2.0, 0), (dl, wys, gl), KAMIEN)
        with s.cechy(kolizja=False):
            s.blok("Gzyms cokołu", (0, wys + 0.15, 0), (dl + 0.2, 0.3, gl + 0.2), KAMIEN_C)


def latarnia(s, pos, ry=0.0):
    """Latarnia low poly: kamienna stopa, ciemny słup, ramię i świecąca klatka z daszkiem. Części: 8."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        s.blok("Cokół kamienny", (0, 0.5, 0), (1.4, 1.0, 1.4), KAMIEN)
        s.blok("Szachulec słup", (0, 4.6, 0), (0.6, 7.6, 0.6), DREWNO_CIEMNE)
        with s.cechy(kolizja=False):
            s.blok("Szachulec ramię", (0, 8.2, 0.9), (0.4, 0.4, 2.2), DREWNO_CIEMNE)
            s.blok("Latarnia rama", (0, 7.2, 1.9), (1.4, 1.8, 1.4), DREWNO_CIEMNE)
            with s.cechy(cien=False):
                s.blok("Latarnia światło", (0, 7.2, 1.9), (1.0, 1.4, 1.6), OKNO, "Neon")
                s.blok("Latarnia światło", (0, 7.2, 1.9), (1.6, 1.4, 1.0), OKNO, "Neon")
            s.ostroslup("Latarnia daszek", (0, 8.1, 1.9), 0.95, 0.95, 0.9, DREWNO_CIEMNE)


# --------------------------------------------------------------------------- dach
def dach(s, W, D, H, kolor, okap=1.8, okap_bok=1.4, grub=1.2, szczyt="FAECD0", T=1.0, lukarny=0, komin=None,
         kolizja=False, k=0):
    """Gruby dach dwuspadowy z kalenicą wzdłuż X. (0, 0, 0) = środek wierzchu ścian, front +Z; W × D = bryła pod dachem.
    Połacie z okapem i ciemnym rantem, wiatrownice wzdłuż szczytów, kalenica, trójkątne szczyty z tynku z murem pruskim
    i okienkiem, lukarny na przedniej połaci (n), ceglany komin z czapą na tylnej połaci (komin = ±1 strona albo None).
    Zwraca {"z_kalenicy": 0, "wys": H, "kat": stopnie}."""
    gont = rodzaj_dachu(s, kolor)
    pol = D / 2.0
    kat = math.degrees(math.atan2(H, pol))
    tg = H / pol
    dl = (pol + okap) / math.cos(math.radians(kat))
    ciemny = ciemniej(s, kolor, 0.6)
    L = W + 2 * okap_bok
    with s.cechy(kolizja=kolizja):
        for obr in (0, 180):
            with s.uklad(pos=(0, H, 0), obrot=(0, obr, 0)), s.uklad(obrot=(kat, 0, 0)):
                s.blok("Dach połać" + gont, (0, grub / 2.0, dl / 2.0), (L, grub, dl), kolor)
                with s.cechy(kolizja=False):
                    s.blok("Okap", (0, grub / 2.0 - 0.1, dl - 0.35), (L + 0.3, grub + 0.5, 0.8), ciemny)
                    for sx in (-1, 1):
                        s.blok("Wiatrownica", (sx * (L / 2.0 + 0.15), grub / 2.0 - 0.05, dl / 2.0), (0.45, grub + 0.7, dl + 0.1), ciemny)
    with s.cechy(kolizja=False):
        s.blok("Kalenica", (0, H + grub * math.cos(math.radians(kat)) + 0.05, 0), (L + 0.4, 0.9, 2.0 * grub * math.sin(math.radians(kat)) + 0.6), ciemny)
        for sx in (-1, 1):                                         # szczyty: tynk, mur pruski, okienko
            s.szczyt("Dach szczyt", (sx * (W / 2.0 - T / 2.0), 0, 0), pol, H, T, szczyt)
            with s.uklad(pos=(sx * W / 2.0, 0, 0), obrot=(0, 90 * sx, 0)):
                s.blok("Szachulec szczytu", (0, H * 0.43, 0.15), (0.6, H * 0.86, 0.3), DREWNO_CIEMNE)
                s.blok("Szachulec szczytu", (0, H * 0.36, 0.15), (D * 0.6, 0.5, 0.3), DREWNO_CIEMNE)
                if H >= 5.0:
                    okno(s, (-D * 0.16, H * 0.2, 0.0), 1.6, 1.8)
    # lukarny na przedniej połaci. 29.11.2026 (Karol: „budynek ma okno w dachu zbugowane”): na niskich dachach lukarna
    # (front w 0,55 połaci, 4,6 st wysokości + daszek 1,8) wystawała ponad kalenicę, a jej okno wisiało nad dachem.
    # Teraz front stoi niżej (0,7 połaci), wysokość wynika z dachu (wierzch daszka ≥ 1,2 st pod kalenicą), tył lukarny
    # chowa się pod połacią, a na dachu, gdzie lukarna z oknem się nie mieści, lukarny nie ma.
    for i in range(lukarny):
        lx = -W / 2.0 + (i + 1) * W / (lukarny + 1)
        zf = pol * 0.7
        sz = 4.0
        yb = H - zf * tg - 0.6
        wys = min(4.6, H - 1.2 - 1.8 - yb)
        if wys < 2.8:
            break
        gl = max(4.4, zf - (H - (yb + wys + 1.8)) / tg + 0.4)
        with s.cechy(kolizja=False):
            s.blok("Lukarna", (lx, yb + wys / 2.0, zf - gl / 2.0), (sz, wys, gl), szczyt)
            okno(s, (lx, yb + wys * 0.5, zf), 1.8, 2.0, k=k + i)
            for sx in (-1, 1):
                s.klin("Lukarna daszek" + gont, (lx + sx * (sz / 4.0 + 0.3), yb + wys + 0.9, zf - gl / 2.0 + 0.2),
                       (gl + 1.2, 1.8, sz / 2.0 + 0.6), kolor, rot=(0, -90 * sx, 0))
            s.blok("Wiatrownica", (lx, yb + wys + 1.85, zf - gl / 2.0 + 0.2), (0.5, 0.5, gl + 1.3), ciemny)
    if komin:
        kx, kz = komin * W * 0.28, -pol * 0.45
        y0 = H - abs(kz) * tg - 1.0
        h = H - y0 + 3.2
        with s.cechy(kolizja=False):
            s.blok("Komin", (kx, y0 + h / 2.0, kz), (2.6, h, 2.6), CEGLA, "Brick")
            s.blok("Komin czapa", (kx, y0 + h + 0.3, kz), (3.3, 0.6, 3.3), KAMIEN)
            s.blok("Komin wylot", (kx, y0 + h + 0.75, kz), (1.6, 0.5, 1.6), "463C40")
    return {"z_kalenicy": 0.0, "wys": H, "kat": kat}


# --------------------------------------------------------------------------- piętro z muru pruskiego
def _sciana_szachulca(s, dl, ph, okna=True, k=0):
    """Pola muru pruskiego na jednej ścianie: (0, 0, 0) = środek ściany na jej powierzchni (wysokość pól ph), +Z na
    zewnątrz. Słupki co ok. 6 st, zastrzały w skrajnych polach, okna w środkowych. Bez kolizji."""
    n = max(2, int(dl / 6.0 + 0.5))
    pw = dl / n
    with s.cechy(kolizja=False):
        for i in range(1, n):
            s.blok("Szachulec słupek", (-dl / 2.0 + i * pw, 0, 0.15), (0.6, ph, 0.3), DREWNO_CIEMNE)
        for i in range(n):
            px = -dl / 2.0 + (i + 0.5) * pw
            if (i == 0 or i == n - 1) and n >= 3:
                zn = 1 if i == 0 else -1
                s.blok("Szachulec zastrzał", (px, 0, 0.12), (0.5, math.hypot(pw, ph) * 0.9, 0.25), DREWNO_CIEMNE,
                       rot=(0, 0, zn * math.degrees(math.atan2(pw, ph))))
            elif okna and pw >= 4.2:
                okno(s, (px, 0.1, 0.0), min(2.8, pw - 2.0), min(3.0, ph - 1.4), skrzynka=(i % 2 == 1), k=k + i)


def pietro(s, W1, D1, hp, kolor, okna_bok=True, k=0, kolizja=True):
    """Piętro z tynku i muru pruskiego: (0, 0, 0) = środek spodu, front +Z. Belka dolna i górna, słupy narożne,
    pola z zastrzałami i oknami na czterech ścianach (boczne bez okien, gdy okna_bok=False)."""
    with s.cechy(kolizja=kolizja):
        s.blok("Piętro", (0, hp / 2.0, 0), (W1, hp, D1), kolor)
    with s.cechy(kolizja=False):
        s.blok("Szachulec belka", (0, 0.42, 0), (W1 + 0.4, 0.76, D1 + 0.4), DREWNO_CIEMNE)
        s.blok("Szachulec belka", (0, hp - 0.42, 0), (W1 + 0.4, 0.76, D1 + 0.4), DREWNO_CIEMNE)
        for sx in (-1, 1):
            for sz in (-1, 1):
                s.blok("Szachulec słup", (sx * (W1 / 2.0 - 0.25), hp / 2.0, sz * (D1 / 2.0 - 0.25)), (0.9, hp - 0.08, 0.9), DREWNO_CIEMNE)
    ph = hp - 1.6
    yc = hp / 2.0
    for obr, dl, odl, ok in ((0, W1, D1 / 2.0, True), (180, W1, D1 / 2.0, True),
                             (90, D1, W1 / 2.0, okna_bok), (-90, D1, W1 / 2.0, okna_bok)):
        with s.uklad(obrot=(0, obr, 0)), s.uklad(pos=(0, yc, odl)):
            _sciana_szachulca(s, dl - 1.0, ph, ok, k=k + obr)


def belki_nawisu(s, W1, z, y):
    """Końce belek stropowych pod wysuniętym piętrem (front): rząd klocków co ok. 3 st."""
    n = max(2, int(W1 / 3.2))
    with s.cechy(kolizja=False):
        for i in range(n + 1):
            s.blok("Szachulec belka stropu", (-W1 / 2.0 + 0.8 + i * (W1 - 1.6) / n, y - 0.36, z), (0.6, 0.6, 1.2), DREWNO_CIEMNE)


# --------------------------------------------------------------------------- dom mieszkalny (zamknięty)
def dom(s, rnd, W=16.0, D=14.0, wys=22.0, kolor_dachu="dach_dom_ceglasty", kolor_sciany="tynk_krem", wariant="a", k=0):
    """Dom low poly (kulisy i domy placyku): (0, 0, 0) = środek obrysu na ziemi, front +Z, mieści się w W × D (okap
    wystaje ≤ 2). Parter z tynku na kamiennym cokole (drzwi, okna ze skrzynkami), piętro z muru pruskiego wysunięte
    o 1 st, gruby dach. wariant: a — kalenica wzdłuż frontu, lukarna; b — szczyt do ulicy; c — dwie lukarny i komin;
    d — sam parter z wysokim dachem i lukarną. Kolizja: parter i piętro (bryły). Części: ok. 70–110."""
    kd = DACHY_DOMOW.get(kolor_dachu, kolor_dachu)
    if k % 3 == 2:
        kd = DACHY_DODATKOWE[(k // 3) % len(DACHY_DODATKOWE)]
    W0, D0 = W - 3.0, D - 3.0                                   # parter (piętro +1 z każdej strony, okap +1,4…1,8)
    h1 = 8.5
    h2 = 0.0 if wariant == "d" else 6.5
    # 29.11.2026 (sesja główna: budynki „strasznie nisko”, mają urosnąć): dom od 27 st ma dwa piętra z muru pruskiego
    n2 = 0 if wariant == "d" else (2 if wys >= 27.0 else 1)
    H = max(5.0, wys - h1 - n2 * h2 - 1.0)
    if wariant == "d":
        H = max(H, 9.0)
    tynk = s._kolor(kolor_sciany)
    # cokół + parter
    s.blok("Ściana parteru", (0, h1 / 2.0, 0), (W0, h1, D0), tynk)
    for obr, dl, odl in ((0, W0, D0 / 2.0), (180, W0, D0 / 2.0), (90, D0, W0 / 2.0), (-90, D0, W0 / 2.0)):
        with s.uklad(obrot=(0, obr, 0)):
            cokol(s, dl + 0.5, (0, 0, odl + 0.15), gl=0.5, wys=2.0)
    with s.cechy(kolizja=False):
        for sx in (-1, 1):
            for sz in (-1, 1):
                s.blok("Szachulec słup", (sx * (W0 / 2.0 - 0.2), (2.35 + h1 - 0.1) / 2.0, sz * (D0 / 2.0 - 0.2)), (0.8, h1 - 2.45, 0.8), DREWNO_CIEMNE)
        # drzwi (zamknięte, przy lewym boku frontu) i schodek
        dx = -W0 * 0.22
        zf = D0 / 2.0
        s.blok("Futryna", (dx, 3.3, zf + 0.15), (3.8, 6.6, 0.3), DREWNO_CIEMNE)
        s.blok("Drzwi skrzydło", (dx, 3.0, zf + 0.3), (2.8, 6.0, 0.3), DREWNO_JASNE, "WoodPlanks")
        s.blok("Drzwi okucie", (dx, 4.5, zf + 0.48), (2.4, 0.3, 0.1), "3C3C46")
        s.blok("Drzwi okucie", (dx, 1.6, zf + 0.48), (2.4, 0.3, 0.1), "3C3C46")
        s.blok("Cokół kamienny schodek", (dx, 0.25, zf + 1.0), (4.4, 0.5, 1.6), KAMIEN_C)
    okno(s, (W0 * 0.24, h1 * 0.58, D0 / 2.0), 2.6, 2.8, skrzynka=True, okiennice=OKIENNICE if k % 2 else None, k=k)
    for sx in (-1, 1):
        with s.uklad(pos=(sx * W0 / 2.0, 0, 0), obrot=(0, 90 * sx, 0)):
            okno(s, (0, h1 * 0.58, 0), 2.4, 2.6, k=k + 1)
    y = h1
    W1, D1 = W0 + 2.0, D0 + 2.0
    for j in range(n2):
        if j == 0:                                              # drugie piętro stoi w obrysie pierwszego — bez belek
            belki_nawisu(s, W1, D1 / 2.0 - 0.6, y)
        with s.uklad(pos=(0, y, 0)):
            pietro(s, W1, D1, h2, tynk, okna_bok=j > 0, k=k + j)
        y += h2
    Wd, Dd = (W1, D1) if h2 > 0 else (W0, D0)
    szczytem = wariant == "b"
    with s.uklad(pos=(0, y, 0), obrot=(0, 90 if szczytem else 0, 0)):
        a, b = (Dd, Wd) if szczytem else (Wd, Dd)
        dach(s, a, b, H, kd, okap=1.4, okap_bok=1.2, szczyt=tynk, lukarny=(0 if szczytem else (2 if wariant == "c" else 1)),
             komin=(1 if k % 3 != 1 else -1) if wariant in ("a", "c", "d") or k % 2 else None, kolizja=True, k=k)


# --------------------------------------------------------------------------- plac budowy („w budowie”)
def rusztowanie(s, W, H, pos=(0, 0, 0), ry=0.0, poziomy=3):
    """Rusztowanie z jasnych żerdzi i desek przed ścianą: pos = środek dołu (front +Z), szerokość W, wysokość H.
    Bez kolizji (gracz przechodzi), oprócz pomostów — też bez, żeby nie blokować podejścia do E. Części: ok. 6 + 4·poziomy."""
    n = max(2, int(W / 5.0) + 1)
    with s.uklad(pos=pos, obrot=(0, ry, 0)), s.cechy(kolizja=False):
        for i in range(n):
            x = -W / 2.0 + i * W / (n - 1)
            for z in (0.0, 2.2):
                s.blok("Rusztowanie żerdź", (x, H / 2.0 + 0.1, z), (0.45, H - 0.2, 0.45), "C8A06A")
        for j in range(poziomy):
            y = (j + 1) * H / (poziomy + 0.4)
            s.blok("Rusztowanie pomost", (0, y, 1.1), (W + 0.6, 0.35, 2.6), "B88A52", "WoodPlanks")
            s.blok("Rusztowanie poręcz", (0, y + 1.4, 2.2), (W, 0.25, 0.25), "C8A06A")
            s.belka("Rusztowanie zastrzał", (-W / 2.0, y - H / (poziomy + 0.4) + 0.3, 2.3), (W / 2.0, y - 0.2, 2.3), 0.3, "B08050", "SmoothPlastic")
        s.blok("Rusztowanie podkład", (0, 0.13, 1.1), (W + 1.0, 0.2, 3.0), "8C6A44", "WoodPlanks")


def tasma(s, a, b, y=2.6, zn=0):
    """Taśma ostrzegawcza żółto-czarna między dwoma słupkami (punkty a, b = (x, z) na ziemi). Bez kolizji."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    ry = math.degrees(math.atan2(-dz, dx))
    with s.uklad(pos=((a[0] + b[0]) / 2.0, 0, (a[1] + b[1]) / 2.0), obrot=(0, ry, 0)), s.cechy(kolizja=False):
        for x in (-L / 2.0, L / 2.0):
            s.blok("Pachołek taśmy", (x, y / 2.0 + 0.1, 0), (0.4, y + 0.2, 0.4), "E8E2D6")
            s.blok("Pachołek stopa", (x, 0.15, 0), (1.0, 0.3, 1.0), "D9502E")
        n = max(2, int(L / 1.6))
        for i in range(n):
            s.blok("Taśma", (-L / 2.0 + (i + 0.5) * L / n, y - 0.1 - 0.15 * math.sin(math.pi * (i + 0.5) / n), 0),
                   (L / n + 0.02, 0.35, 0.08), "F2C230" if (i + zn) % 2 == 0 else "2A2426")


def tabliczka_budowy(s, pos, ry=0.0, napis_kolor="F2C230"):
    """Tabliczka „w budowie” z młotkiem (bez napisów — rysunek): dwa słupki, deska, żółta plakietka z ukośnym
    młotkiem (trzonek + obuch). Bez kolizji. Części: ok. 9."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)), s.cechy(kolizja=False):
        for x in (-1.4, 1.4):
            s.blok("Słupek tabliczki", (x, 1.9, 0), (0.4, 3.8, 0.4), DREWNO)
        s.blok("Tabliczka deska", (0, 3.4, 0.25), (4.2, 2.6, 0.3), DREWNO_JASNE, "WoodPlanks")
        s.blok("Tabliczka rama", (0, 3.4, 0.15), (4.6, 3.0, 0.2), DREWNO_CIEMNE)
        s.blok("Tabliczka plakietka", (0, 3.4, 0.45), (3.0, 1.9, 0.12), napis_kolor)
        with s.uklad(pos=(0, 3.4, 0.55), obrot=(0, 0, -35)):
            s.blok("Młotek trzonek", (0, -0.15, 0), (0.28, 1.6, 0.1), DREWNO_CIEMNE)
            s.blok("Młotek obuch", (0, 0.65, 0), (1.1, 0.42, 0.12), "3C3C46")
        for i, x in enumerate((-1.05, 1.05)):
            s.blok("Tabliczka pas", (x, 2.65, 0.47), (0.7, 0.3, 0.1), "2A2426" if i else "F2C230")


def sterta_desek(s, pos, ry=0.0, n=4):
    """Sterta desek do budowy (z kolizją niska). Części: n."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        for i in range(n):
            s.blok("Deski sterta", (0.15 * (i % 2), 0.2 + 0.4 * i, 0), (6.0 - 0.4 * i, 0.4, 1.2 + 0.6 * (i % 2)),
                   "C29256" if i % 2 else "A8744A", "WoodPlanks", rot=(0, 4 * (i % 3) - 4, 0))


# --------------------------------------------------------------------------- wnętrza (28.11.2026: „trochę elementów w nowym stylu”)
def dywan(s, pos, w, d, kolor="B8473C", ry=0.0):
    """Dywan na posadzce (bez kolizji i cienia): rant, środek, dwa pasy. pos = środek na wierzchu posadzki. Części: 4."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)), s.cechy(kolizja=False, cien=False):
        s.blok("Dywan rant", (0, 0.03, 0), (w, 0.06, d), ciemniej(s, kolor, 0.7), "Fabric")
        s.blok("Dywan", (0, 0.07, 0), (w - 0.8, 0.06, d - 0.8), kolor, "Fabric")
        for zn in (-1, 1):
            s.blok("Dywan pas", (0, 0.12, zn * (d / 2.0 - 1.2)), (w - 1.4, 0.06, 0.35), "F2C230", "Fabric")


def polka_scienna(s, pos, dl, ry=0.0, k=0):
    """Półka na ścianie z garnkami, księgami i świecą (bez kolizji): pos = środek tylnej krawędzi na ścianie, front +Z."""
    kol = ("5A7FB8", "B8473C", "4F8F4A", "D9A441", "8A5AB0")
    with s.uklad(pos=pos, obrot=(0, ry, 0)), s.cechy(kolizja=False):
        s.blok("Półka", (0, 0, 0.6), (dl, 0.3, 1.2), DREWNO_JASNE, "WoodPlanks")
        for sx in (-1, 1):
            s.blok("Szachulec wspornik", (sx * (dl / 2.0 - 0.6), -0.55, 0.35), (0.3, 0.8, 0.7), DREWNO_CIEMNE)
        x = -dl / 2.0 + 0.7
        i = 0
        while x < dl / 2.0 - 0.6:
            if i % 3 == 2:
                s.walec("Garnek", (x, 0.6, 0.6), 0.45, 0.9, kol[(i + k) % 5], os="y")
                x += 1.2
            else:
                s.blok("Księga", (x, 0.75, 0.6), (0.35, 1.2, 0.9), kol[(i + k) % 5], rot=(0, 0, 6 if i % 2 else -4))
                x += 0.5
            i += 1


def beczki(s, pos, ry=0.0):
    """Dwie beczki low poly z obręczami (kolizja korpusów) — narożnik wnętrza. Części: 6."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        for x, h in ((0.0, 3.2), (2.4, 2.6)):
            s.walec("Beczka", (x, h / 2.0, 0), 1.1, h, "9A6438", "Wood", os="y")
            with s.cechy(kolizja=False):
                for y in (0.5, h - 0.5):
                    s.walec("Beczka obręcz", (x, y, 0), 1.16, 0.22, "3C3C46", os="y")


# --------------------------------------------------------------------------- etap 2 (28.11.2026): stragany, drzewa, studnia, mury
def stragan(s, pos, ry=0.0, kolory=("C8503A", "F6F0EC"), towar="jablka"):
    """Stragan low poly 10 × 7 (ten sam obrys co dawny): cztery proste słupy z ciemnego drewna, lada z desek (kolizja),
    blat, skośna markiza w pasy dwóch kolorów z ząbkami, towar na blacie. Front (lada) od strony +Z. Części: ok. 30."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        with s.cechy(kolizja=False):
            for sx in (-1, 1):
                for sz in (-1, 1):
                    h = 9.2 if sz < 0 else 7.6
                    s.blok("Szachulec słup", (sx * 4.6, h / 2.0, sz * 3.0), (0.6, h, 0.6), DREWNO_CIEMNE)
        s.blok("Stragan lada", (0, 1.7, 2.0), (9.6, 3.4, 2.6), DREWNO_JASNE, "WoodPlanks")
        with s.cechy(kolizja=False):
            s.blok("Stragan blat", (0, 3.55, 2.0), (10.4, 0.4, 3.2), DREWNO, "WoodPlanks")
            s.blok("Szachulec listwa", (0, 2.2, 3.35), (9.7, 0.35, 0.12), DREWNO_CIEMNE)
            kat = math.degrees(math.atan2(1.6, 7.0))
            with s.uklad(pos=(0, 8.45, 0), obrot=(kat, 0, 0)):
                n = 7
                pas = 11.0 / n
                for i in range(n):
                    kol = kolory[i % 2]
                    s.blok("Stragan markiza", (-5.5 + (i + 0.5) * pas, 0.04 * (i % 2), 0), (pas, 0.35, 7.6), kol, "Fabric")
                    s.blok("Stragan ząbek", (-5.5 + (i + 0.5) * pas, -0.5, 3.85), (pas - 0.3, 0.8, 0.25), kolory[0], "Fabric")
            y = 3.75
            if towar == "chleby":
                for i, x in enumerate((-3.0, -1.0, 1.0)):
                    s.blok("Towar chleb", (x, y + 0.55, 2.0), (1.8, 1.1, 1.2), "C98A4A", rot=(0, 15 * (i - 1), 0))
                s.blok("Towar ser", (3.0, y + 0.6, 2.0), (1.8, 1.2, 1.8), "F2C230")
            elif towar == "klocki":
                for i, (x, k) in enumerate(((-3.2, "D9502E"), (-1.4, "4A6FB0"), (0.4, "F2C230"), (2.2, "4F8F4A"))):
                    s.blok("Towar klocek", (x, y + 0.5, 2.0), (1.5, 1.0, 1.0), k, rot=(0, 10 * (i % 2), 0))
                    s.walec("Towar klocek wypustka", (x, y + 1.15, 2.0), 0.3, 0.3, k, os="y")
            else:
                for i, x in enumerate((-3.0, 0.0, 3.0)):
                    s.blok("Skrzynia", (x, y + 0.6, 2.0), (2.4, 1.2, 1.8), "9A6438", "WoodPlanks")
                    for j in range(3):
                        s.kula("Towar jabłko", (x - 0.7 + 0.7 * j, y + 1.4, 2.0 + 0.3 * ((i + j) % 2 - 0.5)), 0.7,
                               "D9302E" if i != 1 else "8BC34A")


def drzewo(s, pos, rnd=None, skala=1.0, owoce=False, ry=None):
    """Drzewo liściaste low poly: prosty pień i korona z trzech brył (duża, średnia, mała) lekko obróconych. Pień
    z kolizją, korona bez. Części: 4–7."""
    import random as _r
    r = rnd or _r.Random(1)
    k = skala
    with s.uklad(pos=pos, obrot=(0, r.uniform(0, 90) if ry is None else ry, 0)):
        s.blok("Drzewo pień", (0, 2.6 * k, 0), (1.5 * k, 5.2 * k, 1.5 * k), "8A5A36", "Wood")
        with s.cechy(kolizja=False):
            s.blok("Drzewo korona", (0, 7.2 * k, 0), (8.0 * k, 5.4 * k, 8.0 * k), "4E9A44", rot=(0, r.uniform(0, 45), 0))
            s.blok("Drzewo korona", (0.6 * k, 10.4 * k, -0.4 * k), (5.6 * k, 3.6 * k, 5.6 * k), "62B04F", rot=(0, r.uniform(0, 45), 0))
            s.blok("Drzewo korona", (-0.3 * k, 12.6 * k, 0.3 * k), (3.0 * k, 2.2 * k, 3.0 * k), "7CC45A", rot=(0, r.uniform(0, 45), 0))
            if owoce:
                for x, y, z in ((3.2, 7.6, 2.0), (-2.6, 8.4, 3.0), (1.0, 6.4, -3.4)):
                    s.kula("Drzewo jabłko", (x * k, y * k, z * k), 0.9 * k, "D9302E")


def swierk(s, pos, rnd=None, skala=1.0, ry=None):
    """Świerk low poly: pień i trzy ostrosłupy jeden nad drugim (jak na podglądzie Pawła). Części: 13."""
    import random as _r
    r = rnd or _r.Random(2)
    k = skala
    with s.uklad(pos=pos, obrot=(0, r.uniform(0, 90) if ry is None else ry, 0)):
        s.blok("Drzewo pień", (0, 1.8 * k, 0), (1.3 * k, 3.6 * k, 1.3 * k), "7A4E30", "Wood")
        with s.cechy(kolizja=False):
            for i, (a, h, y0) in enumerate(((4.4, 6.0, 2.8), (3.4, 5.0, 6.4), (2.3, 4.4, 9.6))):
                s.ostroslup("Iglak igły", (0, y0 * k, 0), a * k, a * k, h * k, ("2F6E3E", "377A45", "3F8A4C")[i])


def studnia(s):
    """Studnia low poly (punkt orientacyjny placyku, D-168): kamienna cembrowina z ośmiu bloków (kolizja), woda, dwa
    słupy z gładkiego ciemnego drewna, daszek dwuspadowy z gontem, kołowrót z liną i wiadrem; z tyłu cokół z wielkim
    klockiem — pomnik Pierwszego Klocka. Front (kołowrót) ku +Z. Mieści się w 18 × 18. Części: ok. 40."""
    R = 4.2
    for i in range(8):
        a = i * math.pi / 4.0
        with s.uklad(pos=(R * math.sin(a), 0, R * math.cos(a)), obrot=(0, math.degrees(a), 0)):
            s.blok("Cembrowina kamień", (0, 1.4, 0), (3.6, 2.8, 1.2), KAMIEN if i % 2 else KAMIEN_C)
            with s.cechy(kolizja=False):
                s.blok("Cembrowina czapa", (0, 2.95, 0), (3.8, 0.3, 1.5), KAMIEN_C)
    with s.cechy(kolizja=False, cien=False):
        s.walec("Woda", (0, 2.0, 0), 3.6, 0.2, "4AA8D8", os="y")
    with s.cechy(kolizja=False):
        for sx in (-1, 1):
            s.blok("Szachulec słup", (sx * 4.2, 5.4, 0), (0.7, 10.8, 0.7), DREWNO_CIEMNE)
        kat = math.degrees(math.atan2(2.4, 3.4))
        for zn in (1, -1):
            with s.uklad(pos=(0, 11.6, 0), obrot=(0, 0 if zn > 0 else 180, 0)), s.uklad(obrot=(kat, 0, 0)):
                s.blok("Dach połać gont", (0, 0.3, 2.4), (11.0, 0.6, 4.9), "4A6FB0")
                s.blok("Okap", (0, 0.25, 4.7), (11.2, 0.8, 0.5), "2E4470")
        s.blok("Kalenica", (0, 12.1, 0), (11.4, 0.6, 0.9), "2E4470")
        s.walec("Kołowrót", (0, 7.4, 0), 0.45, 8.0, DREWNO, os="x")
        s.blok("Kołowrót korba", (4.9, 7.4, 0.6), (0.3, 0.3, 1.6), DREWNO_CIEMNE)
        s.blok("Lina", (0, 5.6, 0), (0.15, 3.6, 0.15), "C8B48A")
        s.walec("Wiadro", (0, 3.4, 0), 0.75, 1.2, "9A6438", "Wood", os="y")
        s.walec("Wiadro obręcz", (0, 3.8, 0), 0.8, 0.2, "3C3C46", os="y")
    with s.uklad(pos=(0, 0, -7.0)):                              # pomnik Pierwszego Klocka (z tyłu studni)
        s.blok("Cokół kamienny pomnik", (0, 1.0, 0), (4.4, 2.0, 3.0), KAMIEN)
        with s.cechy(kolizja=False):
            s.blok("Gzyms cokołu", (0, 2.15, 0), (4.8, 0.3, 3.4), KAMIEN_C)
            s.blok("Klocek pomnik", (0, 3.4, 0), (3.6, 2.2, 1.8), "D9302E")
            for x in (-0.9, 0.9):
                s.walec("Klocek pomnik wypustka", (x, 4.75, 0), 0.55, 0.5, "D9302E", os="y")


def fontanna(s):
    """Fontanna życzeń (29.11.2026, Karol: „poprawić fontannę”; pomysł D-174 — wrzucasz Rybki, słyszysz historię):
    zastępuje studnię z daszkiem. Kamienny krąg bruku z obwódką, ośmioboczna niecka (kolizja) z przezroczystą wodą,
    na dnie złote rybki-monety (to tu gracz wrzuci Rybki), kolumna z górną misą, z której spływa osiem strumieni,
    na szczycie złota ryba wyskakująca z wody i tryskająca do góry. Front (+Z, ku placowi) zostaje wolny pod przyszłą
    podpowiedź E: tabliczka z rybką na niecce i niewidzialny zaczep „Zaczep fontanny (D-174)”. Z tyłu cokół z wielkim
    klockiem — pomnik Pierwszego Klocka jak dotąd. Mieści się w 18 × 18, niecka nie wychodzi dalej niż dawna
    cembrowina (wolny pas przed salą Training Center, 26.11). Części: ok. 60."""
    WODA, STRUMIEN = "5FC0E8", "A8E2F8"
    with s.cechy(kolizja=False, cien=False):
        s.walec("Krąg fontanny obwódka", (0, 0.04, 0), 7.9, 0.06, KAMIEN_C, os="y")
        s.walec("Krąg fontanny", (0, 0.06, 0), 7.4, 0.06, "C2B5A2", os="y")
    R = 4.0
    bok = 2 * (R + 0.6) * math.tan(math.pi / 8.0) + 0.05
    for i in range(8):
        a = i * math.pi / 4.0 + math.pi / 8.0
        with s.uklad(pos=(R * math.sin(a), 0, R * math.cos(a)), obrot=(0, math.degrees(a), 0)):
            s.blok("Cembrowina kamień", (0, 0.85, 0), (bok, 1.7, 1.2), KAMIEN if i % 2 else KAMIEN_C)
            with s.cechy(kolizja=False):
                s.blok("Cembrowina czapa", (0, 1.85, 0.05), (bok + 0.25, 0.3, 1.55), KAMIEN_C)
    with s.cechy(kolizja=False, cien=False):
        s.walec("Dno fontanny", (0, 0.3, 0), 3.9, 0.3, "2E6E9E", os="y")
        for x, z, k in ((1.6, 1.2, 20), (-1.9, 0.6, -35), (0.4, -2.1, 70), (-0.8, 2.3, 5), (2.3, -0.9, -60), (-2.4, -1.5, 40)):
            s.blok("Rybka moneta", (x, 0.5, z), (0.6, 0.12, 0.3), "F2B030", rot=(0, k, 0))
        s.walec("Woda fontanny", (0, 1.35, 0), 3.75, 0.15, WODA, os="y", alfa=0.35)
    s.walec("Kolumna fontanny", (0, 2.45, 0), 0.8, 4.3, KAMIEN, os="y")
    with s.cechy(kolizja=False):
        s.walec("Misa fontanny", (0, 4.9, 0), 2.2, 0.6, KAMIEN_C, os="y")
        s.walec("Misa fontanny stopa", (0, 4.45, 0), 1.2, 0.4, KAMIEN, os="y")
        with s.cechy(cien=False):
            s.walec("Woda misy", (0, 5.24, 0), 1.95, 0.1, WODA, os="y", alfa=0.25)
            for i in range(8):
                a = i * math.pi / 4.0
                s.blok("Woda strumień", (2.15 * math.sin(a), 3.3, 2.15 * math.cos(a)), (0.45, 3.7, 0.12), STRUMIEN,
                       rot=(0, math.degrees(a), 0), alfa=0.45)
        # złota ryba na szczycie, wyskakująca z misy: profil w płaszczyźnie XY (widać ją z placu), pysk w górę
        s.walec("Postument ryby", (0, 5.6, 0), 0.55, 0.8, KAMIEN, os="y")
        with s.uklad(pos=(-0.5, 7.3, 0), obrot=(0, 0, 58)):          # oś ryby = +X lokalnie, pysk na +X
            s.blok("Rybka złota tułów", (0, 0, 0), (2.8, 1.6, 0.9), "F2B030")
            s.blok("Rybka złota brzuch", (0.1, -0.55, 0), (2.2, 0.6, 0.95), "FFD34D")
            s.blok("Rybka złota pysk", (1.45, 0, 0), (1.1, 1.1, 0.85), "F2B030", rot=(0, 0, 45))
            for zn in (-1, 1):
                s.blok("Rybka złota ogon", (-1.85, 0.45 * zn, 0), (1.5, 0.45, 0.3), "E07A2E", rot=(0, 0, 35 * zn))
                s.kula("Oko", (1.05, 0.3, 0.47 * zn), 0.28, TUSZ)
            s.blok("Rybka złota płetwa", (-0.1, 0.95, 0), (1.1, 0.6, 0.25), "E07A2E", rot=(0, 0, 18))
            s.blok("Rybka złota płetwa", (0.2, -0.75, 0.5), (0.7, 0.35, 0.2), "E07A2E", rot=(0, 0, -25))
        # strumień z pyska: łuk z kilku przezroczystych odcinków, kończy się w niecce
        k = math.radians(58)
        x0, y0 = -0.5 + 2.0 * math.cos(k), 7.3 + 2.0 * math.sin(k)
        pkt = [(x0 + 0.55 * u, y0 + 1.6 * u - 0.55 * u * u) for u in [i * 0.55 for i in range(9)]]
        pkt = [p_ for p_ in pkt if p_[1] > 1.3]
        with s.cechy(cien=False):
            for (xa, ya), (xb, yb) in zip(pkt, pkt[1:]):
                dl = math.hypot(xb - xa, yb - ya)
                s.blok("Woda strumień ryby", ((xa + xb) / 2.0, (ya + yb) / 2.0, 0), (0.28, dl + 0.05, 0.28), STRUMIEN,
                       rot=(0, 0, -math.degrees(math.atan2(xb - xa, yb - ya))), alfa=0.4)
        # przód (+Z): tabliczka z rybką na niecce i zaczep przyszłej podpowiedzi E (D-174) — nic tu nie stoi
        zf = R + 0.62
        s.blok("Tabliczka fontanny", (0, 0.95, zf), (1.7, 0.9, 0.1), "3E2A22")
        s.blok("Rybka symbol", (0, 0.95, zf + 0.06), (0.8, 0.35, 0.05), "F2B030")
        s.blok("Zaczep fontanny (D-174)", (0, 2.6, zf + 1.4), (1.0, 1.0, 1.0), "FFF6E0", alfa=1.0)
        # cztery niskie słupki z kulą na ukosach kręgu (bez kolizji)
        for i in range(4):
            a = math.pi / 4.0 + i * math.pi / 2.0
            x, z = 6.6 * math.sin(a), 6.6 * math.cos(a)
            s.blok("Pachołek fontanny", (x, 0.6, z), (0.7, 1.2, 0.7), KAMIEN_C)
            s.kula("Kula słupka", (x, 1.45, z), 0.6, "F2B030")
    with s.uklad(pos=(0, 0, -7.0)):                              # pomnik Pierwszego Klocka (z tyłu fontanny)
        s.blok("Cokół kamienny pomnik", (0, 1.0, 0), (4.4, 2.0, 3.0), KAMIEN)
        with s.cechy(kolizja=False):
            s.blok("Gzyms cokołu", (0, 2.15, 0), (4.8, 0.3, 3.4), KAMIEN_C)
            s.blok("Klocek pomnik", (0, 3.4, 0), (3.6, 2.2, 1.8), "D9302E")
            for x in (-0.9, 0.9):
                s.walec("Klocek pomnik wypustka", (x, 4.75, 0), 0.55, 0.5, "D9302E", os="y")


def mur(s, a, b, wys):
    """Odcinek muru miejskiego low poly: korpus z kolizją (kamień), kamienny cokół, czapa i blanki co 3,2 st."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    ry = math.degrees(math.atan2(-dz, dx))
    with s.uklad(pos=((a[0] + b[0]) / 2.0, 0.3, (a[1] + b[1]) / 2.0), obrot=(0, ry, 0)):
        s.blok("Kamień muru", (0, wys / 2.0, 0), (L, wys, 1.8), "D8CFC4")
        with s.cechy(kolizja=False):
            s.blok("Cokół kamienny muru", (0, 1.1, 0), (L + 0.2, 2.2, 2.3), KAMIEN_C)
            s.blok("Mur czapa", (0, wys + 0.2, 0), (L + 0.3, 0.4, 2.2), KAMIEN_C)
            x = -L / 2.0 + 1.0
            while x < L / 2.0 - 0.8:
                s.blok("Kamień muru blanka", (x, wys + 1.1, 0), (1.6, 1.4, 1.9), "D8CFC4")
                x += 3.2


def scianka(s, pos, dl, wys=10.0, ry=0.0):
    """Ścianka-łącznik między budynkami (zamyka szczelinę): kamień z kolizją, cokół i drewniana czapa. Części: 3."""
    with s.uklad(pos=pos, obrot=(0, ry, 0)):
        s.blok("Kamień muru łącznik", (0, wys / 2.0, 0), (dl, wys, 1.6), "D8CFC4")
        with s.cechy(kolizja=False):
            s.blok("Cokół kamienny łącznika", (0, 1.1, 0), (dl + 0.3, 2.2, 2.0), KAMIEN_C)
            s.blok("Szachulec czapa", (0, wys + 0.25, 0), (dl + 0.5, 0.5, 2.1), DREWNO_CIEMNE)
