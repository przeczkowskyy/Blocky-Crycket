# -*- coding: utf-8 -*-
"""Krótki film „Two Earths”: jedno źródło czasów dla ujęć, napisów i efektów (sekundy od początku filmu).

Trend z 12.2026: dwie Ziemie spadają na siebie, w tle smutna piosenka o końcu świata. Piosenkę dodaje człowiek w aplikacji (opis: README), w pliku są tylko efekty.
Karol 28.12.2026: planety ogromne, kot malutki, kamera leci zoomem z kosmosu na planetę; bohater inny niż Crycket (nowa kocia rodzina, historia poza serialem)."""
UJECIA = [(1, 0.0, 4.4, "zoom z kosmosu"), (2, 4.4, 7.0, "pusta szklanka"), (3, 7.0, 11.6, "druga Ziemia i zoom na nią"), (4, 11.6, 15.5, "mleko z jednego świata do drugiego"),
          (5, 15.5, 20.0, "nos w nos i z powrotem w kosmos")]
CZAS = 20.0
T = dict(zoom=0.35, ladowanie=4.05,
         kropla=4.95, blask=5.35, patrzy=5.70,
         lot=8.55, przylot=10.35, zauwaza=10.30, macha=10.75,
         leje=12.10, pelna=15.05,
         boop=16.80, odlot=17.45, koniec=19.90)
# (od, do, wiersze): napis stoi zawsze w tym samym miejscu, dwa krótkie wiersze; * = żółty
NAPISY = [(0.0, 4.15, ("The night I was born,", "*my dad went to get milk.")),
          (5.55, 8.75, ("Tonight another Earth", "*is falling on ours.")),
          (9.75, 11.80, ("On that one,", "*he came home.")),
          (12.30, 15.40, ("And he brought enough", "*for both of us."))]
