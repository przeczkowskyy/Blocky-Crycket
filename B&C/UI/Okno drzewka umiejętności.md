---
status: propozycja
tags: [ui, drzewko, prompty, higgsfield]
źródło: "polecenie Pawła 2026-11-15 (okno drzewka: Player / Fortress / Pets); decyzje D-055, D-056, D-057"
---
# Okno drzewka umiejętności

## Opis
Okno drzewek z D-055/D-056 według polecenia Pawła z 15.11. To **propozycja układu**; zasady kupowania węzłów są w [[Drzewko umiejętności postaci]] (węzły za Gemy, D-057).

- **Wejście:** okrągła ikonka drzewa w [[Okno ekwipunku]], w prawym górnym rogu ramki portretu gracza. Kliknięcie otwiera okno.
- **Wykrzyknik** nad ikonką, gdy gracz może kupić jakiś węzeł (stać go na najtańszy dostępny).
- **Okno:** jedna karta, nagłówek „SKILL TREE”, trzy zakładki **Player / Fortress / Pets**. Napisy natywnie w Roblox.
- **Otwiera się od razu na zakładce Player** — bez dodatkowego pustego okna ani ekranu wyboru (Paweł, 15.11).

| Zakładka | Tło karty | Gałęzie |
|---|---|---|
| **Player** (domyślna) | Roblox-rycerz | **Stats** — % do statystyk (na start klasa Wojownik) · **Income** — % do zdobywanego Złota, EXP i Diamentów · **Skills** — umiejętności walki aktywne i pasywne, sloty (D-055) |
| **Fortress** | mały kanciasty zamek | **Training Center** — szybsze zdobywanie statystyk w budynku · **Income** — więcej surowców, czasowe gainy · **Timer** — krótszy czas budowy |
| **Pets** | gniazdo z kolorowymi jajkami | **Pet Stats** — % do statystyk petów (m.in. PET INTELLIGENCE i PET DEXTERITY — Paweł 15.11) · **Eggs** — szybsze jajka, kilka naraz · **Luck** — lepsze szanse w jajkach · **Capacity** — więcej petów przy graczu i większy ekwipunek petów |

Ikony węzłów to okrągłe medaliony, po 6 na gałąź. Wartości („+5% Gold”) są tekstem natywnym, nie w grafice.

### Układ: przesuwana mapa węzłów (Paweł, 15.11)
Zamiast równych rzędów — **rozgałęziona mapa**, którą przeciąga się myszką albo palcem w obrębie karty (tło karty stoi w miejscu).
- W środku węzeł startowy zakładki (Player: ikona drzewa), od niego gałęzie w różne strony: Stats w lewo, Income w prawo, Skills w dół; gałęzie się rozwidlają.
- **Kupiony** węzeł: pełny kolor, licznik poziomu („1/5”), złota linia do rodzica. **Dostępny** (rodzic kupiony): kolor, nazwa i cena w Gemach. **Ukryty**: ciemne kółko „?” — sąsiad dostępnego. Dalsze węzły są niewidoczne, dopóki gracz do nich nie dojdzie.
- Ikony powtarzają się z numerem (STR I, STR II…), więc mapa może być duża bez nowych grafik.
- **Start (Paweł, 15.11):** na początku widać tylko węzeł centralny zakładki — mini rycerz (Player), mini twierdza (Fortress), gniazdo z jajkami (Pets) — i trzy „?” wokół niego. Gracz kupuje go za niewielką liczbę Diamentów; dopiero wtedy odkrywają się gałęzie.
- Cena przy węźle: nasza ikona Diamentu z [[HUD]] + liczba (nie symbol).
- Zakryty węzeł: osobna ikona „?” (`NodeHidden`).
- Makieta: Figma, strona „Equipment Panel”, ramka „SkillTreeWindow — mapa” (node 33:78).

## Wersja heksagonalna (D-204) — makieta do akceptacji Pawła, 30.11.2026
Polecenie Pawła z 30.11 (czat z Claude Code) rozwija D-204. To nadal **propozycja** (D-204 bez podpisów), ale od nocy 30.11 **okno heksagonalne jest wdrożone w Studio** zamiast okna z gałęziami — Paweł zgodził się na upload grafik i budowę.

