# -*- coding: utf-8 -*-
"""Krótki film „They waved back”: jedno źródło czasów dla ujęć, napisów i efektów (sekundy od początku filmu).

Trend z 12.2026: dwa światy spadają na siebie, w tle smutna piosenka o końcu świata. Historia od Karola, 28.12.2026: tragiczne zniszczenie jednej z planet; dostaje
laserem, którego koci superbohater z drugiej planety nie umie wyłączyć; bez happy endu i bez wątku miłosnego („tylko romantycznie tragicznie”), ginie razem z mieszkańcami.
Oś: bohater macha, żeby uciekali, a oni myślą, że ich pozdrawia, i mu odmachują. Początek pyta („przetrwa tylko jeden”), koniec odpowiada („on dalej macha”).

Piosenka (dodaje ją człowiek w aplikacji) startuje od 1:57,9: orkiestra uderza razem z pierwszą klatką, refren „Don't they know” wypada na odmachiwanie (15,4 s),
pauza w utworze na pustą planetę (25,1–27,0 s), „goodbye” na błysk (28,0 s), a uderzenia kotłów na cięcie do ostatniej sceny (31,9 s). Zapasowy start 1:30,1 daje ten sam refren na odmachiwanie i wybuch orkiestry na błysk."""
UJECIA = [(0, 0.0, 2.75, "dwa światy spadają na siebie"), (1, 2.75, 6.25, "jego świat strzela pierwszy"), (2, 6.25, 9.75, "dźwignia zostaje w łapach"),
          (3, 9.75, 13.05, "krzyczy i macha, żeby uciekali"), (4, 13.05, 17.05, "myślą, że ich pozdrawia"), (5, 17.05, 20.35, "mały odmachuje i przestaje"),
          (6, 20.35, 25.05, "tulą się i rozsypują w klocki"), (7, 25.05, 28.0, "leci po nich o sekundę za późno"), (8, 28.0, 31.917, "zostaje pustka"),
          (9, 31.917, 38.0, "dalej macha")]
CZAS = 38.0
T = dict(strzal=3.35, trafia=3.47, dlonie=4.05,
         ciagnie=6.60, trzask=7.65, laduje=8.07, patrzy=8.85,
         odlot=11.55, przylot=14.80, macha=14.85,
         luna=18.45, milknie=18.95, tata=19.30,
         tula=20.95, fala=22.75, pusto=24.30,
         blysk=26.95, bialo=28.0,
         unosi=32.50, odjazd=34.70)
# (od, do, wiersze): dwa krótkie wiersze zawsze w tym samym miejscu; * = żółty
NAPISY = [(0.0, 2.66, ("Two worlds were colliding.", "*Only one could survive.")),
          (3.05, 5.75, ("So his world", "*fired first.")),
          (6.45, 8.45, ("He tried to", "*turn it off.")),
          (9.95, 12.35, ("He screamed at them", "*to run.")),
          (14.55, 16.85, ("They thought", "*he was waving.")),
          (17.20, 19.00, ("So they", "*waved back.")),
          (20.65, 22.55, ("Then they", "*understood.")),
          (25.45, 27.55, ("He was one second", "*too late.")),
          (29.40, 31.75, ("His world", "*survived.")),
          (33.50, 38.3, ("He still", "*waves."))]                                    # zostaje do ostatniej klatki


def biel(t):
    """Jasność łuny na cały kadr 0..1: rośnie na końcu ujęcia 7 i miękko opada w ujęciu 8 (jeden rozbłysk w całym filmie)."""
    def gl(x, a, b):
        u = min(1.0, max(0.0, (x - a) / (b - a)))
        return u * u * (3 - 2 * u)
    return gl(t, T["blysk"], T["bialo"] - 0.08) * (1 - gl(t, T["bialo"] + 0.04, T["bialo"] + 0.95))
