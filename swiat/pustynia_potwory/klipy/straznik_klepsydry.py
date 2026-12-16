# -*- coding: utf-8 -*-
"""Klipy Strażnika Klepsydry (boss Pustyni) i mały silnik ruchu `Ruch`, z którego korzysta też Sfinks.

Silnik: pozy kluczowe ciała (obroty i przesunięcia kości) + cele kończyn w świecie („@StopaL”, „@DlonP”), liczone co
klatkę. Stopy i pięści stoją dzięki temu dokładnie tam, gdzie trzeba: noga celuje w kostkę i wsuwa się w biodro
(przesunięcie kości, bez skali), ręka domyka łokieć. Znaki obrotów: opis w swiat/postacie/biblioteka/postac.py.
"""
import math

from swiat.postacie.biblioteka.postac import katy_z_macierzy, macierz_obrotu, mnoz, razy_wektor

I3, ZERO = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)), (0.0, 0.0, 0.0)

CHWILE = {"atak": 15, "umiejetnosc": 36, "miazdzacy_cios": 36, "kula_ognia": 31, "kamienna_skora": 16, "przekrecenie": 27,
          "trafienie": 4, "unik": 8, "ryk": 20, "wiwat": 14, "upadek": 66}
KROK_STUDY = 3.8                                                # studów na jeden cykl klipu `ruch` (1,4 s)


# ------------------------------------------------------------------------------------------------ matematyka
def T(R):
    return tuple(zip(*R))


def dod(a, b):
    return tuple(a[i] + b[i] for i in range(3))


