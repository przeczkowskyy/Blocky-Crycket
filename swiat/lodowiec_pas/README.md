# Pas Lodowca — szkic układu

Status: **propozycja, szkic do oceny Pawła (22.12.2026, pytanie 276)**. To nie jest generator mapy do gry: bez kolizji, przycinarki, znaczników i Studia. Plan: `B&C/Gra/Lodowiec — plan krainy (propozycja).md`.

| Plik | Co |
|---|---|
| `podglad/pas_z_gory.jpg` | rzut z góry z podpisami i cztery widoki z ukosa |
| `podglad/z_oczu_gracza.jpg` | sześć widoków ze ścieżki |
| `szkic.py` | bryły szkicu (2710), kontrola kontrastu palety, render i plansze |

    python -B swiat/lodowiec_pas/szkic.py              # wszystko (kilkanaście sekund)
    python -B swiat/lodowiec_pas/szkic.py --kontrola   # tylko liczba części i kontrast
    python -B swiat/lodowiec_pas/szkic.py --robocze    # małe klatki do folderu tymczasowego

Układ: o = studów od wejścia (0–972), v = w poprzek (v < 0 lewa strona idącego). Długości stref jak w Pustyni i Górach, więc prawdziwy generator może przejąć podział.
