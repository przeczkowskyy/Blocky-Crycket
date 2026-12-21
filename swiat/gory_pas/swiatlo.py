# -*- coding: utf-8 -*-
"""Kolory Gór pod światło gry (własna kopia metody z Pustyni — bez importu z `swiat/pustynia_pas`).

Oświetlenie miejsca w Studio mocno rozjaśnia pastele: w szkicu 1 (Studio, 21.12.2026) łąka wyszła prawie miętowa, ubity
plac kremowy, liliowy granit wyraźnie bledszy niż w Blenderze. Lekcja z Pustyni (`.claude/skills/budowanie-map/SKILL.md` §6):
przyjęte krainy mają medianę nasycenia ok. 0,6 i jasności ok. 0,75. Dlatego ostatni krok generatora podnosi nasycenie
i obniża jasność każdej widocznej części poza Neonem; odcień zostaje, biel (śnieg, chmury) zostaje prawie biała.

Stałe są te same co w Pustyni (to samo miejsce, to samo światło). NIE były sprawdzane dla Gór w Studio — po przebudowie
trzeba porównać zrzut i w razie czego zmienić dwie liczby poniżej.
"""
import colorsys

SWIATLO_NASYCENIE = 1.9      # wykładnik nasycenia (1 = bez zmian)
SWIATLO_JASNOSC = 0.86       # mnożnik jasności kolorów nasyconych


def kolor_pod_swiatlo(h):
    """Kolor z projektu („RRGGBB”) → kolor do gry."""
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    o, n, j = colorsys.rgb_to_hsv(r, g, b)
    zolty = max(0.0, 1.0 - abs(o * 360.0 - 46.0) / 16.0)              # żółcie i ochry: przyciemnione robią się musztardowe
    moc = SWIATLO_NASYCENIE - 0.35 * zolty
    jasnosc = SWIATLO_JASNOSC + 0.10 * zolty
    n2 = 1.0 - (1.0 - n) ** moc
    j2 = j * (jasnosc + (0.98 - jasnosc) * (1.0 - n2) ** 4)
    return "%02X%02X%02X" % tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb(o, n2, j2))


def _hsv(h):
    return colorsys.rgb_to_hsv(*(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)))


def mediany(s):
    """(mediana nasycenia, mediana jasności) po widocznych częściach poza Neonem — z grubsza, po sztukach, nie po polu."""
    ns, js = [], []
    for c in s.czesci:
        if s.materialy[c[12]] == "Neon" or c[13] >= 0.98:
            continue
        _, n, j = _hsv(c[11])
        ns.append(n)
        js.append(j)
    ns.sort()
    js.sort()
    return (ns[len(ns) // 2], js[len(js) // 2]) if ns else (0.0, 0.0)


def pod_swiatlo_gry(s):
    """Ostatni krok generatora: kolor_pod_swiatlo na każdej widocznej części poza Neonem. Zwraca liczbę zmienionych."""
    n = 0
    pamiec = {}
    for c in s.czesci:
        if s.materialy[c[12]] == "Neon" or c[13] >= 0.98:
            continue
        h0 = c[11].upper()
        h = pamiec.get(h0)
        if h is None:
            h = pamiec[h0] = kolor_pod_swiatlo(h0)
        n += h != h0
        c[11] = h
    return n