def odj(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def dl(v):
    return math.sqrt(sum(x * x for x in v))


def krzyz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def wokol(os_, kat):
    """Obrót o `kat` radianów wokół osi."""
    n = dl(os_)
    if n < 1e-9:
        return I3
    x, y, z = (v / n for v in os_)
    c, s = math.cos(kat), math.sin(kat)
    t = 1 - c
    return ((t * x * x + c, t * x * y - s * z, t * x * z + s * y), (t * x * y + s * z, t * y * y + c, t * y * z - s * x),
            (t * x * z - s * y, t * y * z + s * x, t * z * z + c))


def miedzy(a, b):
    o = krzyz(a, b)
    return wokol(o, math.atan2(dl(o), sum(a[i] * b[i] for i in range(3))))


def mix_R(A, B, t):
    """Obrót pośredni między macierzami (najkrótszą drogą)."""
    if t <= 0 or t >= 1:
        return A if t <= 0 else B
    D = mnoz(T(A), B)
    c = max(-1.0, min(1.0, (D[0][0] + D[1][1] + D[2][2] - 1) / 2))
    os_ = (D[2][1] - D[1][2], D[0][2] - D[2][0], D[1][0] - D[0][1])
    return mnoz(A, wokol(os_, math.acos(c) * t))


def ciagle(ob, poprz):
    """Te same kąty zapisane najbliżej poprzedniego klucza (bez skoku o 360°)."""
    if poprz is None:
        return ob
    kand = [tuple(a + 360.0 * round((b - a) / 360.0) for a, b in zip(c, poprz))
            for c in (ob, (180.0 - ob[0], ob[1] + 180.0, ob[2] + 180.0))]
    return min(kand, key=lambda c: sum(abs(c[i] - poprz[i]) for i in range(3)))


WYG = {"s": lambda t: t * t * (3 - 2 * t), "we": lambda t: t ** 2.6, "wy": lambda t: 1 - (1 - t) ** 2.6, "l": lambda t: t, "u": lambda t: t ** 1.7,
       "ss": lambda t: t * t * t * (t * (6 * t - 15) + 10)}


def okno(f, a, b, c, d):
    """0 → 1 (a…b), trzyma, 1 → 0 (c…d)."""
    w = lambda x: WYG["s"](max(0.0, min(1.0, x)))  # noqa: E731
    return w((f - a) / float(b - a)) * (1 - w((f - c) / float(d - c)))


def para(**kosci):
    """Lewa strona podana, prawa = lustro. Wartość: (obrót) albo (obrót, przesunięcie); cele „S_…” → „@…”."""
    out = {}
    for n, v in kosci.items():
        if n.startswith("S_"):                                    # cel kończyny: (x, z, h, rx, ry, rz, waga)
            x, z, h, rx, ry, rz, w = v
            out["@" + n[2:] + "L"], out["@" + n[2:] + "P"] = v, (-x, z, h, rx, -ry, -rz, w)
            continue
        o, p = v if isinstance(v[0], tuple) else (v, ZERO)
        out[n + "L"], out[n + "P"] = (o, p), ((o[0], -o[1], -o[2]), (-p[0], p[1], p[2]))
    return out


class Ruch:
    """konczyny: [(górna, dolna albo None, końcówka)], baza: poza wyjściowa (klatka 0 klipu idle)."""

    def __init__(self, p, konczyny, baza, spoznienie=None, ogon=()):
        self.p, self.konczyny, self.spoz = p, konczyny, spoznienie or {}
        self.ogon = tuple(ogon)                                   # kości ogona od nasady: cały unosi się, gdy dotyka ziemi
        self.kosci = [n for n in p.kosci if p.kosci[n]["rodzic"]]
        self.u0 = {n: odj(p.kosci[n]["staw"], p.kosci[p.kosci[n]["rodzic"]]["staw"]) for n in self.kosci}
        self.rogi = {}
        for c in p.czesci:
            R, h = macierz_obrotu(*c["r"]), [v / 2.0 for v in c["s"]]
            g, pg = c.get("gora") or (c["s"][0], c["s"][2]), (c.get("pg") or (0, 0)) if c["k"] == "ostroslup" else (0, 0)
            for sy, sx, sz in ((a, b, d) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)):
                q = (sx * h[0], -h[1], sz * h[2]) if sy < 0 else (sx * g[0] / 2 + pg[0], h[1], sz * g[1] / 2 + pg[1])
                self.rogi.setdefault(c["kosc"], []).append(dod(c["p"], razy_wektor(R, q)))
        self.baza = {}
        for _, _, e in konczyny:
            s = p.staw(e)
            self.baza["@" + e] = (s[0], s[2], self.dno(e, I3, s), 0, 0, 0, 0)
        self.baza = self.pelna(baza)
        self.zsuw = {}                                            # kontrola: największe wsunięcie kończyny w ciało

    # ---- pozy
    def pelna(self, poza):
        out = dict(self.baza)
        for n, v in poza.items():
            if n[0] != "@":
                if n not in self.u0:
                    raise ValueError("Nieznana kość %s" % n)
                v = v if isinstance(v[0], tuple) else (tuple(v), ZERO)
            out[n] = v
        for n in self.kosci:
            out.setdefault(n, (ZERO, ZERO))
        return out

    def dno(self, kosc, R, t=ZERO):
        return min(sum(R[1][i] * q[i] for i in range(3)) for q in self.rogi.get(kosc, [ZERO])) + t[1]

    # ---- kinematyka
    def fk(self, lok):
        W = {"Root": (I3, ZERO)}
        for n in self.kosci:
            o, pr = lok[n]
            Rp, tp = W[self.p.kosci[n]["rodzic"]]
            W[n] = (mnoz(Rp, macierz_obrotu(*o)), dod(tp, razy_wektor(Rp, dod(self.u0[n], pr))))
        return W

    def wstaw(self, lok, W, n, R, t):
        """Kość n ma mieć w świecie obrót R i staw t."""
        Rp, tp = W[self.p.kosci[n]["rodzic"]]
        lok[n] = (katy_z_macierzy(mnoz(T(Rp), R)), odj(razy_wektor(T(Rp), odj(t, tp)), self.u0[n]))
        W[n] = (R, t)

    def rozwiaz(self, poza):
        lok = {n: v for n, v in poza.items() if n[0] != "@"}
        W = self.fk(lok)
        for gora, dol, kon in self.konczyny:
            x, z, h, rx, ry, rz, w = poza["@" + kon]
            if w <= 1e-4:
                continue
            Rk, tk = W[kon]
            Rc = mix_R(Rk, macierz_obrotu(rx, ry, rz), w)
            cel = mix(tk, (x, h - self.dno(kon, macierz_obrotu(rx, ry, rz)), z), w)
            if w < 1:                                             # w drodze do celu też nie pod ziemię
                cel = dod(cel, (0, max(0.0, -self.dno(kon, Rc, cel)), 0))
            Rg, S = W[gora]
            if dol:
                Rd, E = W[dol]
                a, b, d = dl(odj(E, S)), dl(odj(tk, E)), dl(odj(cel, S))
                d1 = max(abs(a - b) + 0.05, min(a + b - 0.02, d))
                os_ = krzyz(odj(E, S), odj(tk, E))
                ac = lambda v: math.acos(max(-1.0, min(1.0, v)))  # noqa: E731
                chce = math.pi - ac((a * a + b * b - d1 * d1) / (2 * a * b))
                jest = ac(sum(odj(E, S)[i] * odj(tk, E)[i] for i in range(3)) / (a * b))
                D = wokol(os_, chce - jest)
                Rd, K = mnoz(D, Rd), dod(E, razy_wektor(D, odj(tk, E)))
                C = miedzy(odj(K, S), odj(cel, S))
                v = odj(cel, S)
                S1 = dod(S, tuple(q * (1 - d1 / d) for q in v))         # gdy za daleko: bark dojeżdża resztę
                Rg, Rd = mnoz(C, Rg), mnoz(C, Rd)
                self.wstaw(lok, W, gora, Rg, S1)
                self.wstaw(lok, W, dol, Rd, dod(S1, razy_wektor(Rg, dod(self.u0[dol], lok[dol][1]))))
            else:
                C = miedzy(odj(tk, S), odj(cel, S))
                Rg = mnoz(C, Rg)
                S1 = odj(cel, razy_wektor(Rg, dod(self.u0[kon], lok[kon][1])))
                self.wstaw(lok, W, gora, Rg, S1)
            self.zsuw[gora] = max(self.zsuw.get(gora, 0.0), dl(odj(S1, S)))
            self.wstaw(lok, W, kon, Rc, cel)
        return lok, W

    # ---- zapis
    def zapisz(self, k, klatki, ziemia=False):
        """klatki: [poza pełna, …] po jednej na klatkę. ziemia=True — podnosi ciało, gdy coś schodzi pod ziemię."""
        pop, wyn = {}, []
        for f, poza in enumerate(klatki):
            lok, W = self.rozwiaz(poza)
            if ziemia:
                for _ in range(6):
                    d = min(self.dno(n, *W[n]) for n in self.kosci if n not in (poza.get("_wolne") or ()) + self.ogon and n in self.rogi)
                    if d >= -0.01:
                        break
                    o, pr = poza["Cialo"]
                    poza = dict(poza, Cialo=(o, (pr[0], pr[1] - d, pr[2])))
                    lok, W = self.rozwiaz({n: v for n, v in poza.items() if n != "_wolne"})
            d = min([0.0] + [self.dno(n, *W[n]) for n in self.ogon])
            if d < 0:
                stare = [W[n] for n in self.ogon]
                for n, (R, t) in zip(self.ogon, stare):
                    self.wstaw(lok, W, n, R, (t[0], t[1] - d, t[2]))
            if callable(poza.get("_po")):
                poza["_po"](lok, W)
            wyn.append(lok)
        rusza = {n for n in self.kosci if any(dl(l[n][1]) > 1e-4 for l in wyn)}
        for f, lok in enumerate(wyn):
            for n in self.kosci:
                o = pop[n] = ciagle(lok[n][0], pop.get(n))
                k.klucz(f, n, obrot=tuple(round(v, 3) for v in o), przes=tuple(round(v, 4) for v in lok[n][1]) if n in rusza else None, wyg="liniowo")
        return k

    def sekwencja(self, k, czasy, pozy, wyg=None, dodatek=None, ziemia=False, spoz=None):
        """Pozy kluczowe w klatkach `czasy`; wyg = {numer odcinka: nazwa z WYG}; spóźnienia kości (w klatkach) gasną
        pod koniec klipu; dodatek(f, poza) zmienia pozę klatki (drżenie, kroki)."""
        pelne, wyg, n = [self.pelna(x) for x in pozy], wyg or {}, czasy[-1]
        spoz = self.spoz if spoz is None else spoz
        for c in ["@" + e for _, _, e in self.konczyny]:          # cel bez wagi bierze miejsce od sąsiedniej pozy
            wazne = [i for i, pz in enumerate(pelne) if pz[c][6] > 0]
            for i, pz in enumerate(pelne):
                if pz[c][6] <= 0 and wazne:
                    pz[c] = tuple(pelne[min(wazne, key=lambda j: abs(j - i))][c][:6]) + (0,)

        def w_chwili(kosc, f):
            i = max(j for j in range(len(czasy) - 1) if czasy[j] <= f or j == 0)
            t = max(0.0, min(1.0, (f - czasy[i]) / float(czasy[i + 1] - czasy[i])))
            a, b, e = pelne[i][kosc], pelne[i + 1][kosc], WYG[wyg.get(i, "s")](t)
            return mix(a, b, e) if kosc[0] == "@" else (mix(a[0], b[0], e), mix(a[1], b[1], e))
        klatki = []
        for f in range(n + 1):
            poza = {}
            for kosc in pelne[0]:
                s = spoz.get(kosc, 0.0) * min(1.0, (n - f) / 8.0)
                poza[kosc] = w_chwili(kosc, max(0.0, f - s))
            if dodatek:
                dodatek(f, poza)
            klatki.append(poza)
        return self.zapisz(k, klatki, ziemia)


