---
status: propozycja
tags: [ui, styl]
implementacja: brak — arkusze poglądowe i prompty, 2026-12-07 (polecenie Pawła)
---
# Jeden styl UI — kierunki, ramka statystyk i kroje pisma (propozycja)

Paweł 7.12.2026: „musimy ukierunkować nasze UI wszystkie w jedną stronę… żeby każde mniej więcej wyglądało podobnie kolorystycznie, podobnie stylistycznie, a nie tak, że mamy ekwipunek, który jest kolorowy, niebieski, potem maga, który jest taki i taki, potem kuźnię, która jest cała czarno-pomarańczowa”. Wcześniej tego dnia: litery ocen przy statystykach „są mega git”, ale ramkę, w której się wyświetlają, chce przerobić, i prosi o trzy kroje pisma dla całej gry.

**Wybór Pawła 7.12.2026: kierunek C — Candy Sky (decyzja D-249 w [[Rejestr decyzji]]).** Okna będą przebudowywane po kolei; na razie nic nie jest dodawane do gry. Kolejność (Paweł 7.12): najpierw [[HUD]] — podgląd w raporcie `r-20261207-215605-f20e`, pytanie 188 — potem [[Okno ekwipunku]]. Kierunki A i B zostają tu tylko jako zapis porównania. Kroje pisma są jeszcze do wyboru: pytanie 186 w [[Pytania otwarte]]. Arkusze poglądowe: raport `r-20261207-202419-e599` w panelu.

## Trzy kierunki
Każdy prompt daje jeden arkusz: po lewej ramka statystyk przedmiotu z literami ocen, po prawej okno ekwipunku w tym samym stylu, na dole wspólny zestaw (przyciski, plakietki ocen, licznik Rybek). Prompty są złożone według [[Instrukcja promptów — Glossy Ink]]: stały początek, zmienny środek, stały koniec i osobny akapit negative. Napisy w cudzysłowach są tu celowo — to makiety do oglądania, nie grafiki do gry.

**Jak użyć w Gemini:** wklej cały blok i dołącz obraz `assets/refs/KeyArt_ref.jpg` jako wzór stylu. Żeby dostać samą ramkę statystyk, usuń zdania od `RIGHT:` do końca akapitu o `BOTTOM ROW`. Jeśli model wklei postacie z obrazu wzorcowego, dopisz w środku: `Only UI elements on the sheet: no characters, no scenery.`

### Kierunek A — Royal Jelly — granat i złoto
Granatowo-fioletowe „żelkowe” panele z cienką złotą obwódką; wiersze statystyk i sloty jako ciemniejsze wgłębione pigułki; nagłówki na złoconych banerach.

```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Layout (UI style sheet "ROYAL JELLY", one consistent skin for every window of the game, three parts on one sheet). Skin: deep royal navy-purple glossy jelly panels with big rounded corners and a thin brushed-gold rim, no heavy frames; stat rows and item slots are darker recessed rounded pills; titles sit on gold-trimmed banners; accent colours are vivid and candy-bright against the dark panels. LEFT: a tall item tooltip card. Its header strip is tinted lime green and carries the text "CANDLE WAND" with a small subtitle "COMMON - FOREST". Below are four stat rows; every row starts with a square glossy grade badge holding one big letter, then the stat name, then the number: a grey badge "F" with "DAMAGE 4", a gold badge "S" with "INTELLIGENCE 12", a blue badge "B" with "LUCK 7", a purple badge "A" with "DEXTERITY 9". A small bottom line reads "REQUIRES LEVEL 7". RIGHT: a wide equipment window in exactly the same skin, ONE single unified connected board, no gap in the middle, with a title banner carrying the text "EQUIPMENT", a glossy red "X" button in the top-right corner, a completely EMPTY dark glossy portrait frame on the left, a 4 x 3 grid of empty rounded-square item slots on the right and three round tab buttons on the side. BOTTOM ROW, the shared kit: a wide yellow glossy button with the text "UPGRADE", a green button "EQUIP", a red button "SELL", a row of eight grade badges "F" "D" "C" "B" "A" "S" "SS" "SSS" coloured grey, bronze, green, blue, purple, gold, orange and rainbow, and a counter pill with a gold fish icon and the number "1250". The same colours, the same rim and the same corner radius on every element. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### Kierunek B — Warm Wood — jasne drewno i pergamin
Jasne miodowe drewno z cienkimi listwami i mosiężnymi nitami; środek paneli to kremowy pergamin z ciemnobrązowym pismem; nagłówki na czerwonych skórzanych paskach; plakietki ocen jak pieczęcie.

```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Layout (UI style sheet "WARM WOOD", one consistent skin for every window of the game, three parts on one sheet). Skin: warm honey-coloured wooden boards with thin light wooden slats as the rim and small brass corner rivets, no heavy stone frames; the inside of every panel is a cream parchment sheet with dark brown lettering; stat rows and item slots are slightly darker parchment strips with a thin brown outline; titles sit on red leather straps with brass buckles; grade badges look like round wax seals. LEFT: a tall item tooltip card. Its header strip is tinted lime green and carries the text "CANDLE WAND" with a small subtitle "COMMON - FOREST". Below are four stat rows; every row starts with a square glossy grade badge holding one big letter, then the stat name, then the number: a grey badge "F" with "DAMAGE 4", a gold badge "S" with "INTELLIGENCE 12", a blue badge "B" with "LUCK 7", a purple badge "A" with "DEXTERITY 9". A small bottom line reads "REQUIRES LEVEL 7". RIGHT: a wide equipment window in exactly the same skin, ONE single unified connected board, no gap in the middle, with a title banner carrying the text "EQUIPMENT", a glossy red "X" button in the top-right corner, a completely EMPTY dark glossy portrait frame on the left, a 4 x 3 grid of empty rounded-square item slots on the right and three round tab buttons on the side. BOTTOM ROW, the shared kit: a wide yellow glossy button with the text "UPGRADE", a green button "EQUIP", a red button "SELL", a row of eight grade badges "F" "D" "C" "B" "A" "S" "SS" "SSS" coloured grey, bronze, green, blue, purple, gold, orange and rainbow, and a counter pill with a gold fish icon and the number "1250". The same colours, the same rim and the same corner radius on every element. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### Kierunek C — Candy Sky — jasny błękit i białe karty
Jasnobłękitne „żelkowe” panele z bardzo okrągłymi rogami i białym wnętrzem; wiersze i sloty jako bladoniebieskie kafelki; nagłówki na żółtych banerach.