- **Makiety:** `assets/makiety/2026-11-30/makieta_drzewko_player.jpg` i `makieta_drzewko_pets.jpg`.
- **Układ:** plaster heksów „płaskim bokiem do góry”, na środku złoty heks zakładki (HERO / PETS), ulepszenia przylegają do siebie zamiast linii. Mapę nadal się przesuwa i przybliża.
- **Stany heksa:** kupiony w całości — niebieski z napisem MAX; kupiony częściowo — ciecz do wysokości poziomu (np. 3/5); dostępny — szary z ceną w Diamentach i poświatą; zakryty — ciemny „?”; „SOON” — widać, nie da się kupić.
- **Ulepszanie:** przytrzymanie heksa jak dotąd — Diamenty lecą do heksa, ciecz rośnie; po napełnieniu całego heksa niebieskie fajerwerki z iskier i diamentów. Dźwięki kliknięcia, napełniania i wybuchu.
- **Podpowiedź zamiast paska na dole (Paweł 30.11, trzecia wersja makiety):** po najechaniu na heks (na telefonie: po dotknięciu) przy heksie pojawia się dymek w kamiennej ramce z kryształami (`HexDymek`, Higgsfield, 1 wariant): nazwa, poziom, co ulepszenie daje, cena kolejnego poziomu i „HOLD TO UPGRADE”. Ikony na heksach nieco mniejsze (ok. 46% szerokości kafla) i ustawiane środkiem ciężkości rysunku, nie ramką obrazka.
- **Okno:** bez wypalonej ramki — nowe tło (`SkillTreeBgHex`, jaskinia z plastrem), dwie zakładki PLAYER | PETS jako jedna podwójna pigułka bez szpary, licznik Diamentów, X.
- **Wejście:** nowy, szósty przycisk „SKILLS” w lewej kolumnie HUD (`HudWideSkills`, fioletowy). Ikonka drzewa w ekwipunku na razie zostaje.
- **Premie mają działać** (warunek z uwagi przy D-204): procenty statystyk i łupu idą do walki przez `StanGracza/Sygnaly/Modyfikatory` (źródło `drzewko`), okno ekwipunku pokazuje statystyki z premią, postęp zapisuje się w profilu (`DanePakietu`, pakiet `drzewko`). Kod roboczy poza repozytorium (`build/drzewko_heksy_wip/`).

| Zakładka | Heksy |
|---|---|
| **Player** | Statystyki: Strength I–II, Constitution I–II, Intelligence, Dexterity, Armor, Luck, All Stats · Dochód: Gold I–II, EXP I–II, Treasure (Złoto i EXP z walk) · Umiejętności: Skill Slot I–III, Power Slash, Shield Block, Crushing Blow, Stone Skin, War Cry |
| **Pets** (bez walk petów, D-203) | Działają od razu: **Fast Hatch** (−1 kliknięcie przy jajku, 3 poziomy) · **Double / Triple Hatch** (2 i 3 jajka jednym zakupem) · **Pet Bag I–II** (magazyn 50 → do 200) · Oznaczone „SOON”, bo wymagają serwera petów Karola: Lucky Eggs, Auto Hatch, Pet Slot, Bigger Pen, Fish Feast (Rybki/s), Egg Deal (tańsze jajka) — pytanie 144 |

Usunięte ze starego drzewka petów: Pet Attack, Pet Health, Pet Defense, Pet Dexterity, Pet Luck, Pet Intelligence, Instant Hatch, Golden / Rainbow / Legendary Chance, Loyalty. Zakładka Fortress wypada z danych (forteca nie powstaje — D-192).

Grafiki: kafle heksów (`HexTile`, `HexFill`, `HexGlow`, `HexSpark`) rysuje kod `tools/drzewko_sklep_assets.py`; tło i przycisk z Higgsfield (Nano Banana 2.1, 1 wariant). Środek promptu tła: wnętrze granatowej kryształowej jaskini z delikatnym wzorem plastra miodu, cyjanowe iskry, jaśniejszy środek, bez postaci i napisów. Środek promptu przycisku: jeden szeroki przycisk jak pozostałe w kolumnie HUD, fioletowy, po lewej ikona z trzech heksów (złoty i dwa niebieskie), prawa część pusta na napis. **Ikony węzłów nowe, bez kółek** (Paweł 30.11: „sam mieczyk”, żeby zgrywały się z heksami): dwa arkusze Higgsfield — `HexIkonyPlayer` (6×3: hełm bohatera, miecz, serce, księga, but ze skrzydłem, tarcza, koniczyna, wieniec z klejnotem, moneta, gwiazda, skrzynia, gniazdo z kłódką, cięcie, blok tarczą, młot, kamienna pięść, róg bojowy, mikstura many) i `HexIkonyPets` (4×3: gniazdo, jajko z piorunem, dwa i trzy jajka, jajko z koniczyną, jajko ze strzałkami, plecak, skrzynie, obroża, zagroda, ryba z monetami, jajko z metką). Cięcie: `tools/drzewko_ikony_assets.py` → `assets/processed/DrzewkoHeksy/Hex*.png`, plansza `contact_ikony.png`.

## Prompty (Higgsfield, format [[Instrukcja promptów — Glossy Ink|Glossy Ink]])
Ustawienia dla każdego: model **Nano Banana 2.1**, referencja stylu `assets/refs/KeyArt_ref.jpg`, proporcje i rozdzielczość jak w tabeli. Części stałe są skopiowane 1:1 z szablonów skilla `/asset`; negative jest ostatnim akapitem promptu, bo model nie ma osobnego pola.