def dorzuc(poza, kosc, o=ZERO, p=ZERO):
    a, b = poza[kosc]
    poza[kosc] = (dod(a, o), dod(b, p))


def garb(t, g=1.0):
    """Łagodne wzniesienie 0 → 1 → 0 w t = 0…1; g > 1 = szczyt później."""
    return math.sin(math.pi * max(0.0, min(1.0, t)) ** g) ** 2


def faza_kroku(fi, dlugosc, podpor, wys, palce=14):
    """(z, h, pochylenie stopy) dla fazy 0…1: najpierw podpora (jedzie równo do tyłu), potem przeniesienie."""
    fi %= 1.0
    if fi < podpor:
        return dlugosc * (0.5 - fi / podpor), 0.0, 0.0
    u = (fi - podpor) / (1 - podpor)
    return dlugosc * (WYG["s"](u) - 0.5), wys * math.sin(math.pi * u ** 0.85), palce * math.sin(2 * math.pi * u) * (1 - 0.4 * u)


# =================================================================================================== Strażnik
STOPA = (1.85, 0.1, 0.0, 0, 5, 0, 1)
BAZA = {"Cialo": (ZERO, (0, -0.1, 0)), "Piers": (6, 0, 0), "Glowa": (-3, 0, 0),
        **para(Ramie=(-7, 0, 2), Przedramie=(-9, 0, -2), Dlon=(5, 0, 0), S_Stopa=STOPA)}
KONCZYNY = [("NogaL", None, "StopaL"), ("NogaP", None, "StopaP"), ("RamieL", "PrzedramieL", "DlonL"), ("RamieP", "PrzedramieP", "DlonP")]


def _z(*czesci, **kosci):
    out = {}
    for c in czesci:
        out.update(c)
    out.update(kosci)
    return out


def dodaj(p):
    r = Ruch(p, KONCZYNY, BAZA, {"Korona": 2.5, "Glowa": 1.0})
    p.zaczep_w("CiosAttachment", "DlonP", (-4.8, 2.6, 2.3))       # knykcie prawej pięści = punkt zwykłego ciosu
    p.zaczep_w("CiosLAttachment", "DlonL", (4.8, 2.6, 2.3))
    p.zaczep_w("KlepsydraAttachment", "Klepsydra", (0, 7.45, 1.15))
    for klip in (idle, ruch, atak, umiejetnosc, miazdzacy_cios, kula_ognia, kamienna_skora, przekrecenie, trafienie, unik, upadek, wiwat, ryk):
        klip(p, r)
    return r


