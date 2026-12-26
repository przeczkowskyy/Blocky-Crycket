# Kocia armia (nazwa robocza: Raise a Cat Army)

Następna gra Karola (D-357). Pomysł, zasady i plan: `B&C/Wytwórnia/Pomysły/Kocia armia.md`. W Roblox Studio nie ma jeszcze nic.

## `pokaz/` — pierwsza minuta gry w przeglądarce
Szarża na twierdzę, Król Odkurzacz wciąga koty, a potem otwieranie: 10 kotów z pudeł i 7 przedmiotów z półki.

- **Uruchomienie:** `python -m http.server 8899 -d swiat/armia/pokaz`, potem `http://127.0.0.1:8899`. Bez instalowania czegokolwiek.
- **Sterowanie:** jeden duży przycisk. Pod trzema kreskami w prawym górnym rogu jest lista wszystkich wejść i opis pomysłu.
- **Skąd kot:** model ciała, szkielet i ruchy (`clips.json`) pochodzą z naszego kota (`swiat/postacie`, `src/shared/KlipyKota`). Cała reszta jest narysowana kodem od nowa.
- **Dźwięki** są robocze, liczone w przeglądarce.

| Plik | Co w nim jest |
|---|---|
| `main.js` | interfejs, kolejność scen, losowanie |
| `battle.js` | szarża i Król Odkurzacz |
| `box.js`, `cats.js` | pudło, dziesięć kotów, szanse (`w` = losy na milion) |
| `shelf.js` | półka, siedem przedmiotów, szanse |
| `world.js` | kuchnia, twierdza, armia, Król, efekty |
| `toys.js` | bryły i kot |
| `stage.js`, `sound.js`, `sheet.js` | kamera i światło, dźwięki, arkusz „O pomyśle” |

## `narzedzia/` — próby bez człowieka
Potrzebny Python z `playwright` i Edge. Zrzuty trafiają do `swiat/armia/narzedzia/kadry/` (poza gitem).

- `python seria.py <szer> <wys> <plik> <kolumn> <skala> "<js>" …` — wiele scen w jednej przeglądarce, każda jako klatka arkusza. W trybie `#test` strona daje obiekt `demo` (np. `demo.boxes(demo.CATS[0]); await demo.run(6)`).
- `python naczas.py <szer> <wys> <plik> gra 4 0 nic` — gra w czasie rzeczywistym prawdziwymi kliknięciami i mierzy płynność.

## Licencje
three.js r170 (MIT), Luckiest Guy (Apache 2.0), Nunito (OFL 1.1).