```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Layout (UI style sheet "CANDY SKY", one consistent skin for every window of the game, three parts on one sheet). Skin: bright sky-blue glossy jelly panels with very round bubbly corners and a thin white inner rim, no heavy frames; the inside of every panel holds clean white rounded cards; stat rows and item slots are soft pale-blue rounded tiles; titles sit on sunny yellow banners; everything is cheerful, light and candy-like. LEFT: a tall item tooltip card. Its header strip is tinted lime green and carries the text "CANDLE WAND" with a small subtitle "COMMON - FOREST". Below are four stat rows; every row starts with a square glossy grade badge holding one big letter, then the stat name, then the number: a grey badge "F" with "DAMAGE 4", a gold badge "S" with "INTELLIGENCE 12", a blue badge "B" with "LUCK 7", a purple badge "A" with "DEXTERITY 9". A small bottom line reads "REQUIRES LEVEL 7". RIGHT: a wide equipment window in exactly the same skin, ONE single unified connected board, no gap in the middle, with a title banner carrying the text "EQUIPMENT", a glossy red "X" button in the top-right corner, a completely EMPTY dark glossy portrait frame on the left, a 4 x 3 grid of empty rounded-square item slots on the right and three round tab buttons on the side. BOTTOM ROW, the shared kit: a wide yellow glossy button with the text "UPGRADE", a green button "EQUIP", a red button "SELL", a row of eight grade badges "F" "D" "C" "B" "A" "S" "SS" "SSS" coloured grey, bronze, green, blue, purple, gold, orange and rainbow, and a counter pill with a gold fish icon and the number "1250". The same colours, the same rim and the same corner radius on every element. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

## Kroje pisma
Wszystkie są w Robloksie, bez wgrywania. Po wyborze Candy Sky pięć opcji zostało naniesionych na ten arkusz (napisy z generatora zdjęte, nowe nałożone programem): raport `r-20261207-204932-99b5` — (1) Luckiest Guy + Fredoka One, (2) Fredoka One wszędzie, (3) Titan One + Nunito, (4) Bangers + Nunito, (5) Denk One + Nunito. Tabela niżej to pierwsze trzy pary sprzed wyboru kierunku (arkusz: czwarty obraz w raporcie `r-20261207-202419-e599`).

| Nr | Tytuły i liczby | Treść | Koszt zmiany |
|---|---|---|---|
| 1 | Luckiest Guy (jak dziś) | Fredoka One | mały: tytuły zostają, zmienia się tylko krój treści (dziś GothamSSm w kilkunastu miejscach) |
| 2 | Bangers | Nunito | duży: Luckiest Guy jest w 372 miejscach kodu i w napisach wtopionych w przyciski [[HUD]] |
| 3 | Denk One | Nunito | duży, jak wyżej |

## Zdanie agenta (D-114)
**Zgadzam się z poprawką.** Jeden styl to realny zysk — spójne UI wygląda na skończoną grę. Poprawka: nie przebudowywać okien od zera. Wystarczy jeden zestaw części (ramka okna 9-slice, nagłówek, przyciski, slot, podpowiedź, paleta, kroje) i przemalowanie okien po kolei, układy zostają.

- **Polecam kierunek A i kroje 1.** Na ciemnym tle barwy ocen i rzadkości czyta się najlepiej; nowe koło ulepszania (`src/client/KoloOcen.luau`) już tak wygląda; panele, pigułki i obwódki da się zbudować w Robloksie bez grafik, więc spójność nie zależy od generatora.
- **B** najlepiej pasuje do średniowiecznego świata, ale kolorowe nazwy statystyk słabiej czyta się na pergaminie i każde okno wymaga osobnych grafik drewna.
- **C** jest najbliżej dzisiejszego [[Okno ekwipunku]] i popularnych symulatorów, przez to najmniej „własny”.
- **Zmienię zdanie, jeśli** testerzy (dzieci) wyraźnie chętniej klikają w jasny wariant albo ciemne okna okażą się nieczytelne na telefonie w słońcu.
- **Koszt:** zestaw części i jedno okno na próbę to jedna sesja; wszystkie okna — kilka sesji. Kroje 2 i 3 dokładają wymianę kroju w 372 miejscach i przerysowanie przycisków HUD.

## Co dalej
1. Paweł wybiera kierunek i kroje (pytanie 186) albo generuje własne arkusze w Gemini.
2. Zestaw części w wybranym stylu i jedno okno na próbę (proponuję okno ulepszania — i tak jest przepisywane pod oceny, D-247).
3. Pozostałe okna po kolei: podpowiedź przedmiotu, ekwipunek, kuźnia, okno maga, sklep.