def idle(p, r, n=90):
    """Ciężki oddech (3 s): barki idą w górę i opadają ciężarem pięści, głowa powoli omiata arenę, korona drży."""
    kl = []
    for f in range(n + 1):
        t = f / float(n)
        b, c, a = garb(t, 0.9), garb(t, 1.25), math.sin(2 * math.pi * t)
        pz = r.pelna({})
        dorzuc(pz, "Cialo", (0, 0, 0.6 * a), (0.06 * a, -0.07 * c, 0))
        dorzuc(pz, "Piers", (-3.5 * b, 1.5 * a, 0), (0, 0.08 * b, 0))
        dorzuc(pz, "Glowa", (2.5 * b, 9 * math.sin(2 * math.pi * t - 0.5 * garb(t)), 0))
        dorzuc(pz, "Korona", (0.5 * math.sin(2 * math.pi * 11 * t), 0, 1.1 * math.sin(2 * math.pi * 9 * t)))
        for s, zn in (("L", 1), ("P", -1)):
            dorzuc(pz, "Ramie" + s, (3 * c, 0, zn * 2.5 * b), (0, 0.14 * b - 0.05 * c, 0))
            dorzuc(pz, "Przedramie" + s, (-4 * c, 0, 0))
            dorzuc(pz, "Dlon" + s, (5 * c, 0, 0))
        kl.append(pz)
    return r.zapisz(p.klip("idle", n, petla=True), kl)


def ruch(p, r, n=42):
    """Ciężki krok (1,4 s na dwa kroki): ciężar przechodzi nad nogę podporową, przy każdym stąpnięciu całe ciało
    siada, pięści ciągną się spóźnione jak młoty. Stopa w podporze jedzie równo do tyłu (KROK_STUDY na cykl)."""
    podp, kl = 0.62, []
    for f in range(n + 1):
        t = f / float(n)
        a = 2 * math.pi * t
        wstrzas = sum(math.exp(-((t - q) % 1.0) * 9) * math.sin(((t - q) % 1.0) * 26) for q in (0.04, 0.54))
        pz = r.pelna({"Cialo": ((3, -7 * math.cos(a), -3.2 * math.sin(a - 0.3)), (0.5 * math.sin(a - 0.25), -0.3 - 0.16 * math.cos(2 * a - 0.5), 0.1)),
                      "Piers": (11 + 2.5 * wstrzas, 12 * math.cos(a - 0.25), 3.5 * math.sin(a - 0.5)),
                      "Glowa": (-9 - 1.5 * wstrzas, -5 * math.cos(a - 0.25), -1.5 * math.sin(a - 0.5)),
                      "Korona": (2.2 * wstrzas, 0, 1.6 * math.sin(a * 2 + 0.6))})
        for s, zn, q in (("L", 1, 0.0), ("P", -1, 0.5)):
            z, h, rx = faza_kroku(t + q, KROK_STUDY * podp, podp, 0.75)
            pz["@Stopa" + s] = (zn * 1.75, 0.2 + z, h, rx, zn * 5, 0, 1)
            m = math.cos(a + 2 * math.pi * q - 0.45)
            pz["Ramie" + s] = ((-4 + 21 * m, 0, zn * 5), (0, -0.07 * wstrzas, 0))
            pz["Przedramie" + s] = ((-16 + 9 * math.cos(a + 2 * math.pi * q - 0.95), 0, zn * -2), ZERO)
            pz["Dlon" + s] = ((8 + 7 * math.cos(a + 2 * math.pi * q - 1.3), 0, 0), ZERO)
        kl.append(pz)
    return r.zapisz(p.klip("ruch", n, petla=True), kl)


def atak(p, r, n=33):
    """Sierp prawą pięścią (1,1 s): skręt i długie wzięcie (kl. 9–12), pięść zatacza łuk z boku i trafia przed
    piersią w kl. 15, siła przeciąga ją dalej, potem ciężki powrót. Lewa noga robi krok w cios."""
    wz = _z(para(S_Stopa=STOPA), Cialo=((0, -12, 3), (-0.45, -0.35, -0.3)), Piers=(2, -34, 4), Glowa=(0, 34, 0),
            RamieP=(0, -22, -62), PrzedramieP=(-62, 0, 0), DlonP=(0, 0, 0), RamieL=(-34, 0, 10), PrzedramieL=(-46, 0, 0))
    wz2 = _z(wz, Piers=(0, -39, 5), RamieP=(0, -28, -68), PrzedramieP=(-68, 0, 0))
    wz2["@StopaL"] = (1.95, 0.8, 0.45, -8, 5, 0, 1)
    ud = _z(wz, Cialo=((4, 12, -3), (0.35, -0.65, 0.75)), Piers=(23, 24, -5), Glowa=(-17, -30, 0),
            RamieP=(4, 58, -66), PrzedramieP=(-26, 0, 0), RamieL=(16, 0, 22), PrzedramieL=(-30, 0, 0))
    ud["@StopaL"] = (2.0, 1.6, 0, 0, 5, 0, 1)
    ud["@DlonP"] = (-1.1, 5.7, 2.9, -66, 16, 0, 1)
    po = _z(ud, Cialo=((4, 16, -4), (0.45, -0.75, 0.8)), Piers=(25, 35, -6), Glowa=(-18, -38, 0), RamieP=(6, 80, -60), PrzedramieP=(-40, 0, 0))
    po["@DlonP"] = (1.3, 5.3, 2.7, -60, 48, 0, 1)
    wr = _z(ud, Cialo=((2, 5, 0), (0.1, -0.3, 0.3)), Piers=(13, 14, -2), Glowa=(-9, -13, 0), RamieP=(-30, 26, -26), PrzedramieP=(-44, 0, 0),
            RamieL=(-4, 0, 8), PrzedramieL=(-20, 0, 0))
    wr["@StopaL"], wr["@DlonP"] = (1.9, 0.8, 0.35, 8, 5, 0, 1), po["@DlonP"][:6] + (0,)
    return r.sekwencja(p.klip("atak", n, petla=False), (0, 9, 12, 15, 18, 25, n), ({}, wz, wz2, ud, po, wr, {}),
                       {0: "ss", 2: "u", 3: "wy"})


