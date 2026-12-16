# -*- coding: utf-8 -*-
"""Miękkie bryły potworów Pustyni: klasa `Stwor` = zwykła `Postac` typu „stwor” (te same kości, zaczepy, klipy i układy
co potwory Dżungli) z czterema dodatkowymi kształtami: `miekki` (poduszka), `toczony` (bryła obrotowa, z żebrami),
`rura` (gładka rura przez punkty) i `spirala` (rura zwinięta jak lody). Siatkę tych kształtów robi `blender_gladkie.py`.

Układ: 1 jednostka = 1 stud, Y w górę, przód +Z, lewa strona +X.
"""
import math

from swiat.postacie.biblioteka.postac import Postac, _zaokr, macierz_obrotu, razy_wektor

BIEL, TUSZ = "FFFFFF", "1B1426"
STRONY = (("L", 1.0), ("P", -1.0))


def lu(v, zn):
    """Punkt dla strony: zn = 1 lewa (+X), −1 prawa."""
    return (zn * v[0], v[1], v[2])


def roznica(a, b):
    return tuple(b[i] - a[i] for i in range(3))


def na_el(el, az, wzn, wysun=0.0):
    """Punkt na elipsoidzie ((środek), (średnice)) i obrót, w którym +Z = normalna (azymut 0 = przód, 90 = lewy bok)."""
    (cx, cy, cz), (sx, sy, sz) = el
    a, w = math.radians(az), math.radians(wzn)
    pt = (cx + sx / 2 * math.cos(w) * math.sin(a), cy + sy / 2 * math.sin(w), cz + sz / 2 * math.cos(w) * math.cos(a))
    n = ((pt[0] - cx) / (sx / 2) ** 2, (pt[1] - cy) / (sy / 2) ** 2, (pt[2] - cz) / (sz / 2) ** 2)
    d = math.sqrt(sum(v * v for v in n))
    n = tuple(v / d for v in n)
    return tuple(pt[i] + n[i] * wysun for i in range(3)), (-math.degrees(math.asin(max(-1, min(1, n[1])))),
                                                           math.degrees(math.atan2(n[0], n[2])), 0.0)


def luk_wzdluz(el, u, f0, f1, ile=9, wysun=0.0):
    """Łuk po elipsoidzie od przodu (0°) przez grzbiet (90°) do tyłu (180°) na stałej szerokości u (−1…1)."""
    (cx, cy, cz), (sx, sy, sz) = el
    s = math.sqrt(1 - u * u)
    out = []
    for i in range(ile):
        f = math.radians(f0 + (f1 - f0) * i / (ile - 1.0))
        out.append((cx + u * (sx / 2 + wysun), cy + s * math.sin(f) * (sy / 2 + wysun), cz + s * math.cos(f) * (sz / 2 + wysun)))
    return out


def luk_poprzek(el, u, f0, f1, ile=9, wysun=0.0):
    """Łuk po elipsoidzie od lewego boku (0°) przez grzbiet (90°) do prawego (180°) na stałej głębokości u (−1 tył, 1 przód)."""
    (cx, cy, cz), (sx, sy, sz) = el
    s = math.sqrt(max(0.0, 1 - u * u))
    out = []
    for i in range(ile):
        f = math.radians(f0 + (f1 - f0) * i / (ile - 1.0))
        out.append((cx + s * math.cos(f) * (sx / 2 + wysun), cy + s * math.sin(f) * (sy / 2 + wysun), cz + u * (sz / 2 + wysun)))
    return out


def petla_na(el, az0, wzn0, raz, rwz, ile=20, wysun=0.0):
    """Zamknięta pętla po elipsoidzie wokół punktu (az0, wzn0)."""
    return [na_el(el, az0 + raz * math.cos(2 * math.pi * i / ile), wzn0 + rwz * math.sin(2 * math.pi * i / ile), wysun)[0]
            for i in range(ile)]


