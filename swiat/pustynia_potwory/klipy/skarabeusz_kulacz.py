# -*- coding: utf-8 -*-
"""SCARAB ROLLER — klipy ruchu i walki (30 kl./s) oraz wspólne narzędzia klipów (używają ich też piaskowir i skorpion).

Każdy klip to funkcja pozy w klatce; klucz stoi w KAŻDEJ klatce, bez kanału skali. Stopy są celowane w punkty na ziemi
(noga = sztywna belka z biodra, brakującą długość dopełnia małe przesunięcie w stawie), kula toczy się bez poślizgu.
Punkty w narzędziach podaje się we współrzędnych MODELU w pozie spoczynkowej (jak w plikach brył).
"""
import math

from swiat.postacie.biblioteka.postac import katy_z_macierzy, macierz_obrotu, mnoz, razy_wektor
from swiat.postacie.gebokwiat import _T, _ciaglosc, _obrot_miedzy

CHWILE = {"atak": 12, "umiejetnosc": 26, "kamienna_skora": 20, "trafienie": 4, "unik": 12}
ZERO = (0.0, 0.0, 0.0)
I3 = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


# ======================================================================================= narzędzia wspólne
def dod(*w):
    return tuple(sum(v[i] for v in w) for i in range(3))


def roz(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def lustro(v, zn):
    return (zn * v[0], v[1], v[2])


TRYBY = {"s": lambda t: t * t * (3 - 2 * t), "l": lambda t: t, "we": lambda t: t * t, "wy": lambda t: 1 - (1 - t) ** 2,
         "we3": lambda t: t ** 3, "wy3": lambda t: 1 - (1 - t) ** 3,
         "ow": lambda t: 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2}          # ow = z przestrzeleniem


def kr(f, *kl):
    """Krzywa przez klucze (klatka, wartość[, tryb dojścia do tego klucza]); wartość = liczba albo krotka."""
    if f <= kl[0][0]:
        return kl[0][1]
    for a, b in zip(kl, kl[1:]):
        if f <= b[0]:
            e = TRYBY[b[2] if len(b) > 2 else "s"]((f - a[0]) / float(b[0] - a[0]))
            if isinstance(a[1], tuple):
                return tuple(x + (y - x) * e for x, y in zip(a[1], b[1]))
            return a[1] + (b[1] - a[1]) * e
    return kl[-1][1]


def drg(f, f0, amp, okres=8.0, gas=6.0):
    """Wybrzmienie: gasnące drganie od klatki f0 (zaczyna i kończy się zerem)."""
    return 0.0 if f <= f0 else amp * math.exp(-(f - f0) / gas) * math.sin(2 * math.pi * (f - f0) / okres)


def fala(t, n=1, faza=0.0):
    return math.sin(2 * math.pi * (n * t + faza))


def os_kat(os, kat):
    """Macierz obrotu o `kat` stopni wokół osi (dowolnej długości)."""
    d = math.sqrt(sum(v * v for v in os))
    x, y, z = (v / d for v in os)
    c, s = math.cos(math.radians(kat)), math.sin(math.radians(kat))
    t = 1 - c
    return ((t * x * x + c, t * x * y - s * z, t * x * z + s * y), (t * x * y + s * z, t * y * y + c, t * y * z - s * x),
            (t * x * z - s * y, t * y * z + s * x, t * z * z + c))


def krok(faza, s, h):
    """Stopa w marszu: (dz, dy); faza 0–0,5 = podpora (z +s jedzie do −s), 0,5–1 = przeniesienie łukiem o wysokości h."""
    q = faza % 1.0
    if q < 0.5:
        return s * (1 - 4 * q), 0.0
    u = (q - 0.5) * 2
    return -s + 2 * s * TRYBY["s"](u), h * math.sin(math.pi * u)


def _wierzcholki(p):
    """Prawdziwe wierzchołki brył względem stawu kości (do sprawdzania ziemi), liczone raz."""
    if getattr(p, "_wierz", None) is None:
        out = {}
        for c in p.czesci:
            h, k = [v / 2.0 for v in c["s"]], c["k"]
            if k == "loft":
                pk = c["pkt"]
            elif k == "toczony":
                pk = [(r * math.cos(a), y, r * math.sin(a)) for r, y in c["pkt"] for a in (math.pi * i / 6 for i in range(12))]
            elif k in ("kula", "miekki"):
                pk = [(h[0] * math.cos(w) * math.cos(a), h[1] * math.sin(w), h[2] * math.cos(w) * math.sin(a))
                      for w in (math.pi * j / 10 for j in range(-5, 6)) for a in (math.pi * i / 8 for i in range(16))]
            else:
                g, pg = c.get("gora"), c.get("pg") or (0, 0)
                gx, gz = (g[0] / 2.0, g[1] / 2.0) if isinstance(g, list) else (h[0], h[2])
                pk = [(a * h[0], -h[1], b * h[2]) for a in (1, -1) for b in (1, -1)]
                pk += [(a * gx + pg[0], h[1], b * gz + pg[1]) for a in (1, -1) for b in (1, -1)]
            R = macierz_obrotu(*c["r"])
            out.setdefault(c["kosc"], []).extend(dod(c["p"], razy_wektor(R, q)) for q in pk)
        p._wierz = out
    return p._wierz


class Poza:
    """Poza jednej klatki: kości ustawiane od rodzica do dziecka, z położeniami w świecie."""

    def __init__(self, p):
        self.p, self.lok, self.W = p, {}, {}

    def sw(self, kosc):
        """(R, położenie stawu) kości w świecie; nieustawiona kość = spoczynek."""
        if kosc not in self.W:
            self.u(kosc)
        return self.W[kosc]

    def u(self, kosc, rot=ZERO, przes=ZERO):
        """Obrót (stopnie albo macierz) i przesunięcie lokalne."""
        k = self.p.kosci[kosc]
        R = rot if isinstance(rot[0], tuple) else macierz_obrotu(*rot)
        if k["rodzic"] is None:
            self.W[kosc] = (R, dod(k["staw"], przes))
        else:
            Rp, tp = self.sw(k["rodzic"])
            self.W[kosc] = (mnoz(Rp, R), dod(tp, razy_wektor(Rp, dod(roz(k["staw"], self.p.kosci[k["rodzic"]]["staw"]), przes))))
        self.lok[kosc] = (R, tuple(przes))
        return self

    def pkt(self, kosc, q):
        """Punkt modelu przypięty do kości -> świat."""
        R, t = self.sw(kosc)
        return dod(t, razy_wektor(R, roz(q, self.p.kosci[kosc]["staw"])))

    def w(self, kosc, R, q, cel):
        """Kość obrócona w świecie na R tak, żeby jej punkt q trafił w `cel`."""
        k = self.p.kosci[kosc]
        Rp, tp = self.sw(k["rodzic"])
        tj = roz(cel, razy_wektor(R, roz(q, k["staw"])))
        pr = roz(razy_wektor(_T(Rp), roz(tj, tp)), roz(k["staw"], self.p.kosci[k["rodzic"]]["staw"]))
        return self.u(kosc, mnoz(_T(Rp), R), pr)

    def celuj(self, kosc, q, cel):
        """Sztywna kończyna: obrót w stawie w stronę celu, różnicę długości dopełnia przesunięcie (stopa dokładnie w celu)."""
        k = self.p.kosci[kosc]
        Rp, tp = self.sw(k["rodzic"])
        d = roz(razy_wektor(_T(Rp), roz(cel, tp)), roz(k["staw"], self.p.kosci[k["rodzic"]]["staw"]))
        v = roz(q, k["staw"])
        R = _obrot_miedzy(v, d)
        return self.u(kosc, R, roz(d, razy_wektor(R, v)))

    def dol(self, kosci):
        """Najniższy punkt podanych kości."""
        mn = 1e9
        for n in kosci:
            R, t = self.sw(n)
            for q in _wierzcholki(self.p).get(n, ()):
                mn = min(mn, R[1][0] * q[0] + R[1][1] * q[1] + R[1][2] * q[2] + t[1])
        return mn


def klip(p, nazwa, dl, fn, petla=False):
    """Klip z funkcji fn(Poza, klatka); pętla kończy się dokładnie pierwszą klatką."""
    k, poprz, pierwsza = p.klip(nazwa, dl, petla=petla), {}, None
    for f in range(dl + 1):
        if petla and f == dl:
            zapis = pierwsza
        else:
            P, zapis = Poza(p), {}
            fn(P, f)
            for n in p.kosci:
                if n == "Root":
                    continue
                P.sw(n)
                R, pr = P.lok[n]
                poprz[n] = _ciaglosc(katy_z_macierzy(R), poprz.get(n))
                zapis[n] = (poprz[n], pr)
        pierwsza = pierwsza or zapis
        for n, (o, pr) in zapis.items():
            k.klucz(f, n, obrot=tuple(round(x, 3) for x in o), przes=tuple(round(x, 4) for x in pr), wyg="liniowo")
    return k


# ======================================================================================= Scarab Roller
PROMIEN = 1.55
KROK_STUDY = round(2 * math.pi * PROMIEN, 2)                      # 9,74 studa na cykl „ruch” = jeden pełny obrót kuli
SRODEK, KONTAKT = (-2.35, 1.55, 1.95), (-1.75, 3.0, 1.75)          # środek kuli i miejsce, gdzie leży na niej łapa
STOPY = {"NogaPL": (1.95, 0.0, 2.0), "NogaSL": (2.35, 0.0, 0.15), "NogaTL": (2.15, 0.0, -2.05),
         "NogaSP": (-2.35, 0.0, 0.15), "NogaTP": (-2.15, 0.0, -2.05)}
A, B = ("NogaPL", "NogaSP", "NogaTL"), ("NogaSL", "NogaTP")        # dwie trójki; trzecia w B to łapa na kuli
PODKUR = {"P": (-0.7, -0.5, -0.4), "S": (-0.85, -0.45, 0.0), "T": (-0.8, -0.55, 0.3)}
SKORUPA = ("Cialo", "PancerzL", "PancerzP", "Glowa")


def _kula(P, droga=0.0, kier=(0.0, 1.0), hop=0.0, kat=None):
    """Kula potoczona o `droga` studów w kierunku (x, z); wystające odłamki unoszą ją, żeby nie wchodziła w ziemię."""
    d = math.hypot(*kier)
    kx, kz = kier[0] / d, kier[1] / d
    R = os_kat((kz, 0.0, -kx), math.degrees(droga / PROMIEN) if kat is None else kat)
    cel = (SRODEK[0] + kx * droga, SRODEK[1] + hop, SRODEK[2] + kz * droga)
    P.w("Kula", R, SRODEK, cel)
    dol = P.dol(("Kula",)) + 0.05
    if dol < 0:
        P.w("Kula", R, SRODEK, (cel[0], cel[1] - dol, cel[2]))


def _lapa(P, kat=0.0, w=1.0, wolna=ZERO, nad=0.0):
    """Prawa przednia łapa: w = 1 na kuli (kat = przejazd po obwodzie), 0 = w powietrzu przy ciele (+ `wolna`)."""
    c = P.pkt("Kula", SRODEK)
    k = razy_wektor(macierz_obrotu(kat, 0, 0), roz(KONTAKT, SRODEK))
    na = dod(c, tuple(v * (1 + nad / 1.58) for v in k))
    P.celuj("NogaPP", KONTAKT, mix(P.pkt("Cialo", dod(KONTAKT, wolna)), na, w))


def _nogi(P, st=None, w=0.0, podkur=0.0, dryg=0.0):
    """Pięć nóg: st = przesunięcia stóp na ziemi, w = 1 nogi idą za ciałem (w powietrzu), podkur = 1 zwinięte."""
    for n, q in STOPY.items():
        d = (st or {}).get(n, ZERO)
        d, ww = (d[0], d[1]) if isinstance(d[0], tuple) else (d, w)
        zn, cz = (1 if n[-1] == "L" else -1), n[4]
        pk = lustro(PODKUR[cz], zn)
        wolna = dod(q, tuple(v * podkur for v in pk), (zn * dryg * (1 if cz == "S" else -0.8), 0, dryg * 0.5 * (zn if cz != "S" else -zn)))
        P.celuj(n, q, mix(dod(q, d), P.pkt("Cialo", wolna), ww))


def _plyty(P, otw=0.0, bok=0.55, opad=0.0):
    """Płyty pancerza: otw > 0 unosi tył i rozchyla je na boki (widać żar), opad = dociśnięcie w dół."""
    for s, zn in (("L", 1), ("P", -1)):
        P.u("Pancerz" + s, (otw, -zn * bok * otw, 0), (0, -opad, 0))


def _czulki(P, rx=0.0, rz=0.0):
    for s, zn in (("L", 1), ("P", -1)):
        P.u("Czulek" + s, (rx, 0, -zn * rz))


def dodaj(p):
    p.zaczep_w("RogAttachment", "Glowa", (0, 4.15, 2.82))          # czubek rogu = punkt ciosu

    def idle(P, f):
        """Ciężki oddech, łeb powoli szuka celu, łapa przetacza kulę w miejscu o parę stopni."""
        t = f / 72.0
        o = 0.5 - 0.5 * math.cos(2 * math.pi * t)
        P.u("Cialo", (1.2 * fala(t), 1.5 * fala(t), 1.0 * fala(t, 1)), (0, -0.09 * o, 0))
        szarp = kr(f, (44, 0.0), (47, 1.0, "we"), (54, 0.0))
        P.u("Glowa", (2.5 * o + 5 * szarp, 7 * fala(t), -2 * fala(t)))
        _czulki(P, -4 * fala(t, 2) - 14 * szarp, 4 * fala(t, 1))
        _plyty(P, 3.2 * o)
        kat = kr(f, (0, 0.0), (20, 7.0), (34, -5.0), (46, 5.0, "we"), (60, 0.0))
        _kula(P, kat=kat)
        _lapa(P, kat)
        _nogi(P)
    klip(p, "idle", 72, idle, True)

    def ruch(P, f):
        """Napiera i toczy kulę: cztery kroki na jeden obrót kuli, trójki nóg na przemian, stopy w podporze stoją."""
        c = f / 11.0
        s = KROK_STUDY / 16.0
        P.u("Cialo", (1.8 - 1.8 * math.cos(4 * math.pi * c), 2.2 * fala(c), 2.6 * fala(c, 1)), (0, 0.06 * abs(fala(c)), 0.05 * fala(c, 2)))
        P.u("Glowa", (3 * fala(c, 2, -0.08), -2.2 * fala(c, 1, -0.08), -1.5 * fala(c)))
        _czulki(P, -5 + 5 * math.cos(4 * math.pi * c - 0.9), 3 * fala(c, 1, -0.15))
        _plyty(P, 1.6 * (1 - math.cos(4 * math.pi * c - 0.6)) - 0.28)
        st = {}
        for grupa, fz in ((A, 0.25), (B, 0.75)):
            for n in grupa:
                dz, dy = krok(c + fz, s, 0.42)
                st[n] = (0, dy, dz)
        _nogi(P, st)
        _kula(P, kat=360.0 * f / 44)
        dz, dy = krok(c + 0.75, 22.5, 0.35)
        _lapa(P, -dz, nad=dy)
    klip(p, "ruch", 44, ruch, True)

    def atak(P, f):
        """Staje na tylnych nogach i wali rogiem oraz przednią łapą w dół przed siebie (kl. 12)."""
        rx = kr(f, (0, 0.0), (7, -25.0, "wy"), (9, -27.0), (12, 10.0, "we"), (16, 7.0), (27, 0.0)) + drg(f, 12, 3, 7, 4)
        P.u("Cialo", (rx, kr(f, (0, 0.0), (8, -7.0), (12, 4.0, "we"), (27, 0.0)), 0),
            (0, kr(f, (0, 0.0), (3, -0.15), (8, 0.5), (12, 0.3, "we"), (15, 0.18), (27, 0.0)), kr(f, (0, 0.0), (8, -0.45), (12, 0.75, "we"), (16, 0.75), (27, 0.0))))
        P.u("Glowa", (kr(f, (0, 0.0), (8, -16.0), (12, 10.0, "we"), (15, 7.0), (27, 0.0)), 0, 0), (0, 0, kr(f, (9, 0.0), (12, 0.18, "we"), (24, 0.0))))
        _czulki(P, kr(f, (0, 0.0), (8, 14.0), (12, -26.0, "we"), (20, 8.0), (27, 0.0)))
        _plyty(P, kr(f, (0, 0.0), (8, 12.0), (12, 2.0, "we"), (15, 11.0, "wy"), (27, 0.0)))
        w = kr(f, (1, 0.0), (6, 1.0), (9, 1.0), (12, 0.0, "we"))
        przod = kr(f, (8, 0.0), (12, 0.7, "we"), (18, 0.7), (25, 0.0))
        lu_ = 0.3 * math.sin(math.pi * kr(f, (18, 0.0), (25, 1.0, "l")))
        _nogi(P, {"NogaPL": ((0, lu_, przod), w), "NogaSL": (0, lu_, 0.5 * przod), "NogaSP": (0, 0.6 * lu_, 0.5 * przod)})
        _kula(P, kr(f, (2, 0.0), (9, -0.2), (14, 0.25), (27, 0.0)), hop=0.22 * math.sin(math.pi * kr(f, (12, 0.0), (18, 1.0, "l"))))
        _lapa(P, w=1 - kr(f, (1, 0.0), (5, 1.0), (18, 1.0), (24, 0.0)), wolna=kr(f, (0, ZERO), (8, (0.1, 0.2, 0.3)), (12, (0.2, -1.0, 1.2), "we"), (20, ZERO)))
    klip(p, "atak", 27, atak)

    def umiejetnosc(P, f):
        """Miażdżący cios: cofa kulę, dobija barkiem, kula leci 5,7 studa (kl. 26), żar ze szczelin ściąga ją z powrotem."""
        kier = (1.35, 5.55)
        s = kr(f, (0, 0.0), (11, -0.5), (16, -0.55), (19, 0.6, "we"), (26, 5.7, "l"), (31, 5.0, "wy"), (35, 5.0), (49, 0.0), (54, 0.0))
        cofa = drg(f, 16, 0, 1, 1)
        P.u("Cialo", (kr(f, (0, 0.0), (12, -9.0), (16, -11.0), (20, 9.0, "we"), (28, 6.0), (36, -9.0), (46, -5.0), (54, 0.0)) + cofa,
                      kr(f, (0, 0.0), (13, 9.0), (16, 11.0), (20, -13.0, "we"), (30, -8.0), (40, 4.0), (54, 0.0)), drg(f, 20, 3, 8, 6)),
            (kr(f, (14, 0.0), (20, -0.15, "we"), (34, 0.0)), kr(f, (0, 0.0), (13, -0.28), (16, -0.3), (19, 0.12, "we"), (24, -0.05), (36, 0.1), (54, 0.0)),
             kr(f, (0, 0.0), (13, -0.55), (16, -0.6), (20, 0.85, "we"), (28, 0.75), (38, -0.25), (48, -0.1), (54, 0.0))))
        drz = 1.4 * math.sin(f * 2.6) * kr(f, (33, 0.0), (37, 1.0), (45, 1.0), (49, 0.0))
        P.u("Glowa", (kr(f, (0, 0.0), (14, 14.0), (16, 16.0), (20, -6.0, "we"), (28, 4.0), (37, -17.0), (46, -12.0), (54, 0.0)) + drz, drz, 0))
        _czulki(P, kr(f, (0, 0.0), (15, -16.0), (20, 18.0, "we"), (30, -6.0), (38, 16.0), (54, 0.0)) + 2 * drz)
        _plyty(P, kr(f, (0, 0.0), (14, 5.0), (19, 0.0, "we"), (24, 7.0), (33, 4.0), (38, 24.0, "ow"), (46, 22.0), (50, 0.0, "we"), (54, 0.0)) + drz)
        przod = kr(f, (16, 0.0), (20, 0.65, "we"), (33, 0.65), (39, 0.0))
        lu_ = 0.3 * math.sin(math.pi * kr(f, (16, 0.0), (20, 1.0, "l"))) + 0.3 * math.sin(math.pi * kr(f, (33, 0.0), (39, 1.0, "l")))
        _nogi(P, {"NogaPL": (0, lu_, przod), "NogaSP": (0, lu_, 0.8 * przod), "NogaSL": (0, 0.5 * lu_, 0.5 * przod)})
        _kula(P, s, kier, 0.6 * math.sin(math.pi * kr(f, (26, 0.0), (32, 1.0, "l"))))
        w = kr(f, (17, 1.0), (21, 0.0), (45, 0.0), (51, 1.0))
        _lapa(P, kr(f, (0, 0.0), (12, -12.0), (16, -14.0), (19, 24.0, "we"), (26, 0.0)), w,
              kr(f, (17, ZERO), (21, (0.25, -0.7, 1.1)), (30, (0.2, -0.4, 0.8)), (38, (0.1, 0.35, 0.1)), (46, (0, 0.1, 0.3)), (51, ZERO)))
    klip(p, "umiejetnosc", 54, umiejetnosc)

    def kamienna_skora(P, f):
        """Płyty się unoszą, nogi i łeb wjeżdżają pod spód, pancerz zatrzaskuje się z hukiem (kl. 20) i trwa."""
        ch = kr(f, (5, 0.0), (18, 1.0), (31, 1.0), (40, 0.0))
        z = kr(f, (14, 0.0), (20, 1.0, "we"), (30, 1.0), (35, 0.0))
        drz = 0.7 * math.sin(f * 2.4) * kr(f, (20, 1.0), (28, 0.0)) if f > 20 else 0.0
        P.u("Cialo", (2 * math.sin(math.pi * ch) + drz, 0, drz), (0, kr(f, (0, 0.0), (6, 0.14), (17, -0.42), (20, -0.56, "we"), (31, -0.55), (40, 0.05), (42, 0.0)), 0))
        P.u("Glowa", (9 * ch, 0, 0), (0, 0.2 * ch, -1.3 * ch))
        _czulki(P, -50 * ch)
        _plyty(P, kr(f, (0, 0.0), (9, 21.0, "wy"), (15, 24.0), (20, -0.6, "we"), (31, -0.5), (36, 8.0), (42, 0.0)) + drz, opad=0.05 * z)
        for n, q in STOPY.items():                                 # nogi wsuwają się pod płyty
            zn = 1 if n[-1] == "L" else -1
            wsun = dod(P.pkt("Cialo", q), (-zn * 1.02, 0.64, {"P": -0.75, "S": 0.0, "T": 0.6}[n[4]]))
            P.celuj(n, q, mix(dod(q, (0, 0.25 * math.sin(math.pi * ch), 0)), wsun, ch))
        _kula(P, kr(f, (4, 0.0), (18, -0.3), (31, -0.3), (41, 0.0)), hop=0.14 * math.sin(math.pi * kr(f, (20, 0.0), (24, 1.0, "l"))))
        _lapa(P, w=1 - kr(f, (3, 0.0), (9, 1.0), (33, 1.0), (41, 0.0)), wolna=mix(ZERO, (0.95, -0.35, -0.9), ch))
    klip(p, "kamienna_skora", 42, kamienna_skora)

    def trafienie(P, f):
        """Pancerz przyjmuje cios: krótkie wgniecenie w tył, płyty klaszczą, zaraz wraca do gardy."""
        u = kr(f, (0, 0.0), (4, 1.0, "wy3"), (18, 0.0))
        P.u("Cialo", (-17 * u + drg(f, 5, 7, 8, 4), 9 * u, 9 * u + drg(f, 5, -5, 7, 4)), (0.1 * u, 0.1 * u, -0.8 * u))
        P.u("Glowa", (20 * u + drg(f, 5, -6, 7, 4), -8 * u, 0), (0, 0, -0.22 * u))
        _czulki(P, 30 * u + drg(f, 5, -14, 6, 4), 12 * u)
        _plyty(P, 19 * u + drg(f, 5, 5, 5, 4))
        _nogi(P, {"NogaPL": (0, 0.3 * u, -0.4 * u)})
        _kula(P, -0.25 * u)
        _lapa(P, -6 * u)
    klip(p, "trafienie", 18, trafienie)

    def unik(P, f):
        """Ciężki doskok w bok nisko przy ziemi (1,5 studa w lewo, kl. 12) i powrót na trzy kroki."""
        x = kr(f, (0, 0.0), (3, -0.12), (11, 1.5, "wy"), (14, 1.5), (27, 0.0))
        skok = math.sin(math.pi * kr(f, (3, 0.0), (11, 1.0, "l")))
        P.u("Cialo", (0, 5 * math.sin(math.pi * kr(f, (3, 0.0), (14, 1.0, "l"))), kr(f, (0, 0.0), (3, -5.0), (7, 15.0), (12, -7.0), (18, -4.0), (27, 0.0))),
            (x, kr(f, (0, 0.0), (3, -0.28), (7, 0.4, "wy"), (11, -0.25, "we"), (15, 0.05), (20, 0.0), (27, 0.0)), 0))
        P.u("Glowa", (6 * skok, kr(f, (0, 0.0), (10, -16.0), (20, -8.0), (27, 0.0)), 0))
        _czulki(P, 0, drg(f, 3, 16, 12, 10))
        _plyty(P, 5 * skok + drg(f, 11, 7, 6, 4))
        st = {}
        for i, n in enumerate(STOPY):
            d = 1.0 if n[-1] == "L" else 2.0                         # lewe nogi prowadzą, prawe dociągają
            tam, pow_ = kr(f, (2 + d, 0.0), (9 + d, 1.0, "s")), kr(f, (13 + i % 3 * 3, 0.0), (19 + i % 3 * 3, 1.0))
            st[n] = (1.5 * (tam - pow_), 0.45 * math.sin(math.pi * tam) + 0.3 * math.sin(math.pi * pow_), 0)
        _nogi(P, st)
        _kula(P, kr(f, (2, 0.0), (9, 0.18), (20, 0.0)))
        _lapa(P, w=1 - kr(f, (1, 0.0), (4, 1.0), (20, 1.0), (26, 0.0)), wolna=kr(f, (0, ZERO), (6, (0.3, -0.3, 0.2)), (24, ZERO)))
    klip(p, "unik", 27, unik)

    def upadek(P, f):
        """Przednie nogi puszczają, ostatni zryw, przewrót na grzbiet; nogi zwijają się i nieruchomieją, kula toczy się dalej."""
        x = kr(f, (18, 0.0), (36, 1.7), (60, 1.7))
        rz = kr(f, (0, 0.0), (8, 4.0), (16, -5.0), (21, 9.0), (36, -172.0, "we"), (41, -158.0, "wy"), (46, -171.0), (51, -166.0), (56, -168.0))
        rot = (kr(f, (0, 0.0), (4, -9.0, "wy"), (13, 6.0, "we"), (21, -6.0), (32, 0.0)), kr(f, (20, 0.0), (36, 14.0)), rz)
        w = kr(f, (19, 0.0), (26, 1.0))
        y = kr(f, (0, 0.0), (4, 0.05), (13, -0.3, "we"), (21, 0.15), (27, 0.9, "wy"), (35, -0.5, "we"))
        gl = (kr(f, (0, 0.0), (4, -12.0), (13, 3.0, "we"), (22, -8.0), (34, 25.0)), drg(f, 36, 5, 9, 6), 0)

        def ustaw(yy):
            P.W.clear()
            P.u("Cialo", rot, (x, yy, kr(f, (0, 0.0), (4, -0.3), (13, 0.2), (36, 0.0))))
            P.u("Glowa", gl)
            _czulki(P, kr(f, (0, 0.0), (4, 24.0), (14, -14.0), (34, 12.0)) + drg(f, 36, 12, 8, 6))
            _plyty(P, kr(f, (0, 0.0), (4, 13.0), (14, 3.0), (24, 11.0), (36, 0.0, "we")))
        dryg = 0.28 * math.sin(f * 1.5) * kr(f, (30, 0.0), (36, 1.0), (54, 0.0))
        rozj = kr(f, (4, 0.0), (13, 0.45, "we"), (21, 0.2))
        nogi = ({"NogaPL": ((rozj, 0, 0.4 * rozj), w)}, w, kr(f, (24, 0.0), (36, 0.75), (55, 1.0)), dryg)
        ustaw(y)
        _nogi(P, *nogi)
        if f > 20:                                                  # bok i skorupa opierają się o ziemię, nic nie wchodzi pod nią
            dno = P.dol(SKORUPA + (tuple(STOPY) if f > 25 else ())) + 0.04
            if dno < 0:
                ustaw(y - dno)
                _nogi(P, *nogi)
        _kula(P, kr(f, (8, 0.0), (44, 2.9, "wy"), (50, 2.8)))
        _lapa(P, w=kr(f, (6, 1.0), (14, 0.0)), wolna=kr(f, (6, ZERO), (16, (0.1, -1.0, 0.8)), (30, (0.3, -1.55, 1.15))))
    klip(p, "upadek", 60, upadek)

    def wiwat(P, f):
        """Triumf: staje dęba z rogiem w niebo i otwiera płyty, aż żar bije ze środka, potem trzask w ziemię; drugi raz krócej."""
        rx = kr(f, (0, 0.0), (5, 5.0), (13, -26.0, "wy"), (26, -28.0), (31, 8.0, "we"), (38, 5.0), (45, -11.0), (49, 8.0, "we"), (60, 0.0))
        ryk = kr(f, (11, 0.0), (15, 1.0), (25, 1.0), (28, 0.0))
        drz = 1.6 * math.sin(f * 2.5) * ryk
        P.u("Cialo", (rx + 0.4 * drz, 0, drg(f, 31, 2.5, 8, 5)),
            (0, kr(f, (0, 0.0), (5, -0.25), (13, 0.55, "wy"), (26, 0.55), (31, 0.12, "we"), (38, 0.0), (45, 0.2), (49, -0.1, "we"), (60, 0.0)),
             kr(f, (0, 0.0), (13, -0.35), (26, -0.35), (31, 0.4, "we"), (40, 0.3), (60, 0.0))))
        P.u("Glowa", (kr(f, (0, 0.0), (5, 10.0), (14, -14.0), (26, -16.0), (31, 7.0, "we"), (40, 4.0), (45, -6.0), (49, 6.0, "we"), (60, 0.0)) + drz,
                      4 * fala((f - 13) / 13.0) * ryk, drz))
        _czulki(P, kr(f, (0, 0.0), (14, 16.0), (26, 16.0), (31, -20.0, "we"), (42, 5.0), (60, 0.0)) + 2 * drz)
        _plyty(P, kr(f, (0, 0.0), (5, -2.0), (14, 27.0, "ow"), (26, 25.0), (31, 0.0, "we"), (35, 8.0, "wy"), (45, 14.0), (49, 0.0, "we"), (60, 0.0)) + drz)
        w = kr(f, (5, 0.0), (12, 1.0), (26, 1.0), (31, 0.0, "we"), (40, 0.0), (45, 0.7), (49, 0.0, "we"))
        _nogi(P, {"NogaPL": ((0, 0, 0), w)})
        _kula(P, kr(f, (0, 0.0), (6, 0.15), (14, -0.15), (31, 0.2), (44, 0.0)), hop=0.25 * math.sin(math.pi * kr(f, (31, 0.0), (36, 1.0, "l"))))
        _lapa(P, w=1 - kr(f, (6, 0.0), (12, 1.0), (27, 1.0), (31, 0.0, "we")), wolna=kr(f, (6, ZERO), (14, (-0.3, 0.2, 0.1)), (26, (-0.3, 0.3, 0.1)), (31, ZERO)))
    klip(p, "wiwat", 60, wiwat, True)