def _mlot(nazwa):
    def klip(p, r, n=57):
        """Obie pięści nad głowę (kl. 20–30, zawis) i z całym ciężarem w ziemię (kl. 36); pięści zostają wbite do kl. 45."""
        szer = para(S_Stopa=(2.15, 0.1, 0, 0, 8, 0, 1))
        przys = _z(Cialo=((4, 0, 0), (0, -0.55, -0.1)), Piers=(16, 0, 0), Glowa=(-8, 0, 0), **para(Ramie=(10, 0, 12), Przedramie=(-24, 0, 0)))
        gora = _z(szer, para(Ramie=(-102, 0, 14), Przedramie=(-66, 0, 0), Dlon=(0, 0, 0)), Cialo=((-4, 0, 0), (0, -0.05, -0.35)),
                  Piers=(-11, 0, 0), Glowa=(8, 0, 0))
        zaw = _z(gora, para(Ramie=(-108, 0, 11), Przedramie=(-80, 0, 0)), Cialo=((-6, 0, 0), (0, 0.02, -0.5)), Piers=(-15, 0, 0), Glowa=(12, 0, 0))
        ud = _z(szer, para(Ramie=(-62, 0, -4), Przedramie=(-22, 0, 0), S_Dlon=(1.75, 5.5, 0, 6, 0, 0, 1)), Cialo=((16, 0, 0), (0, -0.95, 0.35)),
                Piers=(42, 0, 0), Glowa=(-40, 0, 0))
        od = _z(ud, Cialo=((14, 0, 0), (0, -0.8, 0.3)), Piers=(37, 0, 0), Glowa=(-36, 0, 0), Korona=(-6, 0, 0))
        wst = _z(Cialo=((6, 0, 0), (0, -0.45, 0.1)), Piers=(20, 0, 0), Glowa=(-14, 0, 0), **para(Ramie=(-26, 0, 6), Przedramie=(-34, 0, 0)))

        def drzy(f, pz):
            w = okno(f, 18, 22, 29, 31)
            dorzuc(pz, "Piers", (0.7 * w * math.sin(f * 2.1), 0, 0.8 * w * math.sin(f * 2.6)))
            w = math.exp(-max(0, f - 36) / 3.5) if f >= 36 else 0.0
            dorzuc(pz, "Cialo", p=(0, 0.12 * w * math.sin((f - 36) * 2.2), 0))
            dorzuc(pz, "Korona", (7 * w * math.sin((f - 36) * 1.7), 0, 0))
        return r.sekwencja(p.klip(nazwa, n, petla=False), (0, 8, 20, 30, 36, 39, 45, 51, n), ({}, przys, gora, zaw, ud, od, od, wst, {}),
                           {1: "ss", 3: "we", 4: "wy"}, drzy)
    return klip


umiejetnosc, miazdzacy_cios = _mlot("umiejetnosc"), _mlot("miazdzacy_cios")


def kula_ognia(p, r, n=51):
    """Słoneczny promień (1,7 s): wbija pięści w ziemię jak podpory działa (kl. 11), odchyla głowę, korona wysuwa się
    i drży coraz mocniej (kl. 12–28), głowa rzuca koronę do przodu — wystrzał w kl. 31, odrzut, powrót."""
    szer = para(S_Stopa=(2.15, -0.2, 0, 0, 8, 0, 1))
    dlon = para(S_Dlon=(3.9, 3.5, 0, 0, 8, 0, 1), Ramie=(-50, 0, 12), Przedramie=(-20, 0, 0))
    wz = _z(szer, para(Ramie=(-52, 0, 22), Przedramie=(-48, 0, 0)), Cialo=((-2, 0, 0), (0, -0.15, -0.1)), Piers=(-4, 0, 0), Glowa=(4, 0, 0))
    pod = _z(szer, dlon, Cialo=((8, 0, 0), (0, -0.8, 0.2)), Piers=(36, 0, 0), Glowa=(-30, 0, 0))
    lad = _z(pod, Cialo=((5, 0, 0), (0, -0.9, -0.15)), Piers=(33, 0, 0), Glowa=((-56, 0, 0), (0, 0.1, -0.2)), Korona=((-8, 0, 0), (0, 0.5, 0)))
    lad2 = _z(lad, Piers=(31, 0, 0), Glowa=((-62, 0, 0), (0, 0.1, -0.25)), Korona=((-10, 0, 0), (0, 0.7, 0)))
    ogn = _z(pod, Cialo=((12, 0, 0), (0, -0.85, 0.5)), Piers=(42, 0, 0), Glowa=((32, 0, 0), (0, 0.1, 0.2)), Korona=((10, 0, 0), (0, 0.15, 0)))
    trz = _z(ogn, Cialo=((8, 0, 0), (0, -0.8, 0.05)), Piers=(37, 0, 0), Glowa=((16, 0, 0), (0, 0, 0)), Korona=((0, 0, 0), (0, 0.1, 0)))
    wst = _z(Cialo=((4, 0, 0), (0, -0.4, 0)), Piers=(18, 0, 0), Glowa=(-10, 0, 0), **para(Ramie=(-30, 0, 7), Przedramie=(-34, 0, 0)))

    def drzy(f, pz):
        w = okno(f, 11, 27, 28, 30)
        dorzuc(pz, "Korona", (0, 0, 4.5 * w * math.sin(f * 2.4)), (0, 0.05 * w * math.sin(f * 3.1), 0))
        dorzuc(pz, "Glowa", (0, 0, 1.4 * w * math.sin(f * 2.0)))
        w = okno(f, 30, 31, 33, 39)
        dorzuc(pz, "Glowa", (1.6 * w * math.sin(f * 2.7), 0, 0))
    return r.sekwencja(p.klip("kula_ognia", n, petla=False), (0, 6, 11, 18, 28, 31, 35, 40, 46, n), ({}, wz, pod, lad, lad2, ogn, trz, trz, wst, {}),
                       {1: "we", 4: "u", 5: "wy"}, drzy, spoz={"Korona": 0.4})


