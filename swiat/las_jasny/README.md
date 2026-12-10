# swiat/las_jasny — podgląd lasu w stylu Candy Sky (propozycja)

Paweł 10.12.2026: pierwszy odcinek lasu tak jak jasne miasteczko — okrągłe drzewa, kolory z palety sali, bez ciemnych
obwódek, więcej drobiazgów. Kopia odcinka mapy gry (`swiat/las_pas/krotki/czesci.json`, Karola, bez zmian) od wejścia
z miasteczka do pierwszej polany walki, w Studio jako `Workspace/LasPasJasnyPodglad` (Z −2000). Gra jej nie używa.
Decyzja: pytanie 212 w `B&C/Produkcja/Pytania otwarte.md`.

    python -B swiat/las_jasny/generuj.py
    python tools/studio_buduj.py swiat/las_jasny/czesci.json          # buduje / odbudowuje podgląd
    python tools/studio_buduj.py swiat/las_jasny/czesci.json --usun   # usuwa podgląd

Zrzuty: `podglad/przed_po.jpg` (las w grze | podgląd), `po.jpg`, `most.jpg`, `ploty.jpg`.

Detale (kreski desek i kory, most z poręczami, płoty, kamyki, obrzeże ścieżki): `detale.py`.
