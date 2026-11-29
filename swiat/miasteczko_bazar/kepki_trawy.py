# -*- coding: utf-8 -*-
"""Zielsko na starym placu — niskie kępki trawy, chwasty, drobne kwiatki, kamyki i opadłe liście (29.11.2026).

Karol 29.11: „W mieście również dodaj jakieś tekstury do podłogi, na przykład jakieś trawy pomiędzy tym, jakieś pęknięcia,
żeby to nie wyglądało takie plain, takie repeating”. Pęknięcia i trawa w fugach to tekstura bruku (osobna praca); tu jest
część 3D na wysokości oczu: to, co NATURALNIE wyrasta na starym placu — u podstawy murów i ścian domów, przy schodkach
i progach, wokół nóg ławek i latarń, przy skrzyniach i beczkach, pod straganami, przy pniach drzew, przy kręgu fontanny
(od zewnątrz) i w narożnikach. Nieregularnie, w małych grupkach (w zakamarkach gęściej), prawie nic na środku placu.

Jak działa (bez ręcznych współrzędnych — cały układ miasteczka czyta się z już zbudowanej sceny):
  1. z części sceny (niskie bryły wokół ziemi, kolizja albo nie) powstaje siatka zajętości 0,25 st, z etykietą rodzaju
     przeszkody (mur, ławka, latarnia, fontanna, stragan, rekwizyt, pień, budynek);
  2. strefy bez zielska: wnętrza budynków, ścieżki-kody i start (z marginesem), punkty E i wejścia (znaczniki),
     pas przed Training Center (test 6a trening_proba), przejście do Bramy Leśnej i korytarz do Lasu, wybieg zagrody;
  3. miejsca przy przeszkodach (0,4–1,2 st od krawędzi) dostają wagę rosnącą z „zamknięciem” otoczenia (kąty i zakamarki
     ważą najwięcej) i malejącą z odległością od startu; grupki losuje się z własnym ziarnem, z odstępem min. 3 st, z
     gwarancją dla rodzajów przeszkód (latarnie, ławki, fontanna, beczki i skrzynie, stragany, schodki, pnie, mury) oraz
     kilkoma pojedynczymi elementami na otwartym placu (reszta placu zostaje czysta);
  4. grupka = pas trawy wzdłuż podstawy ściany (kolce co ok. 0,45 st na pasie ciemnej ziemi — „kreska” 2E2022), kępa
     (3–6 wąskich klinów narożnych wysokości 0,4–0,95 st w 2–3 odcieniach zieleni, na ciemnej tarczy), czasem kwiatki
     (łodyżka + główka: żółte, białe, fioletowe), chwast (płaska rozeta z 4 liści) i kamyki lub opadłe liście.

Wszystko bez kolizji (flaga 1) i bez cienia (flaga 2), w osobnej grupie `Rekwizyty/Zielsko`; w Studio łatka
(`lataka_studio.py`) dodatkowo ustawia CanQuery = CanTouch = CanCollide = false (format części nie niesie CanQuery, więc po
pełnej przebudowie: `lataka_studio.py --tylko-zapytania`). Budżet ok. 300 części (miasteczko: cel 8000). Wynik
deterministyczny (własne ziarno, wywołanie po całej scenie i przed dalekim miastem — reszta sceny się nie zmienia).
Nazwy części celowo NIE pasują do reguł tekstur (tekstury.json: „Kamień”, „Krzak*”, „Liście”, „Kwiat”…): zielsko jest
gładkie, w kolorach low poly.
"""
import bisect
import math
import random

from swiat.biblioteka.scena import KULA, WALEC, macierz_obrotu, razy_wektor

GRUPA = "Rekwizyty/Zielsko"
KROK = 0.25
BUDZET = 285            # docelowa liczba części; twardy limit zlecenia: ok. 300
TWARDY = 300
TUSZ = "2E2022"

# kody rodzajów przeszkód (etykiety siatki)
BUDYNEK, MUR, STRAGAN, REKWIZYT, PIEN, LATARNIA, LAWKA, FONTANNA, BRZEG, SCHODEK = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
# waga rodzaju przeszkody przy losowaniu i liczba gwarantowanych grupek (o ile miejsce na to pozwala)
WAGA = {BUDYNEK: 1.0, MUR: 1.0, STRAGAN: 1.0, REKWIZYT: 1.4, PIEN: 1.3, LATARNIA: 1.5, LAWKA: 1.6, FONTANNA: 1.3, BRZEG: 0.3,
        SCHODEK: 1.6}
GWARANCJA = ((LATARNIA, 10), (LAWKA, 5), (FONTANNA, 4), (REKWIZYT, 5), (STRAGAN, 3), (SCHODEK, 3), (PIEN, 1), (MUR, 4))
ODSTEP = 3.0            # najmniejsza odległość środków grupek (st)
# przy gwarantowanych grupkach przy jednym przedmiocie (latarnia, ławka, fontanna) odstęp większy: jedna grupka na przedmiot
ODSTEP_RODZAJU = {LATARNIA: 6.0, LAWKA: 5.0, FONTANNA: 6.0, REKWIZYT: 4.0}
ZASIEG_WIDOKU = 34.0    # st: waga miejsca maleje z odległością od startu gracza (widoczność z uliczki i placu) jak 1 / (1 + (d / zasięg)²)