def kamienna_skora(p, r, n=42):
    """Zamyka się jak brama (1,4 s): rozkłada ręce (kl. 8), zatrzaskuje przedramiona przed klepsydrą i chowa głowę
    w barki (kl. 16), drży napięty do kl. 30, powoli się otwiera."""
    otw = _z(para(Ramie=(-12, 0, 44), Przedramie=(-34, 0, 0), S_Stopa=(2.1, 0.1, 0, 0, 8, 0, 1)), Cialo=((-2, 0, 0), (0, 0.05, -0.15)),
             Piers=(-6, 0, 0), Glowa=(-6, 0, 0))
    zam = _z(para(Ramie=(-34, 0, 6), Przedramie=(-104, 0, -10), S_Dlon=(1.42, 4.7, 3.6, -136, 0, 4, 1), S_Stopa=(2.1, 0.1, 0, 0, 8, 0, 1)),
             Cialo=((4, 0, 0), (0, -0.75, 0)), Piers=(17, 0, 0), Glowa=((6, 0, 0), (0, -0.55, -0.35)), Korona=((-6, 0, 0), (0, -0.25, 0)))
    trz = _z(zam, Cialo=((3, 0, 0), (0, -0.65, 0)), Piers=(15, 0, 0))

    def drzy(f, pz):
        w = okno(f, 16, 18, 27, 33)
        dorzuc(pz, "Piers", (0, 0, 0.8 * w * math.sin(f * 2.5)))
        dorzuc(pz, "Korona", (0, 0, 2.0 * w * math.sin(f * 2.1)))
    return r.sekwencja(p.klip("kamienna_skora", n, petla=False), (0, 8, 10, 16, 19, 30, n), ({}, otw, otw, zam, trz, trz, {}), {2: "we", 3: "wy"}, drzy)


def przekrecenie(p, r, n=48):
    """Przekręca klepsydrę (1,6 s): chwyta (kl. 10), wyrywa przed żebra (kl. 17), pięści idą po łuku i rozkręcają ją
    (kl. 19–30, pół obrotu w kl. 27), wbija z powrotem w pierś (kl. 38) — pierś odskakuje. W kl. 40–41, gdy klepsydra
    siedzi na miejscu za pięściami, obrót 180° wraca do 0° jednym kluczem „stale”, więc przejście do idle nie kręci."""
    def rece(xl, hl, xp, hp, z=2.7, rz=0):
        return {"@DlonL": (xl, z, hl, -92, 4, rz, 1), "@DlonP": (-xp, z, hp, -92, -4, rz, 1)}
    ram = para(Ramie=(-38, 0, 14), Przedramie=(-72, 0, -8))
    chw = _z(ram, rece(2.5, 6.4, 2.5, 6.4), Piers=(10, 0, 0), Glowa=(10, 0, 0), Cialo=(ZERO, (0, -0.25, 0)))
    wyr = _z(ram, rece(2.5, 6.0, 2.5, 6.0, 3.5), Piers=(2, 0, 0), Glowa=(16, 0, 0), Cialo=((-3, 0, 0), (0, -0.2, -0.3)), Klepsydra=(ZERO, (0, 0.0, 2.6)))
    k1 = _z(ram, rece(3.0, 4.4, 3.0, 7.6, 3.4, -14), Piers=(6, -8, 5), Glowa=(12, 6, -4), Cialo=((0, -4, 0), (0, -0.3, -0.2)),
            Klepsydra=((0, 0, -18), (0, 0, 2.6)))
    k2 = _z(ram, rece(2.9, 8.4, 2.9, 3.9, 3.4, 22), Piers=(4, 12, -6), Glowa=(12, -8, 5), Cialo=((0, 6, 0), (0, -0.3, -0.2)),
            Klepsydra=((0, 0, 118), (0, 0, 2.6)))
    k3 = _z(ram, rece(3.0, 6.6, 3.0, 5.8, 3.5, 6), Piers=(2, 3, -1), Glowa=(12, 0, 0), Cialo=((-2, 2, 0), (0, -0.25, -0.2)),
            Klepsydra=((0, 0, 186), (0, 0, 2.7)))
    wb0 = _z(ram, rece(2.5, 6.2, 2.5, 6.2, 3.7), Piers=(0, 0, 0), Glowa=(8, 0, 0), Cialo=((-2, 0, 0), (0, -0.2, -0.2)), Klepsydra=((0, 0, 180), (0, 0, 2.6)))
    wb = _z(ram, rece(2.7, 6.0, 2.7, 6.0, 3.3), Piers=(12, 0, 0), Glowa=(-6, 0, 0), Cialo=((3, 0, 0), (0, -0.5, 0.15)), Klepsydra=((0, 0, 180), ZERO))
    od = _z(wb, Piers=(0, 0, 0), Glowa=(-14, 0, 0), Cialo=((-2, 0, 0), (0, -0.2, -0.1)), **para(Ramie=(-30, 0, 24), Przedramie=(-50, 0, 0)))
    for s in "LP":
        od["@Dlon" + s] = wb["@Dlon" + s][:6] + (0,)
    k = r.sekwencja(p.klip("przekrecenie", n, petla=False), (0, 10, 17, 20, 25, 30, 34, 38, 42, n), ({}, chw, wyr, k1, k2, k3, wb0, wb, od, {}),
                    {0: "ss", 1: "we", 3: "we", 4: "wy", 6: "we", 7: "wy"}, lambda f, pz: pz.update(Klepsydra=(ZERO, ZERO)) if f >= 41 else None)
    kan = k.kanaly[("Klepsydra", "obrot")]
    for f in range(41, n + 1):
        kan[float(f)][:3] = [0.0, 0.0, 0.0]
    kan[40.0][3] = "stale"
    return k