**Gdzie zapisać wynik:** wybrany obraz wrzuć do `assets/raw/<Nazwa>/` (np. `assets/raw/IconsPlayerStats/v1.png`). Dalej skill `/asset` tnie arkusze, wrzuca do Figmy i — po „tak” — do Roblox.

| Nazwa | Co | Proporcje | Rozdzielczość |
|---|---|---|---|
| `SkillTreeButtons` | Przycisk drzewka + wykrzyknik (2 ikony na arkuszu) | 3:2 | 2k |
| `SkillTreeFrame` | Okno Skill Tree: nagłówek + 3 zakładki, puste wnętrze | 4:3 | 4k |
| `SkillTreeBgPlayer` | Tło karty Player: Roblox-rycerz | 3:2 | 4k |
| `SkillTreeBgFortress` | Tło karty Fortress: mały kanciasty zamek | 3:2 | 4k |
| `SkillTreeBgPets` | Tło karty Pets: gniazdo z kolorowymi jajkami | 3:2 | 4k |
| `IconsPlayerStats` | Player → Stats (Wojownik): % do STR, CONST, INT, DEX, LUCK, ARMOR | 3:2 | 2k |
| `IconsPlayerIncome` | Player → Income: Złoto, EXP, Diamenty | 3:2 | 2k |
| `IconsPlayerSkills` | Player → Skills (Wojownik): umiejętności aktywne i pasywne, sloty | 3:2 | 2k |
| `IconsFortressTraining` | Fortress → Training Center: zdobywanie statystyk | 3:2 | 2k |
| `IconsFortressIncome` | Fortress → Income: surowce i czasowe gainy | 3:2 | 2k |
| `IconsFortressTimer` | Fortress → Timer: krótsza budowa | 3:2 | 2k |
| `IconsPetsStats` | Pets → Pet Stats: % do statystyk petów | 3:2 | 2k |
| `IconsPetsEggs` | Pets → Eggs: szybsze jajka, kilka naraz | 3:2 | 2k |
| `IconsPetsLuck` | Pets → Luck: lepsze szanse w jajkach | 3:2 | 2k |
| `IconsPetsCapacity` | Pets → Capacity: więcej petów przy graczu, większy ekwipunek petów | 3:2 | 2k |