TRAWY = (("3E7F3C", "5BA24B", "84C25A"), ("48893F", "66AE50", "95CC63"), ("3A7A46", "4F9A52", "7DBC64"))
SUCHA = "B9BC55"
CHWAST = ("72B250", "4F903D", "A5C95C")
KWIATY = (("F7C93B", None), ("F6F0EC", "F2B63A"), ("9B6BD3", "F7E58A"), ("B58AE3", "F7E58A"), ("F6F0EC", "F2B63A"))
KAMYKI = ("A39DB0", "8E889C", "B9B2AC", "7A7488", "ABA4A0")
LISCIE = ("C98A3C", "B5573A", "D9AE4A", "A8683A")


# =========================================================================== siatka zajętości
class Siatka:
    def __init__(self, x0, x1, z0, z1):
        self.x0, self.z0 = x0, z0
        self.nx = int(math.ceil((x1 - x0) / KROK))
        self.nz = int(math.ceil((z1 - z0) / KROK))
        n = self.nx * self.nz
        self.zaj = bytearray(n)         # 1 = przeszkoda
        self.etyk = bytearray(n)        # rodzaj przeszkody
        self.zak = bytearray(n)         # 1 = strefa bez zielska
        self.odl = None

    def komorka(self, x, z):
        ix, iz = int(math.floor((x - self.x0) / KROK)), int(math.floor((z - self.z0) / KROK))
        if 0 <= ix < self.nx and 0 <= iz < self.nz:
            return ix, iz
        return None

    def srodek(self, ix, iz):
        return self.x0 + (ix + 0.5) * KROK, self.z0 + (iz + 0.5) * KROK

    def wielokat(self, ot, tab, wart, tol=0.0, etyk=None):
        """Wypełnia komórki, których środek leży wewnątrz wypukłego wielokąta `ot` powiększonego o `tol` st."""
        if len(ot) < 3:
            return
        xs, zs = [p[0] for p in ot], [p[1] for p in ot]
        i0 = max(0, int(math.floor((min(xs) - tol - self.x0) / KROK)))
        i1 = min(self.nx - 1, int(math.floor((max(xs) + tol - self.x0) / KROK)))
        j0 = max(0, int(math.floor((min(zs) - tol - self.z0) / KROK)))
        j1 = min(self.nz - 1, int(math.floor((max(zs) + tol - self.z0) / KROK)))
        pole = sum(ot[i][0] * ot[(i + 1) % len(ot)][1] - ot[(i + 1) % len(ot)][0] * ot[i][1] for i in range(len(ot)))
        znak = 1.0 if pole > 0 else -1.0
        kraw = []
        for i in range(len(ot)):
            a, b = ot[i], ot[(i + 1) % len(ot)]
            ex, ez = b[0] - a[0], b[1] - a[1]
            kraw.append((a[0], a[1], ex, ez, math.hypot(ex, ez)))
        for j in range(j0, j1 + 1):
            pz = self.z0 + (j + 0.5) * KROK
            for i in range(i0, i1 + 1):
                px = self.x0 + (i + 0.5) * KROK
                ok = True
                for ax, az, ex, ez, L in kraw:
                    if znak * (ex * (pz - az) - ez * (px - ax)) < -tol * L:
                        ok = False
                        break
                if ok:
                    k = j * self.nx + i
                    tab[k] = wart
                    if etyk is not None:
                        self.etyk[k] = etyk

    def kolo(self, x, z, r, tab, wart=1):
        i0, i1 = int(math.floor((x - r - self.x0) / KROK)), int(math.floor((x + r - self.x0) / KROK))
        j0, j1 = int(math.floor((z - r - self.z0) / KROK)), int(math.floor((z + r - self.z0) / KROK))
        for j in range(max(0, j0), min(self.nz - 1, j1) + 1):
            for i in range(max(0, i0), min(self.nx - 1, i1) + 1):
                px, pz = self.srodek(i, j)
                if (px - x) ** 2 + (pz - z) ** 2 <= r * r:
                    tab[j * self.nx + i] = wart

    def odleglosci(self):
        """Odległość (st) od najbliższej przeszkody — dwuprzebiegowa transformata (wagi 1 i √2)."""
        nx, nz = self.nx, self.nz
        INF = 1e9
        d = [0.0 if self.zaj[k] else INF for k in range(nx * nz)]
        r2 = 2 ** 0.5
        for j in range(nz):
            for i in range(nx):
                k = j * nx + i
                v = d[k]
                if v == 0.0:
                    continue
                if i > 0:
                    v = min(v, d[k - 1] + 1.0)
                if j > 0:
                    v = min(v, d[k - nx] + 1.0)
                    if i > 0:
                        v = min(v, d[k - nx - 1] + r2)
                    if i < nx - 1:
                        v = min(v, d[k - nx + 1] + r2)
                d[k] = v
        for j in range(nz - 1, -1, -1):
            for i in range(nx - 1, -1, -1):
                k = j * nx + i
                v = d[k]
                if v == 0.0:
                    continue
                if i < nx - 1:
                    v = min(v, d[k + 1] + 1.0)
                if j < nz - 1:
                    v = min(v, d[k + nx] + 1.0)
                    if i < nx - 1:
                        v = min(v, d[k + nx + 1] + r2)
                    if i > 0:
                        v = min(v, d[k + nx - 1] + r2)
                d[k] = v
        self.odl = [x * KROK for x in d]
        # tablica sum do zliczania zajętych komórek w oknie (zamknięcie otoczenia)
        S = [[0] * (nx + 1) for _ in range(nz + 1)]
        for j in range(nz):
            w = 0
            for i in range(nx):
                w += self.zaj[j * nx + i]
                S[j + 1][i + 1] = S[j][i + 1] + w
        self.suma = S

    def zamkniecie(self, ix, iz, pol=16):
        """Udział zajętych komórek w oknie ±pol komórek (±4 st): kąt wewnętrzny ≈ 0,75, ściana ≈ 0,5, otwarcie ≈ 0."""
        i0, i1 = max(0, ix - pol), min(self.nx, ix + pol + 1)
        j0, j1 = max(0, iz - pol), min(self.nz, iz + pol + 1)
        S = self.suma
        n = S[j1][i1] - S[j0][i1] - S[j1][i0] + S[j0][i0]
        return n / float(max(1, (i1 - i0) * (j1 - j0)))

    def wolne(self, x, z, r):
        """Punkt wolny: w siatce, bez strefy zakazu i bez przeszkody bliżej niż r."""
        c = self.komorka(x, z)
        if not c:
            return False
        k = c[1] * self.nx + c[0]
        return not self.zak[k] and not self.zaj[k] and self.odl[k] >= r