def trafienie(p, r, n=21):
    """Cios odpycha barki (kl. 4), stopy stoją, ciężar od razu wraca."""
    sz = _z(Cialo=((-5, 4, 0), (0, -0.15, -0.4)), Piers=(-11, 10, 4), Glowa=(-13, -10, 6), Korona=(-10, 0, 7),
            RamieL=(-24, 0, 20), PrzedramieL=(-34, 0, 0), RamieP=(-14, 0, -24), PrzedramieP=(-30, 0, 0))
    wr = _z(Cialo=((2, 0, 0), (0, -0.35, 0.05)), Piers=(12, -2, -1), Glowa=(0, 2, -1), Korona=(5, 0, -3),
            **para(Ramie=(-2, 0, 5), Przedramie=(-20, 0, 0)))
    return r.sekwencja(p.klip("trafienie", n, petla=False), (0, 4, 11, n), ({}, sz, wr, {}), {0: "wy"})


def unik(p, r, n=24):
    """Nie unika: ciężki krok w tył prawą nogą i przedramiona przed klepsydrą (kl. 8), odepchnięcie, powrót."""
    blok = _z(RamieL=(-40, -20, 0), PrzedramieL=(-92, 0, -14), RamieP=(-48, 14, -2), PrzedramieP=(-84, 0, 10),
              Cialo=((2, -8, 0), (0, -0.5, -1.0)), Piers=(12, -10, 0), Glowa=(-2, 14, 0))
    blok["@StopaP"] = (-2.0, -1.5, 0, 0, -14, 0, 1)
    pol = _z(RamieL=(-26, -8, 2), PrzedramieL=(-56, 0, -6), RamieP=(-30, 6, -2), PrzedramieP=(-50, 0, 4), Cialo=((-1, -3, 0), (0, -0.25, -0.5)), Piers=(6, -4, 0))
    pol["@StopaP"] = (-1.9, -0.7, 0.45, 8, -8, 0, 1)
    pch = _z(blok, RamieL=(-50, -16, 4), RamieP=(-58, 10, -6), Cialo=((4, -6, 0), (0, -0.55, -0.85)), Piers=(16, -8, 0))
    wr = _z(pol)
    return r.sekwencja(p.klip("unik", n, petla=False), (0, 4, 8, 13, 19, n), ({}, pol, blok, pch, wr, {}), {1: "we"})


def upadek(p, r, n=90):
    """Pada jak wieża (3 s): cios odgina go w tył, zatacza się, łapie się pięściami ziemi (kl. 38), korona spada
    i kładzie się obok, ręce puszczają i pierś wali w ziemię (kl. 66). Ostatnia klatka = leży."""
    lek = _z(Cialo=((-7, 6, 0), (0, -0.1, -0.6)), Piers=(-14, 8, 5), Glowa=(-20, -8, 8), Korona=(-8, 0, 6),
             **para(Ramie=(-28, 0, 30), Przedramie=(-36, 0, 0)))
    chw = _z(Cialo=((3, -5, 5), (-0.5, -0.4, 0.2)), Piers=(16, -10, 7), Glowa=(2, -4, 8), Korona=(6, 0, 8),
             RamieL=(-30, 0, 16), PrzedramieL=(-30, 0, 0), RamieP=(8, 0, -10), PrzedramieP=(-16, 0, 0))
    lap = _z(para(Ramie=(-62, 0, 8), Przedramie=(-24, 0, 0), S_Dlon=(3.4, 5.2, 0, 4, 6, 0, 1)), Cialo=((18, 3, -2), (0, -1.0, 0.3)),
             Piers=(40, 4, 0), Glowa=(8, 6, 4), Klepsydra=(0, 0, 8))
    wis = _z(lap, Cialo=((20, 2, 2), (0, -1.15, 0.35)), Piers=(44, -3, 2), Glowa=(20, -6, -6), Klepsydra=(0, 0, 12))
    lezy = _z(Cialo=((84, 5, 0), (0, -1.75, 0.4)), Piers=(6, 0, 3), Glowa=(-14, 26, 8), Klepsydra=(0, 0, 14), NogaL=(4, 0, 6), NogaP=(2, 0, -9),
              StopaL=ZERO, StopaP=ZERO, RamieL=(-40, 0, 78), PrzedramieL=(-20, 0, 0), RamieP=(-60, 0, -96), PrzedramieP=(-30, 0, 0))
    lezy.update({"@StopaL": (2.0, -2.6, 0.0, 84, 5, 0, 0), "@StopaP": (-2.0, -2.6, 0.0, 84, 5, 0, 0),
                 "@DlonL": (7.2, 4.4, 0, 0, 40, 80, 1), "@DlonP": (-6.0, 7.2, 0, -84, -20, 0, 1)})
    odb = _z(lezy, Cialo=((82, 5, 0), (0, -1.45, 0.4)))
    tor = []

    def korona(f, pz):
        if f >= 44:
            pz["_po"] = lambda lok, W: _korona_spada(r, lok, W, f, tor)
        w = okno(f, 38, 40, 52, 57)
        dorzuc(pz, "Piers", (1.0 * w * math.sin(f * 1.9), 0, 0.8 * w * math.sin(f * 1.4)))
        pz["_wolne"] = ("Korona",)
    return r.sekwencja(p.klip("upadek", n, petla=False), (0, 6, 18, 30, 38, 54, 66, 70, 74, n), ({}, lek, chw, chw, lap, wis, lezy, odb, lezy, lezy),
                       {0: "wy", 3: "we", 5: "we", 6: "wy", 7: "we"}, korona, ziemia=True)


