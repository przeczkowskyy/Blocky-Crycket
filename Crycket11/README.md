# Crycket 11

Osobna gra na Roblox (pomysł Pawła, 24–25.12.2026). Rudy kotek trenuje kopnięcie w lobby, nabija szczęście na boisku, strzela skillem, a z pokonanej bramki wypada zwierzak, który zarabia monety.

Opis gry, zadania i decyzje: sejf Obsidian [`Sejf/`](Sejf/00%20Start.md). Status: gra w Studio, **nieopublikowana**. Niczego nie zmienia w BLOCKY & CRYCKET.

## Jak zagrać
Otwórz `Crycket11/Crycket11.rbxl` w Studio i naciśnij Play.

| Co | Klawiatura | Pad | Dotyk |
|---|---|---|---|
| ruch | WASD | lewa gałka | gałka na ekranie |
| trening kopnięć (kotek kopie sam, ruch przerywa) | 1 | Y | slot z bramką |
| weź notatnik do łapki | 2–9 | z plecaka: HOLD | slot z notatnikiem |
| otwórz sklep albo trzymany notatnik | E | X | zielony przycisk |
| plecak: skille, notatniki, buty, bramki, zwierzaki | Tab | Select | plecak |
| wejście do strefy | wejdź w bramę | wejdź w bramę | wejdź w bramę |
| strzał | E | X | SHOOT |
| pominięcie animacji albo losowania | Q | B | SKIP |
| powrót do lobby | H | B | domek |

Gol pada, gdy siła dorównuje liczbie nad bramkarzem. Szczęście decyduje, jak rzadki będzie zwierzak.

## Z czego się składa
- `zrodla/wspolne/Katalog.luau` — wszystkie przedmioty, strefy, zwierzaki i liczby; `Wzory.luau` — obliczenia wspólne dla serwera i klienta.
- `zrodla/serwer/` — stan gracza, zakupy, losowania, zapis, inni gracze. Klient niczego nie rozstrzyga.
- `zrodla/klient/init.client.luau` — pętla gry; `Interfejs/` — HUD, okna, wielkie chwile; `Trening`, `Obroncy`, `Otwieranie`, `Inni`, `Dzwiek`.
- `zrodla/wspolne/` — lobby, boisko w trzech wystrojach (`Strefy/`), modele butów, bramek i notatników (`Modele/`), zwierzaki.
- `zrodla/pojedynek/` — strzały (`Ataki/`), obrony (`Obrony/`) i wspólny silnik. Zasady dla nowego skilla: [KONTRAKT.md](KONTRAKT.md).
- `modele/` — skrypty Blendera, z których powstały modele.
- `narzedzia/okno.py` — wgranie źródeł do otwartego okna, Play, zrzuty; `zamek.py` — kto teraz używa Studio albo Blendera.
- `narzedzia/balans/uruchom.py` — testy serwera (`testy`) i symulacja tempa gry (`symulacja`), bez Studio.
- `narzedzia/podglad/podglad_gry.py` — podgląd skilla bez Studio. `ui_tnij3.py` — cięcie arkuszy UI na atlasy.
- `odlozone/` — dawne osobne światy skilli, już nieużywane.

Plik `.rbxl` nie jest w repozytorium: `rojo build Crycket11 -o Crycket11/Crycket11.rbxl`.

## Pułapki
- U gracza może istnieć naraz tylko 8 edytowalnych siatek (w trybie Edit limitu nie ma). Siatki bierz z `L.siatka()` w `Klocki.luau`, nie wprost z `AssetService`.
- Zapis postępu ruszy dopiero po umieszczeniu gry na Roblox. Otwarta z pliku pamięta tylko bieżącą sesję.