# =========================================================================== geometria części
def _wierzcholki(c):
    """Punkty bryły w świecie: narożniki prostopadłościanu (blok, klin) albo obrys walca i kuli (okręgi co 22,5°)."""
    hx, hy, hz = c[8] / 2.0, c[9] / 2.0, c[10] / 2.0
    R = macierz_obrotu(math.degrees(c[5]), math.degrees(c[6]), math.degrees(c[7]))
    if c[0] == WALEC:                                             # oś walca = X części
        pts = [(sx * hx, hy * math.cos(a), hz * math.sin(a)) for sx in (-1, 1) for a in (k * math.pi / 8 for k in range(16))]
    elif c[0] == KULA:
        pts = [(hx * math.cos(b) * math.cos(a), hy * math.sin(b), hz * math.cos(b) * math.sin(a))
               for b in (-1.2, -0.6, 0.0, 0.6, 1.2) for a in (k * math.pi / 8 for k in range(16))]
    else:
        pts = [(sx * hx, sy * hy, sz * hz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    out = []
    for p in pts:
        v = razy_wektor(R, p)
        out.append((v[0] + c[2], v[1] + c[3], v[2] + c[4]))
    return out


def _otoczka(p):
    p = sorted(set((round(a, 4), round(b, 4)) for a, b in p))
    if len(p) <= 2:
        return p

    def krzyz(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    dol, gora = [], []
    for q in p:
        while len(dol) >= 2 and krzyz(dol[-2], dol[-1], q) <= 0:
            dol.pop()
        dol.append(q)
    for q in reversed(p):
        while len(gora) >= 2 and krzyz(gora[-2], gora[-1], q) <= 0:
            gora.pop()
        gora.append(q)
    return dol[:-1] + gora[:-1]


def _rodzaj(grupa, nazwa):
    if "StudniaPomnik" in grupa:
        return FONTANNA
    if nazwa.startswith("Ławka"):
        return LAWKA
    if nazwa.startswith(("Stopień", "Próg")) or "schodek" in nazwa or " próg" in nazwa:
        return SCHODEK
    if "Latarnie" in grupa:
        return LATARNIA
    if grupa.startswith("Mury"):
        return MUR
    if grupa.startswith("Stragany"):
        return STRAGAN
    if "Pień" in nazwa or "pień" in nazwa:
        return PIEN
    if grupa.startswith("Rekwizyty"):
        return REKWIZYT
    return BUDYNEK


PRZEZ_GRUPY = ("Tlo", "Kulisy", "Chmury", "Niewidzialne", "Uliczka", "Start", "Teren", "Rekwizyty/Zielsko")
PRZEZ_NAZWY = ("Punkt", "Zaczep", "Korzeń")


def _prostokat(obr, tol=0.0):
    """Wierzchołki obrysu (układ bazaru) — odwrotność Obrys.zawiera (obrót ry)."""
    out = []
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        lx, lz = sx * (obr.w + tol), sz * (obr.d + tol)
        out.append((obr.x + lx * obr.c + lz * obr.s, obr.z - lx * obr.s + lz * obr.c))
    return out


def zbuduj_siatke(s, U, obrysy, X0, Z0):
    """Siatka zajętości i stref zakazu z gotowej sceny `s` (części w układzie świata) i znaczników bazaru."""
    g = U["granice"]
    px0, px1 = g["pole_gry_x"]
    pz0, pz1 = g["pole_gry_z"]
    S = Siatka(px0 - 2.0, px1 + 2.0, pz0 - 2.0, pz1 + 2.0)
    P = U["poziomy"]
    y_bruk = P["bruk"]
    grupy = [gr.replace(s.korzen + "/", "", 1) for gr in s.grupy]
    # --- przeszkody (najpierw ogólne, potem szczegółowe — etykieta szczegółowa wygrywa)
    wiersze = []
    for c in s.czesci:
        gr, nm = grupy[c[1]], c[14]
        if gr.startswith(PRZEZ_GRUPY) or nm.startswith(PRZEZ_NAZWY) or c[13] >= 0.95:
            continue
        V = _wierzcholki(c)
        y0, y1 = min(v[1] for v in V), max(v[1] for v in V)
        rod = _rodzaj(gr, nm)
        if y0 >= 2.2 or (y1 < y_bruk + 0.3 and rod != FONTANNA):
            continue
        ot = _otoczka([(v[0] - X0, v[2] - Z0) for v in V])
        xs = [p[0] for p in ot]
        zs = [p[1] for p in ot]
        if max(xs) < S.x0 or min(xs) > S.x0 + S.nx * KROK or max(zs) < S.z0 or min(zs) > S.z0 + S.nz * KROK:
            continue
        wiersze.append((rod != BUDYNEK, ot, rod))
    wiersze.sort(key=lambda w: w[0])
    for _, ot, rod in wiersze:
        S.wielokat(ot, S.zaj, 1, tol=0.12, etyk=rod)
    # poza polem gry = brzeg (mur niewidzialnej ściany): komórki na zewnątrz prostokąta pola ± 0,6
    for j in range(S.nz):
        for i in range(S.nx):
            x, z = S.srodek(i, j)
            if x < px0 + 0.6 or x > px1 - 0.6 or z < pz0 + 0.6 or z > pz1 - 0.6:
                k = j * S.nx + i
                if not S.zaj[k]:
                    S.zaj[k] = 1
                    S.etyk[k] = BRZEG
    # --- strefy zakazu
    for o in obrysy:                                              # wnętrza i obrysy budynków, domów, dobudówek
        if o.nazwa != "StudniaPomnik":                            # fontanna: tuż przy kręgu zielsko ma rosnąć
            S.wielokat(_prostokat(o), S.zak, 1, tol=0.6)          # 29.11.2026: 0,1 → 0,6 (części kępy wychodzą poza jej komórkę)
    for c in s.czesci:                                            # ścieżki-kody i miejsce startu z marginesem
        gr = grupy[c[1]]
        if gr.startswith("Uliczka/Kody") or gr.startswith("Start"):
            ot = _otoczka([(v[0] - X0, v[2] - Z0) for v in _wierzcholki(c)])
            S.wielokat(ot, S.zak, 1, tol=1.3 if gr.startswith("Uliczka/Kody") else 3.0)
    from swiat.miasteczko_bazar import wspolne
    for z in wspolne.ZNACZNIKI:                                   # punkty E, wejścia, start, połączenie z Lasem
        if z["typ"] in ("portal_srodek", "tablica") and z["swiat"][1] > 1.5:
            continue
        if z["typ"] == "wejscie":                                 # otwór wejścia: cała szerokość + 0,5 st, 3 st w głąb i na zewnątrz
            cx, cz = z["swiat"][0] - X0, z["swiat"][2] - Z0
            kx, kz = z["kier"][0], z["kier"][2]
            tx, tz = -kz, kx
            hw = z.get("szer", 10.0) / 2.0 + 0.5
            S.wielokat([(cx + tx * w + kx * d, cz + tz * w + kz * d) for w, d in ((-hw, -3.0), (hw, -3.0), (hw, 3.0), (-hw, 3.0))], S.zak, 1)
            continue
        for k in ("swiat", "stoisko"):
            if k in z and z[k][1] <= 1.5:
                r = 5.0 if z["typ"] in ("las", "polaczenie_las") else 4.2
                S.kolo(z[k][0] - X0, z[k][2] - Z0, r, S.zak)
    # pas przed Training Center (test 6a trening_proba): 8 × 10 st przed frontem sali, z zapasem
    from swiat.miasteczko_bazar.budynki import training_center as TC
    b = [x for x in U["budynki"] if x["id"] == "training_center"][0]
    r = math.radians(b["ry"])

    def tc(xm, zm):
        return (b["x"] + xm * math.cos(r) + zm * math.sin(r), b["z"] - xm * math.sin(r) + zm * math.cos(r))
    f = tc((TC.WEJSCIE_SALI[0] + TC.WEJSCIE_SALI[1]) / 2.0, TC.SALA_Z[1])
    n, t = (math.sin(r), math.cos(r)), (math.cos(r), -math.sin(r))
    rog = [(f[0] + d * n[0] + w * t[0], f[1] + d * n[1] + w * t[1]) for d, w in ((-1.5, -6.5), (-1.5, 6.5), (12.5, 6.5), (12.5, -6.5))]
    S.wielokat(rog, S.zak, 1)
    # przejście do Bramy Leśnej i korytarz do Lasu
    bz = [float(x["z"]) for x in U["budynki"] if x.get("modul") == "brama_lesna"][0]
    S.wielokat([(48.0, bz - 9.0), (80.0, bz - 9.0), (80.0, bz + 9.0), (48.0, bz + 9.0)], S.zak, 1)
    for o in obrysy:                                              # wybieg zagrody: obrys z marginesem 2,5 st
        if o.nazwa.startswith("ZagrodaPetow"):
            S.wielokat(_prostokat(o), S.zak, 1, tol=2.5)
    S.odleglosci()
    return S


# =========================================================================== elementy
def kolec(s, x, z, h, kolor, rnd, y0, a=None, tilt=14.0):
    """Jedno źdźbło trawy: klin narożny (ćwiartka ostrosłupa — czubek leży nad rogiem podstawy, więc z każdej strony widać
    ostry trójkąt), lekko pochylony w losową stronę. Stoi na ziemi (podstawa w y0). Części: 1."""
    a = a or rnd.uniform(0.2, 0.27)
    with s.uklad(pos=(x, y0, z), obrot=(0, rnd.uniform(0, 360), 0)):
        with s.uklad(obrot=(rnd.uniform(-tilt, tilt), 0, rnd.uniform(-tilt, tilt))):
            s.naroznik("Kępka trawy", (0, h / 2.0, 0), (a, h, a * 0.85), kolor)


def kepa(s, x, z, rnd, y0, n=4, wys=0.7, szer=1.0, podkladka=True):
    """Kępka trawy: n źdźbeł o różnej wysokości zbitych w pęk (najwyższe pośrodku, w 2–3 odcieniach zieleni, czasem jedno
    suche), na ciemnej podkładce „kreski” 2E2022. Części: n (+1)."""
    pal = rnd.choice(TRAWY)
    if podkladka:
        s.walec("Kępka kreska", (x, y0 + 0.03, z), szer * 0.32, 0.06, TUSZ, os="y")
    kat0 = rnd.uniform(0, 360)
    for i in range(n):
        if i == 0:
            px, pz, h = x, z, wys * rnd.uniform(0.9, 1.0)
        else:
            a = math.radians(kat0 + 360.0 * (i - 1) / max(1, n - 1) + rnd.uniform(-30, 30))
            r = szer * rnd.uniform(0.1, 0.2)
            px, pz, h = x + r * math.cos(a), z + r * math.sin(a), wys * (0.78 - 0.1 * i + rnd.uniform(-0.06, 0.06))
        kolor = SUCHA if (i == n - 1 and n > 3 and rnd.random() < 0.2) else (pal[2] if i == 0 else pal[i % 2])
        kolec(s, px, pz, h, kolor, rnd, y0)


def pas(s, S, rnd, y0, x0, z0, nrm, tan, dl, zajete):
    """Pas trawy wzdłuż podstawy ściany, schodka albo krawędzi: kolce co ok. 0,45 st po stycznej, wyższe pośrodku, z lekkim
    odsunięciem od ściany; pod nimi 1–2 pasy ciemnej ziemi (kreska). Przerywa się tam, gdzie pole jest zajęte albo
    zakazane (kolce stawia tylko na wolnym). Zwraca liczbę dodanych części."""
    n_przed = len(s.czesci)
    pal = rnd.choice(TRAWY)
    n = max(4, int(round(dl / 0.45)))
    punkty = []
    for i in range(n):
        u = -dl / 2.0 + (i + rnd.uniform(0.2, 0.8)) * dl / n
        v = rnd.uniform(-0.05, 0.4)
        x, z = x0 + tan[0] * u + nrm[0] * v, z0 + tan[1] * u + nrm[1] * v
        if S.wolne(x, z, 0.3) and not any((x - ox) ** 2 + (z - oz) ** 2 < (0.3 + orr) ** 2 * 0.6 for ox, oz, orr in zajete):
            punkty.append((u, x, z))
    if len(punkty) < 3:
        return 0
    ry = math.degrees(math.atan2(tan[0], tan[1]))
    # ciemna ziemia: jeden pas na każde 2 st zwartego odcinka (pod środkiem kolców, tylko na wolnym polu)
    u0, u1 = punkty[0][0], punkty[-1][0]
    nz = max(1, int((u1 - u0) / 2.0 + 0.5))
    for j in range(nz):
        uc = u0 + (j + 0.5) * (u1 - u0) / nz
        dl_p = min(2.2, (u1 - u0) / nz + 0.4)
        x, z = x0 + tan[0] * uc + nrm[0] * 0.15, z0 + tan[1] * uc + nrm[1] * 0.15
        if S.wolne(x, z, 0.25):
            s.blok("Kępka kreska", (x, y0 + 0.03, z), (0.42, 0.06, dl_p), TUSZ, rot=(0, ry, 0))
    for u, x, z in punkty:
        obw = 1.0 - abs(u) / (dl / 2.0 + 0.01)
        h = rnd.uniform(0.42, 0.62) + 0.32 * obw * rnd.uniform(0.4, 1.0)
        kolor = SUCHA if rnd.random() < 0.08 else rnd.choice(pal)
        kolec(s, x, z, h, kolor, rnd, y0)
        zajete.append((x, z, 0.2))
    return len(s.czesci) - n_przed


def kwiatek(s, x, z, rnd, y0, wys=None):
    """Kwiatek: łodyżka i główka (żółta, biała albo fioletowa), czasem drobny środek. Części: 2 (+1)."""
    h = wys or rnd.uniform(0.6, 0.95)
    glowka, srodek = rnd.choice(KWIATY)
    with s.uklad(pos=(x, y0, z), obrot=(0, rnd.uniform(0, 360), 0)):
        with s.uklad(obrot=(rnd.uniform(-9, 9), 0, rnd.uniform(-9, 9))):
            s.blok("Łodyżka", (0, h / 2.0, 0), (0.12, h, 0.12), "3F8A3F")
            s.blok("Płatki", (0, h + 0.07, 0), (0.46, 0.24, 0.46), glowka, rot=(0, rnd.uniform(0, 90), 0))
            if srodek:
                s.blok("Płatki środek", (0, h + 0.24, 0), (0.22, 0.12, 0.22), srodek, rot=(0, rnd.uniform(0, 90), 0))


def chwast(s, x, z, rnd, y0, skala=1.0):
    """Chwast: płaska rozeta z czterech liści leżących na ziemi i rozchodzących się na boki (jak mlecz w szparze bruku),
    czasem żółty środek. Części: 4 (+1)."""
    kat0 = rnd.uniform(0, 90)
    for i in range(4):
        with s.uklad(pos=(x, y0, z), obrot=(0, kat0 + 90.0 * i + rnd.uniform(-14, 14), 0)):
            with s.uklad(pos=(0, 0.02, 0.03), obrot=(rnd.uniform(66, 78), 0, 0)):
                s.naroznik("Chwast liść", (0, 0.29 * skala, 0), (0.34 * skala, 0.58 * skala, 0.14), CHWAST[(i + rnd.randrange(2)) % 3])
    if rnd.random() < 0.4:
        s.blok("Płatki środek", (x, y0 + 0.18, z), (0.24, 0.16, 0.24), "F7C93B", rot=(0, rnd.uniform(0, 90), 0))


def kamyk(s, x, z, rnd, y0):
    """Kamyk: spłaszczona bryła obrócona na ziemi. Części: 1."""
    a, h, b = rnd.uniform(0.3, 0.55), rnd.uniform(0.16, 0.28), rnd.uniform(0.25, 0.42)
    s.blok("Kamyk", (x, y0 + h / 2.0 - 0.03, z), (a, h, b), rnd.choice(KAMYKI), rot=(rnd.uniform(-6, 6), rnd.uniform(0, 180), rnd.uniform(-6, 6)))


def lisc(s, x, z, rnd, y0):
    """Opadły liść: cienka płytka na ziemi. Części: 1."""
    s.blok("Opadły liść", (x, y0 + 0.035, z), (rnd.uniform(0.28, 0.4), 0.06, rnd.uniform(0.16, 0.24)), rnd.choice(LISCIE),
           rot=(0, rnd.uniform(0, 180), 0))


# =========================================================================== grupki
def _skladniki(rnd, rodzaj_miejsca):
    """Skład grupki: lista (rodzaj, promień albo długość pasa). U stóp latarni mała kępka z kamykiem; przy ścianach,
    schodkach i kręgu fontanny często pas trawy; przy ławkach, beczkach i pniach kępy i kwiatki (kamyki i liście są
    tanie: po 1 części)."""
    los = rnd.random()
    if rodzaj_miejsca == LATARNIA:
        return [("kepka", 0.45)] + ([("kamyk", 0.25)] if rnd.random() < 0.7 else []) + ([("lisc", 0.2)] if rnd.random() < 0.3 else [])
    if rodzaj_miejsca in (BUDYNEK, MUR, STRAGAN, SCHODEK, BRZEG, FONTANNA) and los < 0.5:
        return [("pas", rnd.uniform(2.4, 4.4))] + ([("kamyk", 0.25)] if rnd.random() < 0.45 else []) +                ([("kwiatek", 0.25)] if rnd.random() < 0.3 else [])
    los = rnd.random()
    if los < 0.34:
        return [("kepa_duza", 0.7)] + ([("kamyk", 0.25)] if rnd.random() < 0.7 else []) + ([("lisc", 0.2)] if rnd.random() < 0.4 else [])
    if los < 0.6:
        return [("kepa_mala", 0.5), ("kwiatek", 0.25), ("kwiatek", 0.25)] + ([("kwiatek", 0.25)] if rnd.random() < 0.3 else [])
    if los < 0.76:
        return [("chwast", 0.5), ("kepka", 0.45)] + ([("kamyk", 0.25)] if rnd.random() < 0.6 else [])
    if los < 0.88:
        return [("kwiatek", 0.25), ("kwiatek", 0.25), ("kwiatek", 0.25), ("kepka", 0.45)]
    return [("kamyk", 0.25), ("kamyk", 0.25), ("kamyk", 0.25), ("lisc", 0.2), ("lisc", 0.2)] + ([("chwast", 0.5)] if rnd.random() < 0.4 else [])


def koszt(rodzaj, par):
    """Szacunek liczby części składnika (do pilnowania budżetu)."""
    return {"pas": int(round(par / 0.45)) + max(1, int(par / 2.0)) - 1, "kepa_duza": 6.7, "kepa_mala": 4.4, "kepka": 3, "kwiatek": 2.5,
            "chwast": 4.4, "kamyk": 1, "lisc": 1}[rodzaj]


def _normalna(S, ix, iz):
    """Kierunek od najbliższej przeszkody ku miejscu (jednostkowy), z siatki; brak → None."""
    najb, nd = None, 1e9
    for dj in range(-5, 6):
        for di in range(-5, 6):
            i, j = ix + di, iz + dj
            if 0 <= i < S.nx and 0 <= j < S.nz and S.zaj[j * S.nx + i]:
                d = di * di + dj * dj
                if d < nd:
                    nd, najb = d, (di, dj)
    if not najb:
        return None
    L = math.hypot(*najb) or 1.0
    return (-najb[0] / L, -najb[1] / L)


def _postaw(s, S, rnd, y0, ix, iz, lista, zajete):
    """Stawia skład grupki przy miejscu (ix, iz); zwraca liczbę dodanych części. Każdy element musi stać na wolnym polu
    i nie nachodzić na inne elementy (`zajete` = lista (x, z, r))."""
    x0, z0 = S.srodek(ix, iz)
    nrm = _normalna(S, ix, iz)
    if nrm is None:
        ang = rnd.uniform(0, 2 * math.pi)
        nrm = (math.cos(ang), math.sin(ang))
    tan = (-nrm[1], nrm[0])
    n_przed = len(s.czesci)
    for k, (rodzaj, r) in enumerate(lista):
        if rodzaj == "pas":
            pas(s, S, rnd, y0, x0, z0, nrm, tan, r, zajete)
            continue
        for proba in range(14):
            if k == 0 and proba == 0:
                u, v = 0.0, 0.0
            else:
                u = rnd.uniform(-1.6, 1.6)
                v = rnd.uniform(-0.15, 0.9)
            x, z = x0 + tan[0] * u + nrm[0] * v, z0 + tan[1] * u + nrm[1] * v
            if not S.wolne(x, z, 0.62 if rodzaj == "chwast" else (0.45 if r >= 0.45 else 0.3)):
                continue
            if any((x - ox) ** 2 + (z - oz) ** 2 < (r + orr) ** 2 * 0.75 for ox, oz, orr in zajete):
                continue
            if rodzaj == "kepa_duza":
                kepa(s, x, z, rnd, y0, n=rnd.choice((5, 5, 6)), wys=rnd.uniform(0.75, 0.95), szer=rnd.uniform(1.1, 1.4))
            elif rodzaj == "kepka":
                kepa(s, x, z, rnd, y0, n=3, wys=rnd.uniform(0.45, 0.65), szer=rnd.uniform(0.8, 1.0), podkladka=False)
            elif rodzaj == "kepa_mala":
                kepa(s, x, z, rnd, y0, n=4, wys=rnd.uniform(0.5, 0.7), szer=rnd.uniform(0.85, 1.05), podkladka=rnd.random() < 0.4)
            elif rodzaj == "kwiatek":
                kwiatek(s, x, z, rnd, y0)
            elif rodzaj == "chwast":
                chwast(s, x, z, rnd, y0, skala=rnd.uniform(0.9, 1.2))
            elif rodzaj == "kamyk":
                kamyk(s, x, z, rnd, y0)
            else:
                lisc(s, x, z, rnd, y0)
            zajete.append((x, z, r))
            break
    return len(s.czesci) - n_przed


def buduj(s, U, obrysy, X0, Z0, ziarno, budzet=BUDZET):
    """Zielsko na placu. Wywołać po zbudowaniu całej sceny miasteczka (przed dalekim miastem), wewnątrz układu
    `s.uklad(pos=(X0, 0, Z0))` — współrzędne grupek są w układzie bazaru. Zwraca {"Zielsko (kępki, kwiatki)": liczba}."""
    rnd = random.Random(ziarno)
    S = zbuduj_siatke(s, U, obrysy, X0, Z0)
    y0 = U["poziomy"]["bruk"]
    g = U["granice"]
    px0, px1 = g["pole_gry_x"]
    pz0, pz1 = g["pole_gry_z"]
    # --- miejsca: wolne komórki 0,4–1,2 st od przeszkody; waga = zamknięcie² × waga rodzaju
    miejsca = []                                                  # (ix, iz, rodzaj, waga, x, z)
    for iz in range(S.nz):
        for ix in range(S.nx):
            k = iz * S.nx + ix
            if S.zaj[k] or S.zak[k] or not (0.4 <= S.odl[k] <= 1.2):
                continue
            x, z = S.srodek(ix, iz)
            if x < px0 + 0.5 or x > px1 - 0.5 or z < pz0 + 0.5 or z > pz1 - 0.5:
                continue
            rod = _rodzaj_sasiada(S, ix, iz)
            widok = 1.0 / (1.0 + (math.hypot(x - U["start"]["x"], z - U["start"]["z"]) / ZASIEG_WIDOKU) ** 2)
            w = (0.12 + S.zamkniecie(ix, iz)) ** 2 * WAGA.get(rod, 1.0) * widok
            miejsca.append((ix, iz, rod, w, x, z))
    wybrane = []                                                  # (x, z) środków wybranych miejsc
    zajete = []
    n_przed = len(s.czesci)

    def losuj(kandydaci, ile, odstep=ODSTEP):
        """Do `ile` miejsc z listy, ważone, z odstępem `odstep` od już wybranych (także z wcześniejszych wywołań)."""
        wyniki = []
        akt = [m for m in kandydaci if all((m[4] - a) ** 2 + (m[5] - b) ** 2 >= ODSTEP ** 2 for a, b in wybrane)]
        for _ in range(ile):
            if not akt:
                break
            suma, kum = 0.0, []
            for m in akt:
                suma += m[3]
                kum.append(suma)
            m = akt[min(bisect.bisect_left(kum, rnd.random() * suma), len(akt) - 1)]
            wyniki.append((m[0], m[1], m[2]))
            wybrane.append((m[4], m[5]))
            akt = [q for q in akt if (q[4] - m[4]) ** 2 + (q[5] - m[5]) ** 2 >= odstep ** 2]
        return wyniki

    kolejka = []
    for rodzaj, ile in GWARANCJA:
        kolejka += losuj([m for m in miejsca if m[2] == rodzaj], ile, ODSTEP_RODZAJU.get(rodzaj, ODSTEP))
    reszta = max(0, int(budzet / 6.2) - len(kolejka))
    kolejka += losuj(miejsca, reszta + 6)
    # pojedyncze elementy na otwartym placu (daleko od przeszkód, poza strefami) — prawie nic na środku
    otwarte = []
    for iz in range(0, S.nz, 4):
        for ix in range(0, S.nx, 4):
            k = iz * S.nx + ix
            x, z = S.srodek(ix, iz)
            if not S.zaj[k] and not S.zak[k] and S.odl[k] >= 4.0 and px0 + 4 < x < px1 - 4 and pz0 + 4 < z < pz1 - 4:
                otwarte.append((ix, iz, BRZEG, 1.0, x, z))
    with s.grupa(GRUPA), s.cechy(kolizja=False, cien=False):
        for ix, iz, rod in kolejka:
            skl = _skladniki(rnd, rod)
            if len(s.czesci) - n_przed + sum(koszt(r, q) for r, q in skl) > budzet:
                skl = [e for e in skl if e[0] in ("kamyk", "lisc")]
                if not skl or len(s.czesci) - n_przed + sum(koszt(r, q) for r, q in skl) > budzet:
                    continue
            _postaw(s, S, rnd, y0, ix, iz, skl, zajete)
        for ix, iz, _ in losuj(otwarte, 4) if len(s.czesci) - n_przed < TWARDY - 12 else []:
            x, z = S.srodek(ix, iz)
            if rnd.random() < 0.5:
                kamyk(s, x, z, rnd, y0)
            else:
                kepa(s, x, z, rnd, y0, n=3, wys=rnd.uniform(0.4, 0.55), szer=0.75, podkladka=False)
    dodane = len(s.czesci) - n_przed
    if dodane > TWARDY:
        raise ValueError("zielsko: %d części > %d" % (dodane, TWARDY))
    return {"Zielsko (kępki, kwiatki)": dodane}


def _rodzaj_sasiada(S, ix, iz):
    """Rodzaj najbliższej przeszkody (z etykiet siatki, okno ±5 komórek)."""
    najb, nd = BUDYNEK, 1e9
    for dj in range(-5, 6):
        for di in range(-5, 6):
            i, j = ix + di, iz + dj
            if 0 <= i < S.nx and 0 <= j < S.nz:
                k = j * S.nx + i
                if S.zaj[k]:
                    d = di * di + dj * dj
                    if d < nd:
                        nd, najb = d, S.etyk[k]
    return najb