KORONA_TOR = ((44, None), (53, ((4.4, 0.35, 9.2), (34, 30, 12), 0.0)), (58, ((5.0, 0.35, 10.0), (50, 46, -8), 0.9)), (63, ((5.3, 0.0, 10.4), (74, 58, 10), 0.0)),
              (68, ((5.4, 0.0, 10.5), (84, 64, -3), 0.12)), (72, ((5.4, 0.0, 10.5), (90, 66, 0), 0.0)), (90, ((5.4, 0.0, 10.5), (90, 66, 0), 0.0)))


def _korona_spada(r, lok, W, f, tor):
    if not tor:
        tor.append(W["Korona"])
    i = max(j for j in range(len(KORONA_TOR) - 1) if KORONA_TOR[j][0] <= f)
    (f0, a), (f1, b) = KORONA_TOR[i], KORONA_TOR[i + 1]
    t = (f - f0) / float(f1 - f0)

    def cel(v):
        if v is None:
            return tor[0]
        R = macierz_obrotu(*v[1])
        return R, (v[0][0], v[2] - r.dno("Korona", R), v[0][2])
    (Ra, ta), (Rb, tb) = cel(a), cel(b)
    y = WYG["we"](t) if tb[1] < ta[1] else WYG["wy"](t)
    R = mix_R(Ra, Rb, t)
    poz = (ta[0] + (tb[0] - ta[0]) * t, ta[1] + (tb[1] - ta[1]) * y, ta[2] + (tb[2] - ta[2]) * t)
    poz = (poz[0], max(poz[1], -r.dno("Korona", R)), poz[2])
    r.wstaw(lok, W, "Korona", R, poz)


def wiwat(p, r, n=60):
    """Groźny triumf (pętla 2 s): dwa razy zderza pięści przed piersią (kl. 14 i 27), pochyla się nad pokonanym."""
    sz = _z(para(Ramie=(-52, 0, 50), Przedramie=(-58, 0, 0)), Piers=(-6, 0, 0), Glowa=(-6, 0, 0), Cialo=((-2, 0, 0), (0, 0, -0.2)))
    def zderz(rz):  # noqa: E306
        return _z(para(Ramie=(-52, 0, 6), Przedramie=(-58, 0, -10), S_Dlon=(2.45, 4.6, 5.4, -80, -62, 0, 1)), Piers=(12, 0, rz), Glowa=(-8, 0, -rz),
                  Cialo=((3, 0, 0), (0, -0.45, 0.1)))
    nad = _z(para(Ramie=(6, 0, 26), Przedramie=(-40, 0, 0)), Cialo=((8, 0, 0), (0, -0.55, 0.35)), Piers=(26, 0, 0), Glowa=((-18, 0, 0), (0, 0, 0.3)))

    def drzy(f, pz):
        for g in (14, 27):
            if f >= g:
                w = math.exp(-(f - g) / 3.0)
                dorzuc(pz, "Korona", (6 * w * math.sin((f - g) * 1.6), 0, 0))
                dorzuc(pz, "Piers", (-3 * w * math.sin((f - g) * 1.5), 0, 0))
        dorzuc(pz, "Glowa", (0, 0, 1.5 * okno(f, 38, 41, 46, 51) * math.sin(f * 2.2)))
    k = p.klip("wiwat", n, petla=True)
    return r.sekwencja(k, (0, 10, 14, 17, 23, 27, 30, 40, 47, n), ({}, sz, zderz(3), zderz(2), sz, zderz(-3), zderz(-2), nad, nad, {}),
                       {1: "we", 4: "we"}, drzy)


def ryk(p, r, n=60):
    """Ryk na wejście (dokładnie 60 klatek): zbiera się i garbi (kl. 13), rozrywa ręce na boki i wypina klepsydrę
    (kl. 20), drży do kl. 44, wraca do postawy."""
    zb = _z(para(Ramie=(-40, 0, 4), Przedramie=(-64, 0, -8)), Cialo=((6, 0, 0), (0, -0.8, 0)), Piers=(26, 0, 0), Glowa=(12, 0, 0))
    ry = _z(para(Ramie=(-10, 0, 58), Przedramie=(-50, 0, 12), S_Stopa=(2.2, 0.1, 0, 0, 8, 0, 1)), Cialo=((-5, 0, 0), (0, -0.25, 0.1)),
            Piers=(-11, 0, 0), Glowa=((2, 0, 0), (0, 0, 0.35)), Klepsydra=(ZERO, (0, 0, 0.35)))
    ry2 = _z(ry, para(Ramie=(-14, 0, 64), Przedramie=(-56, 0, 12)), Piers=(-13, 0, 0), Glowa=((-2, 0, 0), (0, 0, 0.45)))

    def drzy(f, pz):
        w = okno(f, 18, 22, 42, 49)
        dorzuc(pz, "Glowa", (1.8 * w * math.sin(f * 2.3), 3 * w * math.sin(f * 0.55), 0))
        dorzuc(pz, "Korona", (2.5 * w * math.sin(f * 2.0), 0, 3 * w * math.sin(f * 2.7)))
        for s, zn in (("L", 1), ("P", -1)):
            dorzuc(pz, "Ramie" + s, (0, 0, zn * 1.4 * w * math.sin(f * 2.1)))
    return r.sekwencja(p.klip("ryk", n, petla=True), (0, 13, 20, 32, 44, n), ({}, zb, ry, ry2, ry, {}), {0: "ss", 1: "we"}, drzy)