### SkillTreeButtons — Przycisk drzewka + wykrzyknik (2 ikony na arkuszu)
Proporcje 3:2, 2k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Sprite sheet of 2 separate round game UI buttons side by side with a wide white gap between them, both fully separate and not touching. Left: a round glossy button with a thin delicate brushed-gold rim and an emerald green #4CB33C jelly face with a glassy shine on its upper-left, centered on it a chunky cartoon tree with a thick brown trunk, a round leafy crown and three tiny glowing gold orbs hanging in the leaves, the whole tree fully inside the circle. Right: a smaller round notification badge, a glossy red #EC6E66 jelly circle with a thin gold rim and one bold chunky white exclamation mark with a thick black outline in its center. no text, no letters, no numbers, no logo, no watermark. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### SkillTreeFrame — Okno Skill Tree: nagłówek + 3 zakładki, puste wnętrze
Proporcje 4:3, 4k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Layout (Skill Tree Window): ONE single unified connected card window with a thin delicate brushed-gold rim and thin wooden strips, a blank wooden banner plaque on the top center without text, and a glossy red rounded-square "X" button in the top-right corner. Directly under the banner, a row of 3 wide blank glossy jelly tabs without text attached to the top edge of the content area like folder tabs, left to right: orange #FFC06A, royal purple #BE78F0, green #78D2A4, each with a thick black outline. Below the tabs: one large EMPTY content area with a soft light parchment-beige inner panel and a subtle inner shadow, completely empty, nothing drawn inside, it will be filled by the game engine. No text, no letters, no numbers, no icons inside the content area. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### SkillTreeBgPlayer — Tło karty Player: Roblox-rycerz
Proporcje 3:2, 4k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Wide 3:2 soft calm background illustration for the inside of a game skill tree card, a warm medieval house interior with wooden beams, stone walls and soft candlelight glow, in the center a big friendly blocky Roblox-style knight with a steel helmet, steel armor, a sword and a round wooden shield with a gold rim, standing heroically, painted slightly faded and low-contrast so that small round icons placed on top later stay readable, the main subject in the center with lots of calm empty space around it, no UI elements, no icons, no frame, no text, no letters, no numbers, no logo, no watermark, full illustrated background. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### SkillTreeBgFortress — Tło karty Fortress: mały kanciasty zamek
Proporcje 3:2, 4k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Wide 3:2 soft calm background illustration for the inside of a game skill tree card, a small chunky blocky cartoon castle keep with slightly crooked square towers, red and gold banners and a wooden gate, standing on a little green hill with a few blocky voxel trees, warm sunset sky, painted slightly faded and low-contrast so that small round icons placed on top later stay readable, the main subject in the center with lots of calm empty space around it, no UI elements, no icons, no frame, no text, no letters, no numbers, no logo, no watermark, full illustrated background. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### SkillTreeBgPets — Tło karty Pets: gniazdo z kolorowymi jajkami
Proporcje 3:2, 4k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Wide 3:2 soft calm background illustration for the inside of a game skill tree card, a big cozy bird nest woven from twigs and straw resting on soft green grass, holding many colorful spotted eggs in blue, pink, gold, green and purple, a few tiny glossy sparkles, warm soft light, painted slightly faded and low-contrast so that small round icons placed on top later stay readable, the main subject in the center with lots of calm empty space around it, no UI elements, no icons, no frame, no text, no letters, no numbers, no logo, no watermark, full illustrated background. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### IconsPlayerStats — Player → Stats (Wojownik): % do STR, CONST, INT, DEX, LUCK, ARMOR
Proporcje 3:2, 2k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Sprite sheet of 6 separate round skill tree node icons arranged in a clean grid of 3 columns and 2 rows with wide even white gaps between them, all exactly the same size and shape. Each icon: a round glossy medallion with a thin delicate brushed-gold rim and a royal purple #B54BF0 jelly face with a glassy shine on its upper-left, and one chunky painterly symbol centered fully inside the circle. Symbols in reading order (top row left to right, then bottom row left to right): 1) a steel sword (strength); 2) a big red heart (constitution and health); 3) an open blue spell book (intelligence); 4) a winged leather boot (dexterity); 5) a green four-leaf clover (luck); 6) a round steel shield with a gold rim (armor). Each icon is fully separate, nothing overlapping or touching, every symbol fully inside its circle, no text, no letters, no numbers, no logo, no watermark. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### IconsPlayerIncome — Player → Income: Złoto, EXP, Diamenty
Proporcje 3:2, 2k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Sprite sheet of 6 separate round skill tree node icons arranged in a clean grid of 3 columns and 2 rows with wide even white gaps between them, all exactly the same size and shape. Each icon: a round glossy medallion with a thin delicate brushed-gold rim and a emerald green #4CB33C jelly face with a glassy shine on its upper-left, and one chunky painterly symbol centered fully inside the circle. Symbols in reading order (top row left to right, then bottom row left to right): 1) a shiny gold coin; 2) a glowing yellow experience star; 3) a cyan faceted diamond gem; 4) a bulging brown coin pouch; 5) an open treasure chest full of gold; 6) an hourglass with golden sand. Each icon is fully separate, nothing overlapping or touching, every symbol fully inside its circle, no text, no letters, no numbers, no logo, no watermark. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### IconsPlayerSkills — Player → Skills (Wojownik): umiejętności aktywne i pasywne, sloty
Proporcje 3:2, 2k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Sprite sheet of 6 separate round skill tree node icons arranged in a clean grid of 3 columns and 2 rows with wide even white gaps between them, all exactly the same size and shape. Each icon: a round glossy medallion with a thin delicate brushed-gold rim and a red #EC6E66 jelly face with a glassy shine on its upper-left, and one chunky painterly symbol centered fully inside the circle. Symbols in reading order (top row left to right, then bottom row left to right): 1) a steel sword with a wide glowing white slash arc; 2) a heavy war hammer smashing down onto a cracked armor plate; 3) a clenched fist made of grey stone with a glowing rune; 4) a raised round shield with a bright blocking spark; 5) a knight helmet with shouting sound waves; 6) an empty golden skill slot frame with a small open padlock. Each icon is fully separate, nothing overlapping or touching, every symbol fully inside its circle, no text, no letters, no numbers, no logo, no watermark. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### IconsFortressTraining — Fortress → Training Center: zdobywanie statystyk
Proporcje 3:2, 2k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Sprite sheet of 6 separate round skill tree node icons arranged in a clean grid of 3 columns and 2 rows with wide even white gaps between them, all exactly the same size and shape. Each icon: a round glossy medallion with a thin delicate brushed-gold rim and a orange #FFC06A jelly face with a glassy shine on its upper-left, and one chunky painterly symbol centered fully inside the circle. Symbols in reading order (top row left to right, then bottom row left to right): 1) a wooden training dummy; 2) a heavy iron dumbbell; 3) two crossed wooden practice swords; 4) an archery target with an arrow in the center; 5) a sword on an anvil with sparks; 6) a flexing arm with a green up arrow. Each icon is fully separate, nothing overlapping or touching, every symbol fully inside its circle, no text, no letters, no numbers, no logo, no watermark. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### IconsFortressIncome — Fortress → Income: surowce i czasowe gainy
Proporcje 3:2, 2k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Sprite sheet of 6 separate round skill tree node icons arranged in a clean grid of 3 columns and 2 rows with wide even white gaps between them, all exactly the same size and shape. Each icon: a round glossy medallion with a thin delicate brushed-gold rim and a green #78D2A4 jelly face with a glassy shine on its upper-left, and one chunky painterly symbol centered fully inside the circle. Symbols in reading order (top row left to right, then bottom row left to right): 1) a pickaxe over a chunk of gold ore; 2) stacked wooden logs with an axe; 3) a pile of grey stone blocks; 4) a glowing purple magic crystal cluster; 5) a mine cart full of ore; 6) a round clock with a gold coin in front of it. Each icon is fully separate, nothing overlapping or touching, every symbol fully inside its circle, no text, no letters, no numbers, no logo, no watermark. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### IconsFortressTimer — Fortress → Timer: krótsza budowa
Proporcje 3:2, 2k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Sprite sheet of 6 separate round skill tree node icons arranged in a clean grid of 3 columns and 2 rows with wide even white gaps between them, all exactly the same size and shape. Each icon: a round glossy medallion with a thin delicate brushed-gold rim and a sky blue #8FDDF4 jelly face with a glassy shine on its upper-left, and one chunky painterly symbol centered fully inside the circle. Symbols in reading order (top row left to right, then bottom row left to right): 1) an hourglass with a yellow lightning bolt; 2) a builder hammer crossed with a small clock; 3) a stopwatch with a speed arrow; 4) a small blocky building with wooden scaffolding; 5) a small construction crane lifting a block; 6) two gears with a fast-forward arrow. Each icon is fully separate, nothing overlapping or touching, every symbol fully inside its circle, no text, no letters, no numbers, no logo, no watermark. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### IconsPetsStats — Pets → Pet Stats: % do statystyk petów
Proporcje 3:2, 2k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Sprite sheet of 6 separate round skill tree node icons arranged in a clean grid of 3 columns and 2 rows with wide even white gaps between them, all exactly the same size and shape. Each icon: a round glossy medallion with a thin delicate brushed-gold rim and a red #EC6E66 jelly face with a glassy shine on its upper-left, and one chunky painterly symbol centered fully inside the circle. Symbols in reading order (top row left to right, then bottom row left to right): 1) a paw print with a small sword; 2) a paw print with a heart; 3) a paw print with a shield; 4) a paw print with a lightning bolt; 5) a paw print with a four-leaf clover; 6) a paw print with a gold star. Each icon is fully separate, nothing overlapping or touching, every symbol fully inside its circle, no text, no letters, no numbers, no logo, no watermark. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### IconsPetsEggs — Pets → Eggs: szybsze jajka, kilka naraz
Proporcje 3:2, 2k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Sprite sheet of 6 separate round skill tree node icons arranged in a clean grid of 3 columns and 2 rows with wide even white gaps between them, all exactly the same size and shape. Each icon: a round glossy medallion with a thin delicate brushed-gold rim and a sky blue #8FDDF4 jelly face with a glassy shine on its upper-left, and one chunky painterly symbol centered fully inside the circle. Symbols in reading order (top row left to right, then bottom row left to right): 1) a spotted egg with a yellow lightning bolt; 2) three spotted eggs in a row; 3) a spotted egg in front of a small clock; 4) a cracking egg with sparkles; 5) a warm glowing lamp over an egg; 6) a woven basket full of eggs. Each icon is fully separate, nothing overlapping or touching, every symbol fully inside its circle, no text, no letters, no numbers, no logo, no watermark. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### IconsPetsLuck — Pets → Luck: lepsze szanse w jajkach
Proporcje 3:2, 2k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Sprite sheet of 6 separate round skill tree node icons arranged in a clean grid of 3 columns and 2 rows with wide even white gaps between them, all exactly the same size and shape. Each icon: a round glossy medallion with a thin delicate brushed-gold rim and a emerald green #4CB33C jelly face with a glassy shine on its upper-left, and one chunky painterly symbol centered fully inside the circle. Symbols in reading order (top row left to right, then bottom row left to right): 1) a shiny golden egg; 2) a rainbow striped egg; 3) an egg with a four-leaf clover; 4) a white dice next to an egg; 5) a shooting star over an egg; 6) an egg wearing a small gold crown. Each icon is fully separate, nothing overlapping or touching, every symbol fully inside its circle, no text, no letters, no numbers, no logo, no watermark. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