def _seg(chce, d, progi=((0.35, 6), (0.85, 8), (1.5, 10), (2.4, 12), (3.4, 14))):
    """Oszczędność trójkątów: liczba ścian według średnicy bryły (w studach), najwyżej `chce`."""
    for p, s in progi:
        if d < p:
            return min(int(chce), s)
    return min(int(chce), 16)


class Stwor(Postac):
    """Potwór z miękkich brył (gładkie cieniowanie włącza pole `gladki` w zapisie)."""

    def __init__(self, id, nazwa, paleta, skala=1.0):
        super().__init__(id, nazwa, typ="stwor", skala=skala, faza=0.12, paleta=paleta)

    # ------------------------------------------------------------ zapis dodatkowych pól
    @staticmethod
    def _czesc_w(c, R0, t0, s0=1.0):
        d = Postac._czesc_w(c, R0, t0, s0)
        for k in ("pkt", "pr"):
            if k in c:
                d[k] = [[v * s0 for v in p] if isinstance(p, (list, tuple)) else p * s0 for p in c[k]]
        return d

    @staticmethod
    def _czesc_json(c):
        d = Postac._czesc_json(c)
        for k in ("kw", "zebra", "zamk", "gest"):
            if k in c:
                d[k] = c[k]
        for k in ("pkt", "pr"):
            if k in c:
                d[k] = [_zaokr(p) if isinstance(p, (list, tuple)) else round(p, 4) for p in c[k]]
        return d

    def json(self):
        d = super().json()
        d["gladki"] = True
        return d

    # ------------------------------------------------------------ kości i układ modelu
    def model(self, kosc, obrot=(0, 0, 0), pos=(0, 0, 0)):
        """Układ MODELU na kości (0, 0, 0 = ziemia pod środkiem) — jak `_model` w potworach Dżungli."""
        s = self.staw(kosc)
        return self.na(kosc, pos=tuple(pos[i] - s[i] for i in range(3)), obrot=obrot)

    def zaczep_w(self, nazwa, kosc, pkt):
        self.zaczep(nazwa, kosc, roznica(self.staw(kosc), pkt))

    # ------------------------------------------------------------ kształty
    def kula(self, nazwa, pos, size, kolor, mat="zwykly", rot=(0, 0, 0), segm=8, dokladnie=False):
        d = max(size) if isinstance(size, (list, tuple)) else size
        return super().kula(nazwa, pos, size, kolor, mat, rot=rot, segm=int(segm) if dokladnie else _seg(segm, d))

    def el(self, nazwa, el, kolor, mat="matowy", segm=16, rot=(0, 0, 0)):
        return self.kula(nazwa, el[0], el[1], kolor, mat, rot=rot, segm=segm)

    def miekki(self, nazwa, pos, size, kolor, mat="matowy", rot=(0, 0, 0), kw=0.55, segm=3):
        """Poduszka: sześcian z miękkimi rogami (kw 0 = elipsoida, 1 = klocek)."""
        return self._dodaj("miekki", nazwa, pos, size, kolor, mat, rot, 0.0, kw=float(kw), seg=int(segm))

    def toczony(self, nazwa, pos, profil, kolor, mat="matowy", rot=(0, 0, 0), segm=16, zebra=None, sz=1.0):
        """Bryła obrotowa wokół Y: profil [(promień, y), …] od dołu, (0, 0) profilu w `pos`; zebra = (ile, głębokość);
        sz = spłaszczenie w osi Z."""
        y0, y1 = min(p[1] for p in profil), max(p[1] for p in profil)
        rm, sr = max(p[0] for p in profil), (y0 + y1) / 2.0
        o = razy_wektor(macierz_obrotu(*rot), (0.0, sr, 0.0))
        s = self._stos[-1][2]
        dod = {"pkt": [[r * s, (y - sr) * s] for r, y in profil], "seg": int(segm) if zebra else _seg(segm, 2 * rm), "pg": lambda q: [1.0, float(sz)]}
        if zebra:
            dod["zebra"] = [int(zebra[0]), float(zebra[1])]
        return self._dodaj("toczony", nazwa, tuple(pos[i] + o[i] for i in range(3)), (2 * rm, y1 - y0, 2 * rm * sz), kolor, mat,
                           rot, 0.0, **dod)

    def rura(self, nazwa, punkty, promienie, kolor, mat="matowy", segm=8, gest=2, zamk=False):
        """Gładka rura przez punkty (układ bieżący); promienie = liczba albo lista na punkt; końce zaokrąglone."""
        if not isinstance(promienie, (list, tuple)):
            promienie = [promienie] * len(punkty)
        mn = [min(p[i] - r for p, r in zip(punkty, promienie)) for i in range(3)]
        mx = [max(p[i] + r for p, r in zip(punkty, promienie)) for i in range(3)]
        c = [(mn[i] + mx[i]) / 2.0 for i in range(3)]
        s = self._stos[-1][2]
        return self._dodaj("rura", nazwa, c, [mx[i] - mn[i] for i in range(3)], kolor, mat, (0, 0, 0), 0.0,
                           pkt=[[(p[i] - c[i]) * s for i in range(3)] for p in punkty], pr=[r * s for r in promienie],
                           seg=_seg(segm, 2 * max(promienie), ((0.3, 5), (0.75, 6), (1.1, 8))), gest=int(gest), zamk=bool(zamk))

    def spirala(self, nazwa, srodek, y0, y1, R0, R1, r0, r1, obroty, kolor, mat="matowy", faza=0.0, segm=8, na_obrot=10,
                zwez=(True, True)):
        """Zwój jak z maszyny do lodów: promień zwoju R0→R1, grubość r0→r1, końce zwężone."""
        n = max(6, int(obroty * na_obrot))
        pk, pr = [], []
        for i in range(n + 1):
            t = i / float(n)
            a = math.radians(faza) + 2 * math.pi * obroty * t
            R, r = R0 + (R1 - R0) * t, r0 + (r1 - r0) * t
            if zwez[0] and t < 0.16:
                r *= 0.35 + 0.65 * math.sin(math.pi / 2 * t / 0.16)
            if zwez[1] and t > 0.84:
                r *= 0.35 + 0.65 * math.sin(math.pi / 2 * (1 - t) / 0.16)
            pk.append((srodek[0] + R * math.sin(a), y0 + (y1 - y0) * t, srodek[2] + R * math.cos(a)))
            pr.append(r)
        return self.rura(nazwa, pk, pr, kolor, mat, segm=segm, gest=1)

    # ------------------------------------------------------------ ciosany kamień i wstęgi piasku (runda 3)
    def loft(self, nazwa, pierscienie, kolor, mat="matowy", pos=(0, 0, 0), rot=(0, 0, 0)):
        """Bryła z kolejnych przekrojów o tej samej liczbie punktów (x, y, z) względem `pos`, końce zamknięte."""
        n, pk = len(pierscienie[0]), [tuple(p) for r in pierscienie for p in r]
        mn, mx = [min(p[i] for p in pk) for i in range(3)], [max(p[i] for p in pk) for i in range(3)]
        c = tuple((mn[i] + mx[i]) / 2.0 for i in range(3))
        o, s = razy_wektor(macierz_obrotu(*rot), c), self._stos[-1][2]
        return self._dodaj("loft", nazwa, tuple(pos[i] + o[i] for i in range(3)), [max(1e-3, mx[i] - mn[i]) for i in range(3)], kolor, mat,
                           rot, 0.0, pkt=[[(p[i] - c[i]) * s for i in range(3)] for p in pk], seg=n)

    def warstwy(self, nazwa, pos, plan, warstwy, kolor, mat="matowy", rot=(0, 0, 0), os=None):
        """Ciosana płyta o dowolnym obrysie: plan = [(x, z), …], warstwy = [(y, skala), …] albo [(y, skala, dx, dz), …];
        skalowanie wokół `os` (domyślnie środek planu), więc np. krawędź w osi ciała może zostać pionowa."""
        ox, oz = os or (sum(q[0] for q in plan) / len(plan), sum(q[1] for q in plan) / len(plan))
        pier = []
        for w in warstwy:
            y, s, dx, dz = (tuple(w) + (0.0, 0.0))[:4]
            pier.append([(ox + (x - ox) * s + dx, y, oz + (z - oz) * s + dz) for x, z in plan])
        return self.loft(nazwa, pier, kolor, mat, pos, rot)

    def wstega(self, nazwa, srodek, y0, y1, R0, R1, obroty, wys, gr, kolor, mat="matowy", faza=0.0, na_obrot=14, wybrzusz=0.0, koniec=0.24):
        """Ostra, płaska wstęga piasku na leju (przekrój jak liść, nie rura): wys = szerokość pasma, gr = grubość."""
        n, pier = max(6, int(obroty * na_obrot)), []
        for i in range(n + 1):
            t = i / float(n)
            a, e = math.radians(faza) + 2 * math.pi * obroty * t, max(koniec, math.sin(math.pi * t) ** 0.6)
            R, y, h, g = R0 + (R1 - R0) * t + wybrzusz * math.sin(math.pi * t), y0 + (y1 - y0) * t, wys * e / 2, gr * (0.35 + 0.65 * e) / 2
            sk = (R1 - R0) / max(1e-3, abs(y1 - y0)) * h * 0.8
            pier.append([(srodek[0] + r * math.sin(a), yy, srodek[2] + r * math.cos(a))
                         for r, yy in ((R + sk, y + h), (R + g, y), (R - sk, y - h), (R - g, y))])
        return self.loft(nazwa, pier, kolor, mat)

    # ------------------------------------------------------------ twarz
    def oczy(self, el, az, wzn, r, teczowka, brew=None, brew_kat=16.0, brew_wys=1.05, powieka=None, spojrz=-0.12):
        """Duże oczy z białkiem (jak u Gębokwiatu i Muchomornika) na elipsoidzie głowy; brew_kat > 0 = groźnie."""
        for s, zn in STRONY:
            pt, rot = na_el(el, zn * az, wzn, -0.1 * r)
            with self.uklad(pos=pt, obrot=rot):
                self.kula("Oko obwodka " + s, (0, 0, -0.05 * r), (2.32 * r, 2.62 * r, 0.72 * r), TUSZ, "matowy", segm=14, dokladnie=True)
                self.kula("Oko bialko " + s, (0, 0, 0.06 * r), (2.0 * r, 2.3 * r, 0.8 * r), BIEL, "polysk", segm=14, dokladnie=True)
                x = zn * spojrz * r
                self.kula("Oko teczowka " + s, (x, -0.08 * r, 0.28 * r), (1.5 * r, 1.75 * r, 0.66 * r), teczowka, "polysk", segm=14, dokladnie=True)
                self.kula("Oko zrenica " + s, (x, -0.06 * r, 0.42 * r), (1.0 * r, 1.28 * r, 0.62 * r), TUSZ, "polysk", segm=14, dokladnie=True)
                self.kula("Oko blysk " + s, (x - 0.26 * r, 0.36 * r, 0.66 * r), (0.5 * r, 0.56 * r, 0.26 * r), BIEL, "swiecacy", segm=10, dokladnie=True)
                self.kula("Oko blysk maly " + s, (x + 0.26 * r, -0.36 * r, 0.64 * r), (0.24 * r, 0.26 * r, 0.2 * r), BIEL, "swiecacy", segm=6)
                if powieka:
                    self.miekki("Powieka " + s, (0, 0.86 * r, 0.12 * r), (2.45 * r, 0.95 * r, 1.1 * r), powieka, rot=(0, 0, zn * brew_kat * 0.6))
                if brew:
                    self.miekki("Brew " + s, (-zn * 0.06 * r, brew_wys * r + 0.35 * r, 0.3 * r), (2.3 * r, 0.62 * r, 0.8 * r), brew,
                                rot=(0, 0, zn * brew_kat), kw=0.5)
