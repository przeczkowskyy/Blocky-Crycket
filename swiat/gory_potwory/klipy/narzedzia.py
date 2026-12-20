# -*- coding: utf-8 -*-
"""Narzędzia klipów potworów Gór (30 kl./s). Napisane dla Gór, bez pliku klipów Pustyni.

Klip to funkcja `fn(q, f)`: dla klatki f dopisuje do pozy q obroty (`q.obr`) i przesunięcia (`q.prz`) kości.
`nagraj` stawia klucz w każdej klatce (liniowo), bez kanału skali. Obroty i przesunięcia tej samej kości SUMUJĄ się,
więc ruch można składać z warstw (oddech + gest + wybrzmienie).

Osie: X = lewo, Y = góra, Z = przód. Obrót rx > 0 pochyla przód w dół, ry > 0 skręca w lewo, rz > 0 unosi lewy bok.
"""
import math
import os

RUCHY = {"s": lambda t: t * t * (3 - 2 * t), "l": lambda t: t, "we": lambda t: t * t, "wy": lambda t: 1 - (1 - t) ** 2,
         "we3": lambda t: t ** 3, "wy3": lambda t: 1 - (1 - t) ** 3,
         "ow": lambda t: 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2}          # ow = z przestrzeleniem


def kr(f, *kl):
    """Krzywa przez klucze (klatka, wartość[, sposób dojścia]): s = miękko, we / we3 = rozpęd, wy / wy3 = hamowanie."""
    if f <= kl[0][0]:
        return kl[0][1]
    for a, b in zip(kl, kl[1:]):
        if f <= b[0]:
            return a[1] + (b[1] - a[1]) * RUCHY[b[2] if len(b) > 2 else "s"]((f - a[0]) / float(b[0] - a[0]))
    return kl[-1][1]


def drg(f, f0, amp, okres=8.0, gas=6.0):
    """Wybrzmienie: gasnące drganie od klatki f0."""
    return 0.0 if f <= f0 else amp * math.exp(-(f - f0) / gas) * math.sin(2 * math.pi * (f - f0) / okres)


def fala(t, n=1, faza=0.0):
    return math.sin(2 * math.pi * (n * t + faza))


def luk(f, f0, f1, wys):
    """Skok: łuk od klatki f0 do f1 o wysokości wys (poza nim 0)."""
    return wys * math.sin(math.pi * (f - f0) / float(f1 - f0)) if f0 < f < f1 else 0.0


class Poza:
    def __init__(self):
        self.o, self.t = {}, {}

    def obr(self, kosc, rx=0.0, ry=0.0, rz=0.0):
        a = self.o.get(kosc, (0.0, 0.0, 0.0))
        self.o[kosc] = (a[0] + rx, a[1] + ry, a[2] + rz)

    def prz(self, kosc, x=0.0, y=0.0, z=0.0):
        a = self.t.get(kosc, (0.0, 0.0, 0.0))
        self.t[kosc] = (a[0] + x, a[1] + y, a[2] + z)

    def wokol(self, kosc, kat, os_yz, przeciw=()):
        """Pochylenie kości `kosc` o `kat` (rx) wokół poziomej osi przechodzącej przez punkt os_yz = (dy, dz) liczony od
        stawu tej kości (np. linia tylnych bioder, gdy zwierz staje dęba). Kości z `przeciw` zostają pionowo."""
        a, (y, z) = math.radians(kat), os_yz
        self.obr(kosc, rx=kat)
        self.prz(kosc, y=y - (y * math.cos(a) - z * math.sin(a)), z=z - (y * math.sin(a) + z * math.cos(a)))
        for n in przeciw:
            self.obr(n, rx=-kat)


def nagraj(p, nazwa, dlugosc, fn, petla=False):
    """Zapis klipu: klucz co klatkę dla każdej kości, której klip dotyka. Pętla musi sama wracać do pozy z klatki 0
    (pełny obrót kończy się na 360°, nie na 0 — inaczej silnik gry cofa obrót w ostatniej klatce).
    Zmienna środowiska GORY_KLIP=<nazwa> zostawia w modelu tylko ten klip (podgląd z ciasnym kadrem)."""
    if os.environ.get("GORY_KLIP") not in (None, "", nazwa):
        return None
    pozy = []
    for f in range(dlugosc + 1):
        q = Poza()
        fn(q, f)
        pozy.append(q)
    if petla:
        for pole, okres, prog in (("o", 360.0, 1.0), ("t", None, 0.05)):
            a, b = getattr(pozy[0], pole), getattr(pozy[-1], pole)
            for kosc in set(a) | set(b):
                for x, y in zip(a.get(kosc, (0, 0, 0)), b.get(kosc, (0, 0, 0))):
                    r = abs(x - y) if okres is None else abs((x - y + okres / 2) % okres - okres / 2)
                    if r > prog:
                        raise ValueError("klip %s: pętla się nie zamyka na kości %s (różnica %.2f)" % (nazwa, kosc, r))
    k = p.klip(nazwa, dlugosc, 30, petla)
    for kanal, pole in (("obrot", "o"), ("przes", "t")):
        for kosc in sorted({b for q in pozy for b in getattr(q, pole)}):
            for f, q in enumerate(pozy):
                k.klucz(f, kosc, wyg="liniowo", **{kanal: getattr(q, pole).get(kosc, (0.0, 0.0, 0.0))})
    return k