### IconsPetsCapacity — Pets → Capacity: więcej petów przy graczu, większy ekwipunek petów
Proporcje 3:2, 2k.
```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Sprite sheet of 6 separate round skill tree node icons arranged in a clean grid of 3 columns and 2 rows with wide even white gaps between them, all exactly the same size and shape. Each icon: a round glossy medallion with a thin delicate brushed-gold rim and a slate blue #5A6A92 jelly face with a glassy shine on its upper-left, and one chunky painterly symbol centered fully inside the circle. Symbols in reading order (top row left to right, then bottom row left to right): 1) two paw prints side by side; 2) a pet collar with a heart tag; 3) a cozy round pet bed; 4) a big backpack with a paw print; 5) a stack of wooden pet crates; 6) a small wooden dog house. Each icon is fully separate, nothing overlapping or touching, every symbol fully inside its circle, no text, no letters, no numbers, no logo, no watermark. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

## Wersja Candy Sky — makieta 8.12.2026 (propozycja, nic nie wdrożone)
Polecenie Pawła z 8.12 (czat z agentem): przerobić drzewko skilli pod styl, w jakim jest makieta ekwipunku (Candy Sky, D-249) — na razie makieta; nowe heksy i ikony wolno wygenerować, jeden arkusz, jedna wersja. Raport `r-20261208-211139-94e4`, pytanie 192 w [[Pytania otwarte]].
- **Okno:** ta sama błękitna ramka co ekwipunek, żółty baner „SKILL TREE”, zakładki PLAYER / PETS jako pigułki (żółta — aktywna), licznik Diamentów, czerwony X. Wnętrze: jasnobłękitne pole z plastrem heksów; mapę dalej się przesuwa i przybliża.
- **Stany heksa:** złoty — środek zakładki (HERO); niebieski z „MAX” — kupiony w całości; blady z niebieską cieczą do wysokości poziomu i licznikiem „3/5” — kupiony częściowo; blady z ceną w Diamentach — do kupienia; szary z „?” — zakryty. Układ węzłów bez zmian (`src/shared/SkillTreeData.luau`).
- **Dymek węzła:** mała karta jak karta podpowiedzi przedmiotu — żółty nagłówek z nazwą i poziomem, działanie, w stopce cena i „HOLD TO UPGRADE”.
- **Ikony węzłów:** dzisiejsze (`assets/processed/DrzewkoHeksy`) — pasują do stylu, nowych nie trzeba.
- **Uwagi agenta (D-114):** (1) nazwy statystyk na heksach skrócone (STR I, CON I, INT I, DEX I), bo pełne nie mieszczą się czytelnie — propozycja, spójna ze skrótami na kartach przedmiotów (D-252); (2) znika jaskinia z kryształami: okno jest spójne z resztą UI, ale mniej „magiczne” — można dodać kilka kryształów w rogach; (3) na arkuszu są dwa zapasowe heksy, zielony i fioletowy (np. „stać cię” albo umiejętności klasy); (4) jasne heksy na jasnym tle sprawdzić na telefonie; (5) efekt przytrzymania (Diamenty lecą do heksa, ciecz rośnie) zostaje — makieta go nie pokazuje.
- **Jak powstała:** jedna generacja Higgsfield (okno, sześć heksów, dwie pigułki zakładek bez napisów; 1,5 kredytu; wzory: arkusz Candy Sky i okno ekwipunku), reszta programem. Pliki w `scratchpad` sesji, nic w `assets/`.

Prompt arkusza części:

```text
2D game UI asset, strictly matching the exact hand-drawn cartoon comic style of the "Blocky & Crycket" reference art. Art Style: "Glossy Ink" aesthetic with thick 4px black comic ink outlines, vibrant painterly cel-shading, subtle pop-art halftone dots in dark corners, and crisp curved glossy white specular highlights along top-left inner edges. Typography: Chunky, slightly tilted 3D extruded blocky cartoon font with thick black outlines and dark bottom shadows (matching the "BLOCKY & CRYCKET" logo). Layout (UI parts sheet in the "CANDY SKY" skin: exactly the same skin, colours, rim thickness and corner radius as on the reference images - bright sky-blue glossy jelly panels with very round bubbly corners and a thin white inner rim, clean white and pale-blue cards, sunny yellow banners). No text, no letters, no numbers anywhere. Only UI elements on the sheet: no characters, no scenery, pure white #FFFFFF background between the parts. TOP, large, taking about two thirds of the sheet: one wide skill-tree window, ONE single unified connected board: a sky-blue glossy jelly frame with big round corners; a sunny yellow title banner sitting on the middle of the top edge, completely empty; a glossy red rounded-square close button with a white cross in the top-right corner; the whole inside of the window is one big pale sky-blue field covered with a soft, low-contrast honeycomb pattern of flat-top hexagon outlines in a slightly lighter blue, with a few tiny white sparkles - calm and EMPTY, nothing else inside the window. BOTTOM ROW, separate parts with clear white gaps between them: six big flat-top hexagon tiles (flat edge on top and bottom), all exactly the same size and shape, with softly rounded corners, a thick dark ink outline, a thin white inner rim and a curved glossy highlight on the top-left edge, every tile completely EMPTY inside: first a pale ice-blue tile, second a bright saturated sky-blue tile, third a sunny golden-yellow tile, fourth a dull soft grey-blue tile, fifth a fresh lime-green tile, sixth a candy pink-purple tile. Next to them two empty pill-shaped tab buttons of the same size: one sunny yellow, one sky blue. All icons, elements, and 3D texts are strictly contained inside the borders with nothing sticking out. Clean flat 2D mobile game UI asset, isolated on a solid flat white background, no external drop shadows.

Negative Prompt: realistic 3D, photorealism, plastic texture, blurry, external drop shadow, elements sticking out of frame, broken borders, cropped text, dark gloomy teal palette, square text brackets "[+]", stat progress bars, character inside portrait frame, floating map pins.
```

## Do ustalenia
- Liczby: koszt węzłów w Gemach i wartości procentów — do kalkulatora balansu ([[Drzewko umiejętności postaci]]).
- Gałąź **Timer** w Twierdzy i premia do zdobywania **Diamentów** w gałęzi Income — nowe względem D-056, zob. [[Pytania otwarte]] #45.
- Ile węzłów na gałąź i czy węzły mają rangi (na razie 6 ikon na gałąź).

## Stan implementacji
- [x] 2026-11-30 (Paweł, D-204): wersja heksagonalna — grafiki (kafle, tło, przycisk HUD), dane heksów i serwer z zapisem i premiami do walki napisane roboczo, makiety obu zakładek gotowe
- [x] 2026-11-30 (noc): upload 54 grafik po „tak” Pawła (przez Studio, `tools/asset_wgraj_serie.py`); **okno heksagonalne w grze** (`src/client/SkillTreeClient.client.luau` buduje całe okno, `src/gui/SkillTree.model.json` to pusta powłoka, identyfikatory w `src/shared/SkillTreeIcons.luau` z `tools/drzewko_heksy_build.py`): zakładki PLAYER | PETS, dymek podpowiedzi przy heksie, zoom kółkiem i szczypaniem
- [x] 2026-11-30: **animacja napełniania** (Paweł: „ładniejsze, bo na razie basic”): ciecz ze słupków faluje i chlapie przy każdym diamencie, diamenty lecą łukiem z rosnącym tonem, heks drży i świeci; po napełnieniu rozbłysk, fala i iskry, przy pełnym heksie trzy wybuchy fajerwerków i fanfara; puszczenie spuszcza ciecz. Dźwięki z biblioteki Roblox (te same co przy jajku)
- [x] 2026-11-30: szósty przycisk **SKILLS** w lewej kolumnie HUD (`tools/hud_pety_build_gui.py`; napis natywny, bo nie ma obrazka `HudLabelSkills`); ikonka drzewa w ekwipunku zostaje
- [x] 2026-11-30: **umiejętność z drzewka trafia do ekwipunku** — odblokowany heks z gałęzi Skills pojawia się w zakładce SKILLS plecaka i przeciąga się go na pas (istniejący `SkillSloty.server`); okno drzewka mówi o tym napisem po zakupie. Sprawdzone w Play: Skill Slot I → 1 slot, Power Slash na liście z nową ikoną
- [x] 2026-11-30: **ulepszenia petów działają** — Fast Hatch zdejmuje kliknięcia przy jajku (5 → najmniej 2), Double / Triple Hatch otwiera 2–3 jajka jednym zakupem (scenki po kolei), Pet Bag podnosi limit magazynu (baza 50; pełny magazyn blokuje zakup jajka, okno petów pokazuje „MY PETS 26/60”). Pliki: `JajkoKorowe.server`, `JajkoKoroweClient`, `OknoPetow.server`, `OknoPetowClient`
- [x] 2026-11-30 (noc, uwaga Pawła): okno zamyka **tylko X** (albo ponowne SKILLS w HUD); kliknięcie tła i mapy już go nie zamyka
- [ ] Do obejrzenia przez Pawła w grze: cała animacja napełniania i fajerwerki (agent widział tylko klatkę w połowie), telefon (sześć przycisków w kolumnie, dymek po dotknięciu), wielkość heksów
- [ ] Scenka kilku jajek naraz gra jajka po kolei, nie jednocześnie — do decyzji, czy wystarczy
- [x] 2026-11-25 (Paweł): **zakładka FORTRESS wyłączona, nie usunięta** — zostają PLAYER i PETS (forteca na razie nie powstaje). `SkillTreeData.HiddenTabs`: brak przycisku, bez wykrzyknika, serwer nie sprzedaje jej węzłów. Ramka bez środkowej zakładki (`tools/skilltree_bez_fortecy.py` → `SkillTreeFrameDwie`, `rbxassetid://139040733340029`) wgrana po „tak” Pawła i podpięta; powrót do trzech zakładek: obraz `SkillTreeFrame` w `tools/skilltree_build_gui.py`.
- [x] Specyfikacja i prompty (2026-11-15)
- [x] Grafiki wygenerowane (Paweł z promptów; 4 ikony startowe i „?” dogenerowane przez Claude, 1 wariant) (2026-11-15)
- [x] Pocięte (`tools/skilltree_assets.py`), w Figmie (strona „Equipment Panel”, sekcja „Skill Tree — Assets”), w Roblox po „tak” Pawła — 74 grafiki (2026-11-15)
- [x] Okno w Roblox: ikonka w ekwipunku, wykrzyknik, karta z 3 zakładkami (start na Player), przesuwana mapa z zoomem (2026-11-15)
- [x] Logika: dane węzłów (`src/shared/SkillTreeData.luau`), zakup za Diamenty na serwerze (`src/server/SkillTree.server.luau`, RemoteEvent `SkillTreeBuy`), premie jako atrybuty `ST_<stat>` (2026-11-15)
- [x] Test Play: zakup węzła startowego, odkrycie gałęzi (2026-11-15)
- [ ] Poprawki po uwagach Pawła (mniejsze i wyśrodkowane napisy, nazwy gałęzi bez nachodzenia, animacje) — w plikach, czeka na wdrożenie do Studio
- [x] Poprawki Pawła 17.11 (propozycja): jedno tło dla wszystkich zakładek (gwiazdozbiory rycerza i kota-maga, `SkillTreeBgStars`, 1 wariant Higgsfield), bez obwódki przy kliknięciu kółka, cena pod każdym kółkiem, bez przycisku UNLOCK — ulepszenie przez **przytrzymanie kółka** (Diamenty lecą do kółka, kółko napełnia się cieczą w 0,85 s; puszczenie cofa), zakładki jak w ekwipunku: oryginalne grafiki bez skalowania, reakcja cieniem-nakładką i podskokiem napisu (`flatButton`); X = niewidoczne pole kliknięcia nad X wypalonym w ramce (wcześniej leżał na nim inny X z ekwipunku i wychodził jasny róg). Tło wgrane
- [x] 2026-11-30 (Paweł: „jeśli nie, to zrób”): **premie drzewka działają i zapisują się** — `src/server/SkillTree.server.luau` przekazuje procenty statystyk i premię do Złota / EXP z walk do `StanGracza/Sygnaly/Modyfikatory` (źródło `drzewko`), zapisuje poziomy w profilu (`DanePakietu`, pakiet `drzewko`) i wczytuje je po wejściu; okno ekwipunku pokazuje statystykę z premią na błękitno. Wdrożone do Studio i sprawdzone w Play (Strength I 2/5 → +4% Siły bohatera walki, Gold I → +3% Złota, zapis w profilu). Działa już ze starym oknem.
- [ ] Premie bez odbiorcy: Loot (dziś liczone jak Złoto i EXP), Quest Gold, Gems, Offline oraz poziomy umiejętności (Power Slash itd.) — silnik walki ich nie czyta
- [ ] Balans cen i procentów
- [x] 2026-12-05 (Paweł: „rozbuduj drzewko o potrzebne elementy, pasywki itp.”, [[Rejestr decyzji]] D-232): **gałąź Skills według klasy** — każda klasa ma swoje 3 umiejętności aktywne i 4 pasywki silnika (Wojownik: Power Slash, Crushing Blow, Stone Skin, Shield Block, War Cry, Colossus, Armor Render, Battle Rhythm; Zwiadowca: Dive Strike, Poison Arrow, Focus, Agility, Hunter's Eye, Adrenaline, Flurry; Mag: Fireball, Ice Bolt, Barrier, Mana Flow, Toxic Stacks, Focused Magic, Magic Missile). Węzły innej klasy niewidoczne i niekupowalne; sloty wspólne. Opisy działania w podpowiedzi z danych silnika (`tools/skille_dane.py`).
- [x] 2026-12-05: **wybór ze slotów działa w walce** — `SkillSloty.server` pisze `SkillLoadoutSilnik`, serwer stanu gracza wstawia te umiejętności do opisu bohatera (tylko aktywne i pasywki klasy, najwyżej 3; pusta lista = domyślne według poziomu); wybór zapisuje się między sesjami (prefiks `SkillLoadout`). Próba Play: Zwiadowca, Agility + Dive Strike → opis walki `zwinnosc, uderzenie_z_gory`, kontrola silnika OK.
- [x] 2026-12-05: 18 nowych ikon (arkusz `assets/raw/HexIkonyKlasy/v1.png`, wycięte do `assets/processed/DrzewkoHeksy/`) wgrane przez Studio po „tak” Pawła, numery w `src/shared/SkillTreeIcons.luau` (z `tools/drzewko_heksy_build.py`)

## Powiązane
- [[Drzewko umiejętności postaci]] · [[Okno ekwipunku]] · [[Twierdza (Tycoon)]] · [[Pety]] · [[Pipeline assetów]] · [[00 Start]]
