# BLOCKY & CRYCKET — dokumentacja projektu

> **Stan na:** 12.11.2026 · **Faza:** 1 — Frontend
> **Źródło prawdy:** sejf Obsidian [`B&C/`](B%26C/00%20Start.md). Ten plik zbiera w jednym miejscu wiedzę z sejfu i z kodu. Jeśli coś się nie zgadza, obowiązuje sejf.

**Jak czytać statusy** (te same co w sejfie):

| Oznaczenie | Znaczenie |
|---|---|
| ✅ **kanon** | zatwierdzone przez Karola albo Pawła (wystarczy jeden, D-030), obowiązuje |
| 💡 **propozycja** | pomysł albo starsza specyfikacja, **nie jest faktem** |
| ❓ **do decyzji** | czeka na decyzję jednego z nich |

## Spis treści
1. [Gra w skrócie](#1-gra-w-skrócie)
2. [Postacie i świat](#2-postacie-i-świat)
3. [Mechaniki](#3-mechaniki)
4. [Kierunek artystyczny](#4-kierunek-artystyczny)
5. [Interfejs (UI)](#5-interfejs-ui)
6. [Architektura techniczna](#6-architektura-techniczna)
7. [Narzędzia](#7-narzędzia)
8. [Workflow](#8-workflow)
9. [Decyzje, pytania i roadmapa](#9-decyzje-pytania-i-roadmapa)
10. [Znane problemy i pułapki](#10-znane-problemy-i-pułapki)
11. [Słowniczek](#11-słowniczek)
12. [Historia zmian](#12-historia-zmian)

---

## 1. Gra w skrócie
✅ kanon · [Koncepcja i Core Loop](B%26C/Gra/Koncepcja%20i%20Core%20Loop.md)

- **Platforma:** Roblox.
- **Gatunek:** RPG / Incremental / Tycoon / Pet Collector.
- **Core loop:** powtarzalne pętle znane z Robloxa (ciągły progres, zbieranie petów, rozbudowa bazy) połączone z rozbudowanym systemem RPG i przerysowanym humorem inspirowanym przeglądarkową grą *Shakes & Fidget*.
- **Różnica względem inspiracji:** zamiast biernego czekania na odliczanie czasu misji gra stawia na akcję: instancjonowane mini-dungeony, mechaniki clicker/incremental i ruch w świecie 3D.
- **Zasada nadrzędna (D-004):** rozgrywka ma być **aktywna**. Każdy pomysł z pasywnym timerem trzeba uzasadnić i oznaczyć jako propozycję.
- **Nazwa:** oryginalna dokumentacja pisze „Blocky n Crycket”, logo i nowsze materiały „BLOCKY & CRYCKET”. Oficjalna pisownia ❓ (pytanie otwarte #1).

## 2. Postacie i świat
✅ kanon (poza kolumną „do potwierdzenia”) · [Rycerz](B%26C/Postacie/Rycerz.md) · [Kot-Mag](B%26C/Postacie/Kot-Mag.md) · [Karczmarz](B%26C/Postacie/Karczmarz.md) · [Pety](B%26C/Gra/Pety.md)

| Postać | Opis (kanon) | Do potwierdzenia (💡) |
|---|---|---|
| **Rycerz** (bohater) | kanciasty ludzik Roblox, stalowa zbroja, niebieski tabard, wielki miecz | — |
| **Kot-Mag** (bohater) | mały, kanciasty, pomarańczowy kot w purpurowej, za dużej szacie czarodzieja (ciągnie się po ziemi), z magicznym kosturem | spiczasty kapelusz, fioletowy kryształ na kosturze |
| **Karczmarz** (NPC) | prowadzi Karczmę; u niego gracz wybiera misje z drewnianej tablicy | gruby i prześmiewczy; w oknie Karczmy pokazany w ViewportFrame z komiksowym dymkiem |
| **Pies** (pet) | brązowy, kanciasty | — |
| **Slime** (pet) | świecący, niebieski (cyjanowy), w kształcie kostki | — |
| **Smok** (pet) | mały, czerwony, kanciasty | — |

Rycerz i Kot-Mag to wizytówka gry. Wszystkie postacie i pety są w stylu voxel (blokowe bryły).
**Miejsca** znane z ekranu ładowania: krzywa **Karczma**, świecący **Loch** (portal) i **Zamek na wzgórzu**.

## 3. Mechaniki

### Karczma (questy) ✅
[Karczma (Questy)](B%26C/Gra/Karczma%20%28Questy%29.md)
- Gracz wybiera **jedną z trzech misji** z drewnianej tablicy u Karczmarza i **teleportuje się do mini-dungeonu**.
- W dungeonie albo pokonuje określoną liczbę wrogów (walka 3D), albo przyspiesza questa **mechaniką clickera** na obiekcie (np. uderzanie w beczkę).
- Nagrody: **Złoto, EXP, Loot**.
- 💡 Propozycja (D-009): poziomy misji Łatwa / Średnia / Epicki Boss oraz **Energia** zużywana przez misje i odnawiana napitkiem w kuflu.

### Twierdza (tycoon) ✅
[Twierdza (Tycoon)](B%26C/Gra/Twierdza%20%28Tycoon%29.md)
- Każdy gracz ma **własną działkę (plot)**.
- Za surowce z misji buduje klockowe budynki, tak zwane **droppery**.
- Droppery **pasywnie generują Złoto i Magiczne Kryształy**.
- Do ustalenia: lista budynków, koszty, ścieżka ulepszeń, balans dochodu względem questów.

### Pety ✅
[Pety](B%26C/Gra/Pety.md)
- Wykluwają się z **jaj** (mechanika w stylu Pet Simulator).
- **Towarzyszą postaci** w świecie 3D i **modyfikują statystyki**.
- Mogą jechać na **pasywne ekspedycje**. To jedyny element pasywny, więc trzeba go pogodzić z zasadą aktywnej rozgrywki.
- Do ustalenia: rzadkości, ceny jaj, bonusy, czas i nagrody ekspedycji.

### System RPG 💡
[System RPG](B%26C/Gra/System%20RPG.md)
Kanon mówi tylko o „rozbudowanym systemie RPG” i o HUD z poziomem, HP, Maną/Energią i EXP. Lista z późniejszej specyfikacji (do potwierdzenia): poziomy i EXP, HP i Mana/Energia, ekwipunek i inwentarz, umiejętności na hotbarze, walka i loot.
Decyzja D-039 (Karol, 14.11.2026): drzewka umiejętności za Diamenty — postaci, Twierdzy i każdego peta. Drzewko postaci: [Drzewko umiejętności postaci](B%26C/Gra/Drzewko%20umiej%C4%99tno%C5%9Bci%20postaci.md) — okno ma zakładki klasa, HERO i PETS (oraz SKILLS ze slotami). Od 23.12.2026 (D-324, D-325, Karol) każda klasa ma dwie ścieżki do przełączania za darmo, ale obie trzeba kupić; na końcu ścieżki jest super-umiejętność raz na walkę, a po Strażniku Gór heks TWO PATHS. Kod mapy: `src/client/MapaDrzewka.luau`, scenki nowych umiejętności: `swiat/test_walki2/zrodla/ScenkiDrzewka.luau`, na ile starcza drzewko: `tools/walka/drzewko_dlugosc.py`. W grze od 22.12.2026 (D-320, Karol): heksy walki w drzewku bohatera są różne (np. BIG PAWS, THICK FUR, NINE LIVES), a trzy zależą od klasy; tabela w notatce, liczby w `src/shared/SkillTreeData.luau`, siła drzewka: `tools/walka/drzewko_sila.py`.
Silnik walki v2 (propozycja, 14.11.2026): [Walka v2 — silnik, klasy i umiejętności](B%26C/Gra/Walka%20v2%20%E2%80%94%20silnik%2C%20klasy%20i%20umiej%C4%99tno%C5%9Bci.md) — serwer liczy całą walkę i oddaje dziennik zdarzeń (D-016); klasy Wojownik, Zwiadowca, Mag; długość walki tylko ze statystyk i losowości (D-068); klasy zbalansowane bez kontrowania (D-069). Kod w `src/server/Walka/` i `src/shared/Walka/`, symulacja, testy i tabela balansu w `tools/walka/`. Od 19.12.2026 (D-280) statystyki są ×10: jedna stała `stale.skala_statystyk = 10` w `tools/walka/dane_walki.json`. Punkty, broń i Pancerz są ×10 u źródła (stan gracza, kowal, kuźnia, biżuteria, indeks, drzewko), potwory i stałe życia mnoży silnik, a procenty, Rybki, XP i ceny zostają bez zmian. Kuźnia mnoży egzemplarze zapisane przed skalą jeden raz (pole `skalaStatystyk`).

### Arena (PvP) 💡
[Arena (PvP)](B%26C/Gra/Arena%20%28PvP%29.md)
Kanon wspomina tylko zakładkę Arena (ikona mieczy) w HUD. Pomysł: pojedynki z innymi graczami i komiksowe dymki obrażeń („BAM!”, „POW!”, „CRIT!”).

### Waluty
- ✅ Kanon: **Złoto** i **Magiczne Kryształy**.
- Od 24.11.2026 (D-146, oba podpisy): waluta liczona atrybutem `Gold` nazywa się w grze **Rybki** i ma ikonę rybki; w kodzie zostaje `Gold`. Od 26.11.2026 tak mówią też napisy pakietów w `swiat/` (z odmianą: 1 Rybka, 3 Rybki, 5 Rybek).
- HUD z Figmy pokazuje **Złoto** i **Diamenty (Gems)**, opisane jako waluta premium. Czy Diamenty to Magiczne Kryształy, i czy są płatne? ❓ (pytanie otwarte #6).

## 4. Kierunek artystyczny
✅ kanon · [Kierunek artystyczny](B%26C/Styl/Kierunek%20artystyczny.md) · [Instrukcja promptów — Glossy Ink](B%26C/Styl/Instrukcja%20prompt%C3%B3w%20%E2%80%94%20Glossy%20Ink.md)

Styl to hybryda **trzech estetyk** (D-002):
1. **Komiks i pop-art (Shakes & Fidget):** grube czarne obrysy 3–4 px (cel-shading), przerysowane proporcje, wygięta i asymetryczna architektura, subtelny wzór halftone (kropki rastrowe) w tłach i cieniach.
2. **Roblox voxel / low-poly:** żywa, mocno nasycona paleta; postacie, pety i otoczenie z kanciastych, blokowych brył.
3. **Pixel-art:** wszystkie ikony w interfejsie (przedmioty, waluty, loot, zakładki) w ostrym pixel-arcie, zamknięte w komiksowych ramkach.

**Interfejs:** płaski (flat design), czytelny na telefonach, asymetryczne ramki, lekko nachylone przyciski, komiksowe fonty i dymki („BAM!”, „POW!”).

**Zakazane:** fotorealizm, minimalistyczne korporacyjne ilustracje, generyczne sci-fi, niezwiązane estetyki fantasy, niespójne proporcje postaci, niezwiązane palety barw.

> **Zmiana z 13.11.2026 (D-027).** Instrukcja „Glossy Ink” zastąpiła dwa zapisy: pixel-art ikon (punkt 3) i słowa „płaski (flat design)” w opisie interfejsu. Reszta obowiązuje dalej: komiks/pop-art, voxel/low-poly, czytelność na telefonach, asymetryczne ramki, nachylone przyciski i komiksowe dymki (te trzy ostatnie czekają na pytanie otwarte #25). Wzmianki o pixel-artowych ikonach w dalszych sekcjach (ustawienie `Pixelated`, ikony walut w HUD) są sprzed tej decyzji.

### Instrukcja promptów „Glossy Ink” (D-027, obowiązuje od 13.11.2026)
[Instrukcja promptów — Glossy Ink](B%26C/Styl/Instrukcja%20prompt%C3%B3w%20%E2%80%94%20Glossy%20Ink.md)

Każdy prompt generujący grafikę składa się z czterech części kopiowanych z notatki bez zmian: stałego początku, zmiennego środka (opis konkretnego assetu), stałego końca i osobnego negative promptu. Do tego dochodzą żelazne zasady z instrukcji: zamknięte krawędzie, puste kontenery, okna ze statystykami i mapy izometryczne.

Generujemy w Higgsfield modelem **Nano Banana 2.1** (`nano_banana_2_1`) z key-artem ekranu ładowania jako referencją stylu (szablony: `.claude/skills/asset/references/prompt-templates.md`).

Dawny prefiks Style Lock (D-001, z nazwą gry-inspiracji) jest zastąpiony i zostaje w sejfie tylko jako historia: [Style Lock](B%26C/Styl/Style%20Lock.md).

### Przełożenie na Roblox 💡
`UIStroke` 3–4 px `#000000` jako obrys · `Rotation` od −2 do 2 na kartach i przyciskach · `ResampleMode = Pixelated` dla ikon pixel-art · halftone jako nakładka `ImageLabel` o niskiej widoczności.

## 5. Interfejs (UI)

| Ekran | Projekt | Implementacja w Roblox | Notatka |
|---|---|---|---|
| Ekran ładowania | ✅ kanon | ✅ gotowy (`ReplicatedFirst`) | [Ekran ładowania](B%26C/UI/Ekran%20%C5%82adowania.md) |
| HUD | ✅ kanon (specyfikacja) + wersja z Figmy ❓ | ✅ wersja z Figmy: panel gracza + 6 przycisków | [HUD](B%26C/UI/HUD.md) |
| Okno Karczmy | ❓ do decyzji | ⬜ nie rozpoczęte | [Okno Karczmy](B%26C/UI/Okno%20Karczmy.md) |
| Selektor bohatera | 💡 propozycja | 🟡 działa w Studio (ekran wyboru klasy ze sceną 3D; bez zapisu w DataStore) | [Selektor bohatera](B%26C/UI/Selektor%20bohatera.md) |
| Mapa teleportacji | 💡 propozycja (specyfikacja + prompty) | ⬜ nie rozpoczęta | [Mapa teleportacji](B%26C/UI/Mapa%20teleportacji.md) |
| Okno ekwipunku | 💡 propozycja (grafika od Game Directora) | 🟡 GUI + skrypt gotowe, grafiki czekają na upload | [Okno ekwipunku](B%26C/UI/Okno%20ekwipunku.md) |
| Menu główne | w roadmapie Fazy 1 | ⬜ nie rozpoczęte | — |

Projekty UI są w Figmie (plik `BbLd4jDnvxAmOWZN1hAZQJ`). Numery węzłów (node) podane są przy ekranach.

### 5.1 Ekran ładowania
**Projekt ✅:** przerysowani bohaterowie (Rycerz i Kot-Mag) biegnący na rozwidleniu dróg między krzywą Karczmą, świecącym Lochem i Zamkiem na wzgórzu. Na dole gruby, malarski pasek postępu. Logo z koroną i napisem „BLOCKY & CRYCKET”.
**Figma:** pasek postępu [node 2:2](https://www.figma.com/design/BbLd4jDnvxAmOWZN1hAZQJ?node-id=2-2) (źródło prawdy wyglądu paska), cały kadr 2752×1536 [node 2:75](https://www.figma.com/design/BbLd4jDnvxAmOWZN1hAZQJ?node-id=2-75).

**Implementacja:**
- `ReplicatedFirst.LoadingScreen` (ScreenGui-szablon, `IgnoreGuiInset = true`, `DisplayOrder = 100`) i `ReplicatedFirst.LoadingClient` (LocalScript).
- `ReplicatedFirst` **nie jest mapowany przez Rojo**, więc oba obiekty istnieją tylko w pliku `.rbxl`. Ich źródłem jest skrypt [`tools/studio/build_loading_screen.luau`](tools/studio/build_loading_screen.luau): usuwa stare wersje i buduje obie od nowa (uruchamiany przez Roblox Studio MCP albo z Command Bar w Studio).
- Pasek postępu jest odtworzony **natywnie** z elementów Roblox. Obrazem jest tylko tło (key-art).

```
LoadingScreen (ScreenGui)
├── Background        ImageLabel: key-art rbxassetid://129202798952612, ScaleType Crop
├── Vignette          Frame + UIGradient: przyciemnienie dolnych 30% ekranu
└── ProgressBar       Frame: 58% szerokości, proporcje 1600×300, przy dolnej krawędzi
    ├── Label (+Shadow)           „ŁADOWANIE PRZYGODY...” (LuckiestGuy)
    ├── StoneShadow, StoneFrame   kamienna rama z gradientem, nity Rivet1–4, wycięcia Slot1–6
    ├── Track                     drewniany tor z deskami Plank1–9
    │   └── Fill (CanvasGroup)    cyjanowe wypełnienie: ukośne paski, Highlight, Shade
    ├── Spark                     pikselowa iskra na końcu wypełnienia
    ├── GemL, GemR                złoto-ametystowe klejnoty po bokach
    ├── Percent (+Shadow)         procent na środku (LuckiestGuy)
    └── Tip (+Shadow)             tekst pod paskiem (Arcade)
```

**Zachowanie** (💡 wdrożone 11.11.2026, czeka na akceptację):
- Wyłącza domyślny ekran Robloxa, wstawia kopię `LoadingScreen` do `PlayerGui`, najpierw ładuje tło, potem **pierwszy widok gracza** (od 25.12.2026): nowy gracz — sala wyboru kota, wracający — HUD i kot jego rasy. Kto wchodzi, mówi zapis gracza, więc ekran czeka na jego wczytanie (najdłużej 60 s, po 4 s z napisem „Loading your save...”). Rzeczy własnej klasy z obecnej krainy dochodzą w tle (`src/client/DoczytywanieZasobow`, lista w `Shared.ZasobyGracza`), pozostałe, gdy się pokażą.
- Pasek napełnia się **co najmniej 3,5 s** (`MIN_DURATION`), nawet gdy wszystko jest już załadowane. Przy wolnym ładowaniu czeka na prawdziwy postęp. Rośnie nierówno: kilka losowych „przystanków” z płynnym przyspieszaniem i zwalnianiem.
- Przy 100%: pauza 0,6 s (`HOLD_AT_100`), ustawienie atrybutu gracza `LoadingDone = true` (sygnał dla HUD), wygaszenie w 0,6 s, usunięcie GUI.
- Tekst pod paskiem zmienia się co 2,6 s (`TIP_INTERVAL`) z płynnym przejściem. Pula 19 tekstów w 3 kategoriach: **WSKAZÓWKA** (tylko mechaniki z kanonu), **PLOTKA Z KARCZMY** i **CIEKAWOSTKA** (humor). Losowanie bez powtórek, dopóki pula się nie wyczerpie.
- Wszystkie ustawienia i teksty są na górze `LoadingClient` (`MIN_DURATION`, `TIP_INTERVAL`, `HOLD_AT_100`, `TIPS`).
- Grubość obrysów skaluje się do rozdzielczości (atrybut `BaseThickness` na `UIStroke`).

**Do zrobienia:** test na prawdziwym serwerze i telefonie. Font `Arcade` nie ma wielkiego „Ó”, więc wyświetla „WSKAZóWKA” (do rozważenia inny font).

### 5.2 HUD
**Specyfikacja ✅ kanon** (oryginalna dokumentacja):

| Obszar | Elementy |
|---|---|
| Lewa góra | okrągły awatar bohatera, Level, ukośne paski: HP (czerwony), Mana/Energia (niebieski), postęp EXP |
| Prawa góra | liczniki Złota i Magicznych Kryształów z pixel-artowymi ikonami |
| Krawędzie boczne | nachylone, komiksowe zakładki: Karczma (kufel), Pety (jajko), Tycoon (zamek), Arena (miecze), Ekwipunek (plecak) |
| Dół | hotbar umiejętności i wielki przycisk akcji/ataku |

> **❓ Konflikt z kanonem.** Figma ma 6 przycisków zamiast 5 zakładek: **Teleport, Equipment, Pets** (lewa kolumna) i **Quests, Shop, Guilds** (prawa), z angielskimi napisami. Wdrożona jest wersja z Figmy, na polecenie Game Directora. Kanon pozostaje bez zmian do decyzji (pytanie otwarte #5).

> **Układ z 25.11.2026 (propozycja w grze, polecenie Pawła):** sześć mniejszych przycisków po lewej w dwóch rzędach po 3 (Teleport, Equipment, Pets / Index, Shop, Guilds), questy w wysuwanej szufladzie po prawej, przycisk Pets otwiera okno petów. Szczegóły: `B&C/UI/HUD.md`, `B&C/UI/Okno petów (propozycja).md`; pytania otwarte 102 i 103.
>
> **Okna z 25.11.2026 (propozycje w grze, polecenie Pawła):** tablica ogłoszeń w miasteczku otwiera okno questów (od 29.11.2026 otwiera je E przy karczmarzu — pytanie 105) (dzienne i osiągnięcia; wybrane trafiają do szuflady HUD; od 16.12.2026, D-292, dzienne bez śledzenia, a zadanie do odebrania pokazuje czerwone „!” — wspólny mechanizm atrybutów `Wykrzyknik_<Nazwa>` w `src/client/Wykrzykniki.client.luau`; od 20.12.2026 „!” także na Skills, gdy Diamentów starcza na heks, i na questach, gdy jest cel do wzięcia (od 22.12.2026 przy każdym wolnym miejscu w szufladzie, nie tylko pustej); heksy STRENGTH w drzewku dają Magowi INT, a Zwiadowcy DEX — `SkillTreeData.CLASS_STATS`) — `src/server/Questy.server.luau`, `src/client/OknoQuestowClient.client.luau`, `B&C/UI/Tablica questów (propozycja).md`; mistrz gier ma planszę 3D na stole z własną kamerą — `src/client/MistrzGier3DClient.client.luau`; od 17.12.2026 pozycja pionka (`MistrzPole`, `MistrzPlansza`) wraca po ponownym wejściu — pakiet „mistrz” w profilu stanu gracza, `src/server/MistrzGierZapis.server.luau`; od 25.12.2026 także czas następnego rzutu (atrybut `MistrzDarmowy`, czas = `os.time()`), więc ponowne wejście nie daje nowego darmowego rzutu; od 27.12.2026 (D-361) rzut jest tylko darmowy, co 15 minut (komunikat „FREE ROLL IS READY!”: `src/client/Wykrzykniki.client.luau`), a nagrody rosną z poziomem gracza; kowal ma zakładki ITEMS / INGREDIENTS; w drzewku zakładka FORTRESS jest wyłączona (`SkillTreeData.HiddenTabs`). Pytania otwarte 98, 99, 105.
>
> **Uwagi graczy z 1.01.2027 (w Studio od 2.01.2027, czekają na publikację):** kody z filmów (`src/server/KodyGry.luau`, lista kodów w magazynie danych poza repozytorium, dodaje je `tools/kody_gry.py`; kod wpisany w poradniku wypłaca się po jego końcu; pierwszych 100 osób ma numer nad nickiem), CLAIM ALL w questach, czas do darmowego rzutu nad mistrzem gier, opisy petów przy jajku (`src/server/OpisPetow.luau`, `src/client/OpisPetaJajka.luau`), głośność tylko w opcjach, koniec gotowych przedmiotów z potworów (D-380).
>
> **Wiadomości i szyldy z 23.12.2026 (polecenia Pawła):** krótkie wiadomości całej gry (pigułka, baner, karta znaleziska) rysuje jeden moduł `src/client/CandyKomunikaty.luau`; nad domkami miasteczka świecą szyldy z `src/client/SzyldyMiastaClient.client.luau`. W kuźni szanse rosną z liczbą składników, a litość na Legendary widać jako pasek (D-327). Notatka: `B&C/UI/Wiadomości i szyldy Candy (propozycja).md`.

> **Event świąteczny 24.12.2026 – 7.01.2027 (D-335, polecenie Karola):** w miasteczku i krainach pada śnieg (w arenach rzadszy, pod dachem wcale), na placu stoi choinka z prezentami, a mieszkańcy mają czapki Mikołaja. Daty, miejsca i gęstość śniegu: `src/shared/Swieta.luau` (`WLACZONE = false` wyłącza wszystko od ręki), modele: `src/client/SwietaModele.luau` (czapka to siatka z `swiat/postacie/czapka_mikolaja.py`, wzór w `ReplicatedStorage/SwietaCzapka`), logika: `src/client/SwietaClient.client.luau`. Działa tylko u klienta, nie zmienia ekonomii ani `Lighting` i sam się kończy. Próba w Play: `tools/proba_swieta.py`.

> **Sklep premium z 24.12.2026 (D-332 – D-336, polecenie Pawła):** okno SHOP ma duże karty na przewijanej liście — STARCANDY EGG (sześć petów, jawne szanse, x1 / x5 / x10), legendarny set dla każdej klasy z podglądem statystyk części i rasa Demigod (+6%). Działa w Studio na próbnych zakupach; jajko, Demigod i trzy sety mają produkty z ikonami w Roblox i od 26.12.2026 są w sprzedaży (`tools/produkty_roblox.py`, `tools/ikony_produktow.py`). Modele 3D trzech setów (LIONHEART, KITSUNE, PRISM ARCHMAGE) są w Studio (`swiat/postacie/set_lionheart.py`, `set_kitsune.py`, `set_prism.py`; wgrywanie: `set_premium_roblox.py`). Pety z jajka mają własne siatki z Blendera (`swiat/pety_proba/pety_siatki.py`), a zakup x1 gra scenkę wyklucia (`src/client/ScenaJajkaPremium.luau`). Kod: `src/client/SklepPremium.luau`, `src/server/SklepRobux.server.luau`, dane `src/shared/SklepRobuxDane.luau`.

> **Okno opcji z 20.12.2026 (D-312, D-313, polecenie Pawła):** w prawym górnym rogu HUD przycisk z zębatką otwiera okno OPTIONS — zakładka SETTINGS (suwaki Music i Sounds, auto-sprzedaż wykutych przedmiotów poniżej wybranej rzadkości) i CHANGELOG (lista zmian z `src/shared/Changelog.luau`; okno otwiera się samo po wejściu, gdy jest nowy wpis). W sklepie za Robuxy przycisk CODES z kartą na kod (lista kodów na razie pusta). Kod: `src/client/OknoOpcjiClient.client.luau`, `src/client/AutoSprzedaz.luau`, `src/server/Opcje.server.luau`, `src/shared/OpcjeDane.luau`; zapis w profilu gracza (pakiet „opcje”). Opis: `B&C/UI/Okno opcji, changelog i kody (propozycja).md`.

**Wdrożona wersja z Figmy** (layout [node 9:1571](https://www.figma.com/design/BbLd4jDnvxAmOWZN1hAZQJ?node-id=9-1571), panel gracza [14:145](https://www.figma.com/design/BbLd4jDnvxAmOWZN1hAZQJ?node-id=14-145), przyciski [9:1570](https://www.figma.com/design/BbLd4jDnvxAmOWZN1hAZQJ?node-id=9-1570)):
- **ScreenGui `HUD`:** na starcie `Enabled = false`. `ResetOnSpawn = false`, `IgnoreGuiInset = false` i `ScreenInsets = CoreUISafeInsets`, więc nie wchodzi pod pasek Robloxa ani pod notch. `DisplayOrder = 10`.
- **Panel gracza (lewa góra):** x 40, y 30 przy 1920×1080, rozmiar 470×212 px (19,6% wysokości ekranu).
  - `FrameArt`: ramka portretu (PNG).
  - `PortraitSlot`: puste miejsce na awatar.
  - `XPBar` + `XPFill`: zielony pasek XP, ukryty przy 0.
  - `Level`: złota cyfra poziomu.
  - Pigułki **Złota** i **Diamentów** z ikonami. Liczby mają separator tysięcy („125 430”). Decyzja D-252 (Paweł, 7.12.2026): duże liczby w całej grze mają dostać skrót literowy (K, M i dalej) — wspólna funkcja `src/shared/Liczby.luau` jest od 9.12.2026 (próg tymczasowy 10 000, pytanie 190), okna przejdą na nią przy przebudowie pod Candy Sky; nowy HUD w stylu Candy Sky (D-249) jest w grze od 9.12.2026: builder `tools/hud_candy_build_gui.py`, pasek doświadczenia w `HUD.XPPanel` na dole ekranu, głowa rasy w ramce (`RacePortraits.Glowa`), liczniki przez `Shared.Liczby`, szuflada questów z paskami postępu. Kroje pisma UI: Luckiest Guy + Fredoka (D-254); ustalenia nowego okna ekwipunku: D-255.
- **Przyciski:**
  - Rozmiar 150 px przy 1080p. Figma ma 128 px; przyciski zostały powiększone na prośbę Game Directora.
  - Odstęp 21 px, 40 px od boku, dół kolumny 160 px od dolnej krawędzi.
  - Limity rozmiaru: min 66 px, max 175 px.
  - Na telefonie (dotyk bez klawiatury) kolumny są wyśrodkowane na 55% wysokości, nad joystickiem i przyciskiem skoku.
- **Animacje:**
  - Panel zjeżdża z góry (Back, 0,5 s).
  - Przyciski wjeżdżają z boków (Back, 0,45 s, kolejno co 0,08 s, z fade-in).
  - Hover powiększa przycisk do 1,08 (tylko przy myszy), wciśnięcie zmniejsza do 0,92.
  - Liczniki walut „odliczają” do nowej wartości (0,5 s) z krótkim „pop”, a pasek XP płynnie się wypełnia (0,4 s).
- **Pliki:** [`src/gui/HUD.model.json`](src/gui/HUD.model.json), [`src/client/HUDClient.client.luau`](src/client/HUDClient.client.luau), [`src/server/PlayerStatsDefaults.server.luau`](src/server/PlayerStatsDefaults.server.luau).

**Jeszcze nie ma:** pasków HP i Many/Energii (są w kanonie, nie ma ich w Figmie), portretu bohatera (ViewportFrame), okien otwieranych przyciskami i prawdziwego źródła danych (moduł statystyk / DataStore). Nie było też testu na telefonie ani ręcznego testu hovera.

### 5.3 Okno Karczmy ❓
Dokumentacja twierdzi, że struktura UI Karczmy jest już zaprojektowana, ale nie ma jej w plikach. Gdzie jest, to pytanie otwarte #2. Proponowana hierarchia z wcześniejszej specyfikacji (💡):
```
TavernQuestGui (ScreenGui)
└── MainBoardFrame (UIStroke 4px #000, UICorner)
    ├── HalftoneOverlay (ImageLabel)
    ├── InnkeeperSection: InnkeeperViewport (ViewportFrame), DialogueBubble
    ├── QuestCards (UIListLayout poziomo): QuestCard_Easy (−2°), QuestCard_Medium (1°), QuestCard_Boss (2°)
    └── BottomBar: EnergyBar (ukośny), MugButton (napitek odnawia Energię), StartQuestButton („START QUEST!”)
```

### 5.4 Selektor bohatera 💡
Nie ma go w kanonie (propozycja Pawła z 16.11.2026). Po ekranie ładowania gracz wybiera klasę (Wojownik, Zwiadowca, Mag): trzy modele 3D stoją na kole na podeście w jasnej sali z klocków (od 10.12.2026, D-266: `swiat/wybor_klasy_jasna/generuj.py` → `Workspace/WyborKlasy`; stara nocna sala: `swiat/wybor_klasy`), strzałki obracają koło, po lewej karta statystyk, na dole PLAY. Od 31.12.2026 w Studio (D-371, jeszcze bez publikacji) klasa i rasa są na jednym ekranie „CHOOSE YOUR HERO” z jednym PLAY. Okna w stylu Candy Sky z makiet 13 i 14 (`tools/wybor_candy_gui.py`). Na czas ekranu gracz ma u siebie dzienny nastrój sali, a inne okna są schowane; po PLAY serwer ustawia atrybut `Class` i pokazuje się HUD. Kod: `ClassSelectClient`, `ClassSelect.server`, `ClassData`; wdrożenie: `tools/studio/deploy_classselect.py`. Wybór jest zapisywany w stanie gracza, a serwer przyjmuje go tylko raz (D-081; wyjątek: kupiona rasa premium).

### 5.5 Mapa teleportacji 💡
Przycisk Teleport w HUD otwiera okno z mapą miasteczka 2D (16:9) w drewniano-złotej ramce z X w prawym górnym rogu. Nad budynkami są piny lokacji (`ImageButton` pozycjonowane w Scale względem mapy), a kliknięcie pinu teleportuje gracza przez RemoteEvent. Napisy i stany pinów (hover, blokada) są natywne. Prompty Higgsfield na mapę i piny są w notatce.

### 5.6 Okno ekwipunku 💡
Przycisk Equipment w HUD otwiera okno ekwipunku. Od 9.12.2026 okno jest w stylu Candy Sky według makiety `assets/makiety/candy-sky/02_ekwipunek.jpg`: tło (rama, baner, karty, panel statystyk) to obraz w 4 kaflach wygenerowany według makiety, a na nim żywe sloty z sylwetkami, portret, poziom, sześć statystyk, plecak 6 × 3 ze stronami i cztery kolorowe zakładki boczne. Części wycina `tools/eq_candy_okno.py` (wymiary w `assets/processed/CandyEq/eq_okno.json`), GUI generuje `tools/eq_candy_build_gui.py`, logika: `EquipmentPanelClient` i `EkwipunekStan`. Od 9.12.2026 także karta przedmiotu (`PodpowiedzPrzedmiotu`, makieta 03 wersja B: nagłówek w kolorze rzadkości, skróty statystyk, liczby ze skrótem, zaklęcie z opisem, bez wymaganego poziomu; od 11.12.2026 cieńsza rama w osobnej skali, oceny F–SSS i prawdziwy przedział obrażeń wykutej broni oraz podpis „Stats roll on every forge” — D-269: kuźnia losuje statystyki dodatkowe, oceny i rozrzut ciosu, ocena obrażeń mnoży cios broni w silniku walki przez `mnoznik_broni` i `bron.rozrzut`) i menu kołowe ekwipunku (`MenuKolowe` ze stylem `candy`, makieta 04: SELL z rybką i CANCEL) są złożone z części wygenerowanych według makiet (`tools/karta_candy_czesci.py`, wymiary w `assets/processed/CandyKarta/karta.json`, numery w `Shared.CandyKit`). Od 9.12.2026 okno drzewka skilli (`SkillTreeClient`) też jest w stylu Candy Sky według makiet 05–07 i D-256: części z `tools/drzewko_candy_czesci.py` (wymiary w `assets/processed/CandyDrzewko/drzewko.json`, numery w `Shared.CandyKit.Drzewko`), białe kafle z kolorem gałęzi po zakupie, karta Candy jako podpowiedź, Diamenty lecą z licznika w oknie przy przytrzymaniu heksa. Od 9.12.2026 okno Index (`OknoIndeksuClient`, makiety 08–09) i sklep za Robuxy (`SklepRobuxClient`, makieta 11; od 18.12.2026 prawdziwe Game Passy i paczki Diamentów zamiast atrap) też są w stylu Candy Sky: wspólna rama `src/client/CandyRama.luau`, części z `tools/indeks_sklep_candy_czesci.py` (wymiary w `assets/processed/CandyOkna/okna.json`, numery w `Shared.CandyKit.Okna`). Od 9.12.2026 kuźnia (`OknoKuzniClient`, FORGE), ulepszanie ocen (`OknoUlepszania`, oś F–SSS), koło ocen (`KoloOcen`) i enchanter (`OknoEnchanteraClient` z okienkami REAL ODDS i SPELLS) są w stylu Candy Sky według makiet 21–24, 30–31: części z `tools/kuznia_enchanter_candy_czesci.py` i `tools/kuznia_candy_czesci2.py` (wymiary w `assets/processed/CandyKuznia/`, numery w `Shared.CandyKit.Kuznia`, w tym litery ocen `Ocena` i monety poziomów `Tier`), podgląd złożenia `tools/kuznia_enchanter_candy_podglad.py`. Od 10.12.2026 podpowiedzi E (`PodpowiedziEClient`, makieta 27), nakładka mistrza gier (`MistrzGier3DClient`, makieta 26) i etykiety teleportu (`TeleportEtykietyClient`, makieta 12 — osobna nakładka nad teleportem Karola, jego pakiet bez zmian) też są w stylu Candy Sky: części z `tools/male_candy_czesci.py` (`assets/processed/CandyMale/`, numery w `Shared.CandyKit.Male`), składa je moduł `src/client/CandyMale.luau` — pigułki i dymek z kawałków ImageRect zamiast `ScaleType.Slice` (Slice ucinał dół niskich pigułek), kolor pigułki zmienia `CandyMale.ustawKolor`; podgląd `tools/male_candy_podglad.py`.

Sprzedaż za Rybki (D-277, 15.12.2026): przycisk MULTI SELL pod plecakiem włącza zaznaczanie (czerwony X, suma Rybek, SELL / CONFIRM / CANCEL), a po sprzedaży Rybki lecą do licznika w oknie; prawy przycisk na przedmiocie daje SELL z ceną dla jednej sztuki. Sprzedają się egzemplarze kuźni i biżuteria, cenę (cennik B) i blokady liczą serwery `swiat/kuznia` i `swiat/bizuteria` (akcja `sprzedaj`), Rybki dopisuje stan gracza. Kod okna: `src/client/SprzedazEQ.luau`.

## 6. Architektura techniczna

### 6.1 Struktura repozytorium
```
Blocky&Crycket/
├── B&C/                       Sejf Obsidian: mózg projektu, źródło prawdy
│   ├── 00 Start.md            strona startowa sejfu
│   ├── Jak prowadzimy sejf.md zasady sejfu
│   ├── Gra/ Postacie/ Styl/ UI/ Technika/ Produkcja/
│   ├── Badania/               rozeznanie rynku, mechanik i narzędzi (propozycje ze źródłami)
│   ├── Wytwórnia/             💡 Wytwórnia pomysłów (D-115): zasady hitu Roblox, karta oceny pomysłu, radar trendów, lekcje z prototypów, notatka na każdą grę i pomysł (`Pomysły/`)
│   ├── Marketing/             💡 studio marketingowe (od 1.12.2026): plan, formaty klipów, obsada wirtualnych streamerów, wyniki; jawne konto klipów D-126 ✅
│   ├── Szablony/              szablony notatek i decyzji
│   ├── Źródła/                oryginalna dokumentacja (tylko do odczytu)
│   └── .obsidian/             ustawienia Obsidiana
├── src/                       kod gry synchronizowany przez Rojo
│   ├── server/                → ServerScriptService.Server
│   ├── client/                → StarterPlayer.StarterPlayerScripts.Client
│   ├── shared/                → ReplicatedStorage.Shared
│   └── gui/                   → StarterGui (*.model.json)
├── panel/                     💡 Panel zespołu: okno na sejf, raporty, podgląd 3D, agent (Python, port 8787)
│   ├── serwer.py  bc/  static/   serwer bez zależności, moduły, interfejs
│   ├── narzedzia/             CLI dla agentów: raport.py, migawka.py
│   ├── static/v2.html, v2/    💡 Panel v2 (od 11.12.2026 bez rozwoju — głównym panelem znów `/`, Karol: „przywracamy stary dashboard”): nowy jeden ekran — pięć pokojów z lotem kamery (D-217, D-220), neon z animacjami 3D i przewodnik głosowy ElevenLabs (D-223; od 8.12 wyłączony — za drogi, D-253), opis w panel/README.md
│   └── dane/                  wspólne dane panelu: raporty, komentarze, migawki (plik na wpis)
├── swiat/                     💡 mapy z klocków: generator → czesci.json → Blender / Studio / panel
│   ├── demo_lesna_baza/       demo „Leśna baza startowa” (generuj.py, czesci.json, .blend, podglad/)
│   ├── test_walki_roblox/     💡 prototyp walki v1 w Studio (Workspace/TestWalki): Rycerz kontra Zbir, 8–10 s
│   ├── test_walki2/           💡 prototyp walki w Studio (Workspace/TestWalki2): nowe modele, umiejętności i efekty; od 17.11 silnik v3, ekran pod dziennik v3 i pomijanie walk — wdrożone w Studio; od 22.12 nowe efekty umiejętności, pasywek i stanów, każdy potwór ma własne umiejętności z wyglądu (`ScenkiWalki.luau`)
│   ├── biom_las/  las_potwory/  💡 pierwszy las i jego potwory (do 26.11.2026 Workspace/BiomLas i Workspace/LasPotwory; usunięte z miejsca, D-159) i plan lasu jako pasa (biom_las/pas/)
│   ├── las_pas/  las_pas_gra/   💡 las jako wąski pas: mapa (Workspace/LasPas) i skrypty gry (Workspace/LasPasGra); od 11.12.2026 las, Bagno i Dżungla w stylu Candy Sky (`swiat/biomy/styl_candy.py` na kodzie podglądu Pawła `swiat/las_jasny`, kolory krain z referencji `assets/refs/swiat-jasny/` w `styl_candy.json`; bez ciemnych ramek obrysu — `ObrysKlockowClient` usunięty)
│   ├── bagno_pas/  biomy/       💡 mapa Bagna jako odcinka pasa (zbudowana w Studio 17.11: Workspace/BagnoPas) i zarys biomów 2–8 — do akceptacji
│   ├── dzwiek_gra/              💡 katalog dźwięków i muzyka stref (Workspace/DzwiekGra); własne utwory miasteczka i sześciu krain; wersje świąteczne z dzwonkami wyłączone od 26.12 (Karol: przytłaczające); osobna muzyka zwykłej walki i walki ze Strażnikiem od wersji 2424 (27.12)
│   ├── trening_proba/           🗃️ Training Center — ODŁOŻONE 30.11.2026 (D-192, sesja główna: trening wypada z gry, „szuflada na inną grę”); pakiet zostaje w repo, nie jest wdrażany ani sprawdzany w regresji; kod stanowisk AFK leży w `szuflada/trening_afk/` (poza Rojo)
│   ├── stan_gracza/             💡 jeden właściciel stanu gracza: łup i awans po walce, bohater z klasy i poziomu, pety i wydatki (Workspace/StanGracza); od 5.12 nowa gra i przywrócenie zapisu dla panelu admina (Sygnaly/ZapisAdmina, do 3 kopii)
│   ├── panel_admina/            💡 panel admina (5.12.2026): przycisk ADM tylko dla adminów (decyduje serwer), przymierzalnia każdej broni, tarczy i zbroi na kocie bez zmiany zapisu, nowa gra i przywrócenie zapisu (Workspace/PanelAdmina); od 24.12.2026 w Studio także testy gry: walki, animacje, sceny, okna, dane; od 25.12.2026 `tools/publikacja_bc.py --wydanie` zdejmuje go na czas wydania (zostawia go `--z-panelem-admina`)
│   ├── bagno_pas_gra/           💡 Bagno jako drugi biom na kodzie lasu-pasa: pięć gatunków, Strażnik Topieli (Workspace/BagnoPasGra)
│   ├── dzungla_pas/  dzungla_pas_gra/  💡 Dżungla jako trzeci biom: mapa (Workspace/DzunglaPas) i skrypty gry (Workspace/DzunglaPasGra), pięć gatunków, strażnik Wąż Stu Lian
│   ├── areny_walki/             💡 areny walki zależne od biomu (D-095): las, Bagno, Dżungla, Pustynia, Góry (propozycja), plac ćwiczeń (Workspace/ArenyWalki)
│   ├── pety_proba/              💡 jajka i pety na próbę: zakup przy nowych jajkach ze scenką (stare inkubatory usunięte 26.11, D-160), sprzedaż petów (D-161), wyklucie, pet przy graczu, zagroda, pety z żywiołami (D-101) (Workspace/PetyProba); od 15.12.2026 wszystkie 15 petów w stylu Candy Sky z efektami `EfektyPetow` (propozycja; skill `animacje-i-efekty`)
│   ├── jajka_candy/             💡 jajka Lasu, Bagna, Dżungli, Pustyni i Gór (Peak Egg od 21.12.2026, czapa śniegu `Cap`) w stylu Candy Sky i nowa scenka wyklucia (od 15.12.2026 w Studio na miejscach starych; scenka: `src/client/WyklucieCandy.luau`, ×2 i ×3 na osobnych podestach, popis peta D-284; od 21.12.2026 własne efekty otwierania każdej krainy — `MOTYWY` w tym module, propozycja w notatce „Efekty otwierania jajek krain”; od 22.12.2026 duże sceny krain z brył w `src/client/WyklucieSceny.luau`, podgląd `podglad_scen.py`, testy `testy/test_scen.py`; opis: `swiat/jajka_candy/PROJEKT.md`)
│   ├── gory_potwory/            💡 szkice potworów Gór w Blenderze (od 20.12.2026: Kamienny Pasterz przyjęty jako wzór stylu — D-314 — z własnym językiem brył w `granit.py`; cztery potwory przyjęte — D-315: Bellhorn Ram, Cragtooth Marmot, Windcairn (21.12 wymieniony na orła Galewing Eagle — D-316, D-317), Rimebeard Yeti — z klipami w `klipy/` i filmami w `podglad/klipy_<id>.mp4`; koncept krainy: `B&C/Gra/Góry — plan krainy (propozycja).md`, D-311); nic w Studio Od 21.12.2026: klipy Kamiennego Pasterza i droga do Studio w `do_gry/` (pięć modeli wgranych, rigi i klipy w `ReplicatedStorage/GoryPotwory`, pokaz na szkicu pasa). Efekty umiejętności (`EfektyGor.luau`) i próbne walki w Studio (`wdroz.py walka`, przycisk „Fight” w Play). 21.12: umiejętności w wersji 2 (fala dzwonu, owca z powaleniem, wiatr z latarni, gwizd z echem, nora przy uniku, sople z ziemi); Windcairn do wymiany (D-316), szkic zastępcy `orzel_wichroskrzydly.py`. 21.12 wieczór: Bell Toll Pasterza w wersji 3 (grzebienie dźwięku) i nowy model kamiennej owcy (39 brył).
│   ├── gory_pas/                💡 szkic 2 pasa mapy Gór (21.12.2026): generator, `czesci.json` (5716 części, 7 stref, kolory pod światło gry), plansze w `podglad/`; od 23.12.2026 krótka mapa (3415 części) i tło w Studio jako `Workspace/GoryPas` i `GoryPasTlo` za bramą Pustyni (D-328); wygląd czeka na ocenę (Pytania otwarte #264)
│   ├── gory_pas_gra/            💡 Góry jako piąta kraina na kodzie lasu-pasa (Workspace/GoryPasGra, od 23.12.2026): pięć gatunków, Strażnik Kamienny Pasterz, poziomy 65–85; w Studio, nieopublikowane
│   ├── lodowiec_potwory/        ✅ piątka przeciwników Lodowca (D-322): modele, klipy, efekty `do_gry/EfektyLodowca.luau`, robocze liczby i test; tylko pliki, budowa po otwarciu Gór
│   ├── lodowiec_pety/           💡 efekty i dane petów Lodowca, trzymane obok gry (22.12.2026); `zloz.py --wpisz` dopiero przy budowie
│   ├── lodowiec_pas/            💡 szkic układu pasa Lodowca (22.12.2026): `szkic.py` i plansze w `podglad/`; to nie jest mapa do gry (Pytania otwarte #276)
│   ├── kowal_proba/             💡 Kowal na próbę (D-102): kuźnia w bazarze, przedmioty z łupu, rozbiórka na materiały, ulepszenia (Workspace/KowalProba) — od 14.12.2026 zestaw startowy pusty (start bez przedmiotów)
│   ├── kuznia/                  📝 Kuźnia i enchanter (D-214, zatwierdzona 1.12): plan i liczby (`ustawienia.json`) — składniki z potworów, wykuwanie z bębnem rzadkości, enchanter; kod w budowie, sklepy do wygaszenia · etap 1 wdrożony 1.12.2026: składniki z potworów, logika z lustrem w Pythonie, serwer `Kuznia` (stan / szanse / wykuj / zaloz / zdejmij); bez okna, enchantera i scenek · od 15.12.2026 (D-283) składniki nie dają szczęścia: rzadkość ze stałych szans (63,5/25/8,5/2,5/0,5 %, podnosi je tylko drzewko), najlepszy składnik wsadu wskazuje przedmiot w puli swojej krainy, więcej sztuk daje szansę na następny, poziom gracza to górna granica; okno pokazuje „LIKELY: …” i „UNIQUE 0.5%” (`B&C/Gra/Kuźnia — składnik wybiera przedmiot (D-283).md`, symulacja `symulacja_d283.py`) · od 16.12.2026 przy WEAPONS u postaci z tarczą dwa wiersze „50% broń / 50% tarcza” (`szanse` → `podglady`), pigułki szans co najmniej 14 pt na telefonie, nazwy przedmiotów i składników po angielsku (`nazwa_en`, polskie tylko w danych) · od 16.12.2026 (D-285) sety Rare — jeden na klasę w krainie (`swiat/postacie/rzadkie_sety.py`), rzut Rare trafia w nie (bez Rare albo za niski poziom: zwykła drabina, egzemplarz Rare); zbroje Bagna i Dżungli mają poziomy setów broni (11/13/15/18, 21/23/25/28); koło ocen F 95 … SS 12 % · od 16.12.2026 (D-291) najwyżej 99 sztuk jednego składnika: nadmiar z walki przepada, karta wyniku walki pokazuje „BAG FULL”, seria auto-walki omija pełny gatunek
│   ├── bohater_swiat/           💡 Bohater klasy jako postać gracza w świecie (pytanie 63): model bohatera w stroju zamiast awatara, bieg, skok (Workspace/BohaterSwiat)
│   ├── stroje_proba/            💡 ubieranie postaci (D-071): strój w walce (Workspace/StrojeProba; przymierzalnia usunięta 26.11 razem ze starą wioską)
│   ├── wskazowki_gry/           💡 dawny pasek GOAL i znaczniki celu dla nowego gracza — **od 17.12.2026 poza grą** (Karol: „Wywal zupełnie te GOALE”; poza listą wydania, kontener zdjęty ze Studio, źródła zostają)
│   ├── poradnik/                💡 poradnik v2 według przebiegu Karola z 14.12.2026 (król → slime → kowal i ulepszenie → mag i biżuteria → jajko → zagroda → drzewko → karczmarz → mistrz gier; między celami przeniesienie zamiast chodzenia, pierwsza broń z pierwszego wykucia): od 15.12.2026 (D-280) do wydania dla każdego nowego gracza: wpis w profilu (ukończony / pominięty), SKIP TUTORIAL, ponowne wejście w połowie, kuźnia przez sygnał `Kuznia/Sygnaly/Poradnik` (Workspace/Poradnik, na liście `tools/publikacja_bc.json`); od 17.12.2026 nad celem żółty „!” zamiast strzałki, slime z migającą obwódką, krok petów z kursorem w oknie petów zamiast planszy kart; za darmo przez „bon” stanu gracza; od 23.12.2026 (D-330) po samouczku gracz zaczyna od 0 Rybek, 0 Diamentów i questów bez postępu; od 31.12.2026 w Studio (D-371) gracz staje 16 studów przed królem, a scenę klucza można pominąć od razu; próba startu i skracania animacji `testy/proba_startu.py`; próba telefonu `testy/proba_telefon.py`; notatka `B&C/Gra/Poradnik v2 — przebieg Karola z 14.12 (propozycja).md`. **Od 2.01.2027 w Studio wersja 3, nieopublikowana, czeka na ocenę Karola:** pięć kroków (walka, broń, druga walka, jajko i pet, umiejętność), kot sam biegnie za królem (`zrodla/Prowadzenie.luau`) zamiast przenoszenia, przelot przez miasto na końcu; notatka `B&C/Gra/Poradnik v3 — film i prowadzenie za rękę (propozycja).md`
│   ├── przejscie_gry/           raport z przejścia gry okiem nowego gracza i próba dymna całej drogi; symulator przejścia (odświeżony 27.11.2026) i balans D-165 w `BALANS_2711.md`; od 10.12.2026 model długości gry `balans_v5.py` i `dlugosc_z_plikow.py` (liczy na plikach gry: krzywa, bohater, katalog broni, oceny kuźni; 11.12 etap 2 — broń ×5, połowa przyrostu z samego poziomu)
│   ├── miasteczko_bazar/  miasteczko_bazar_gra/  💡 miasteczko jako ciasny bazar: mapa (Workspace/MiasteczkoBazar) i skrypty gry (Workspace/MiasteczkoBazarGra); od 26.11.2026 tu stoi punkt startu gry (D-159); od 27.11.2026 większy Training Center ze sklepem treningu u trenera (D-163, D-164); od 29.11.2026 (propozycja D-178) stanowiska AFK na otwartym placu treningowym, wyższe budynki, duży portal krain z wciąganiem w wir, questy u karczmarza (tablica na placu tylko z rankingiem), większa zagroda petów; od 9.12.2026 styl jasnej sali (propozycja D-262): `styl_jasny.json`/`styl_jasny.py` (całe miasteczko w gładkich kolorach sali, bez tekstur), `kontur_jasny.py` (kontur 6B4220), `zapory.py` (żywopłoty przy niewidzialnych ścianach), `bruk_jasny.py` i `kamien_jasny.py` (kafle bruku i kamieni), `choragwie.py` (chorągwie z łapką), `dalekie_miasto.py` (tło: gładkie zielone pagórki i okrągłe drzewa, 10.12.2026), `rekwizyty_jasne.py` (donice, rabaty, ławki, worki i drogowskaz z makiety Pawła oraz zestawy przy ścianach z siatki wolnych pól, 10.12.2026), `wnetrza_candy.py` (wnętrza kuźni i sklepu maga z rekwizytów scenek Pawła `kucie_candy` i `enchant_candy`, 11.12.2026)
│   ├── teleport_chmury/       💡 przejście przez chmury zamiast okna mapy (Workspace/TeleportChmury)
│   ├── bonk/                  💡 BONK (D-112): osobna, samowystarczalna prosta gra z naszych zasobów — bijesz potwory, odlatują; pałki, jajka i pety, Strażnicy, trzy krainy; do 26.11.2026 wejście bramą przy starcie obecnej gry (Workspace/BonkGra; usunięte z miejsca B&C, D-159), grafiki do sklepu w `grafika/`, kroki publikacji w README
│   ├── pet_arena/             💡 Pet Arena (D-118): samowystarczalna gra we własnym miejscu Roblox — wrzucasz peta do dołu-areny, bitka o złoty środek, jajka i kolekcja, boss; kontener Workspace/PetArenaGra (BONK porzucony 20.11, D-117)
│   ├── ewolucja/              💡 Monster Evolution (D-129): próbka gry o ewolucji potwora — jesz, rośniesz po drabinie ośmiu form do Olbrzyma, zdobyte formy zarabiają w legowisku; kontener Workspace/EwolucjaGra; etapy 1–3 i przeróbka na smoka (osiem stadiów z generatora klocków), wersja prywatna (22.11.2026)
│   ├── armia/                 💡 Kocia armia (D-357, D-359), gra Karola: 100 poziomów, 72 koty, 42 bronie, rajdy i MEGA BOSS, zakupy za Robuxy; cała gra w Luau (`gra/`), modele opisane kodem (`modele/`), wdrażanie do Studio (`narzedzia/wdroz.py`), testy i bot (`testy/`), stary pokaz w przeglądarce (`pokaz/`); działa w osobnym miejscu Roblox „Unbox a Cat Army!” w grupie studia, otwartym dla graczy 16+ od 29.12.2026 (wersja 234, okna w stylu „Karton”)
│   │                          (Blocky Paws, gra Pawła i Karola w stylu Path of Exile, ma osobne repozytorium `przeczkowskyy/RobloxPOE`; opis: `B&C/Wytwórnia/Pomysły/Blocky Paws.md`)
│   └── postacie/              💡 postacie, pety i ekwipunek z kodu: Blender (siatki, animacje) i postacie z klocków w Studio; od 18.11 modele ras z rzutów Pawła (D-104, `RASY.md`) i ich wystawa w Studio (`swiat/rasy_proba/`, `Workspace/RasyProba`)
│                              (29.11: pety Dżungli, Lasu i Bagna z podglądów Pawła — `przebudowa_pawla.py` + `przebudowa_dane/*.json`, eksport `tools/pety_przebudowa_eksport.py`; klip „popis” i efekty rzadkich petów — propozycje D-177, D-179, D-180)
├── tools/walka/               💡 silnik walki w Pythonie (od 17.11 wersja 3: mana, statusy, blok, pasywki): symulacja, testy, tabela balansu, model tempa, kalkulator progresji (`progresja.py`, wyniki `BALANS_1711.md`), zgodność z Luau
├── tools/ekran_zaciemnienie.py  czarne okno na wszystkie monitory na czas nocnej pracy w Studio (uśpiony ekran zatrzymuje rysowanie)
├── tools/studio/              skrypty Luau uruchamiane w Studio (rzeczy spoza Rojo)
├── tools/studio_mcp.py        klient MCP Roblox Studio z terminala (bez zależności)
├── tools/studio_buduj.py      buduje w Studio scenę z czesci.json (jeden kontener, do cofnięcia)
├── tools/blender/klocki.py    czesci.json ↔ scena Blendera, rendery podglądu
├── tools/sejf_lint.py         kontrola sejfu: linki, statusy, sekrety
├── tools/*.py                 narzędzia pipeline'u assetów (obróbka, upload, manifest)
├── assets/                    pipeline assetów: manifest.json, refs/, processed/, raw/ (poza Git); audio/ — 💡 muzyka i dźwięki z generatora (manifest_audio.json)
├── docs/                      instrukcja pipeline'u i wcześniejsze prompty (HUD, pasek ładowania)
├── .claude/skills/            skille Claude Code (figma-to-roblox, asset, panel, skille Roblox; od 20.11 `krytyczne-myslenie` — prawo agenta do sprzeciwu, D-114 — i 28 metod myślenia `thinking-*`)
├── .mcp.json                  serwery MCP: Higgsfield (pipeline assetów) i Roblox Studio
├── requirements.txt           zależności Pythona pipeline'u
├── dashboard/                 ARCHIWUM: porzucona aplikacja „AI Development Studio”
├── Blocky&Crycket.rbxl        plik miejsca Roblox (binarny)
├── default.project.json       konfiguracja Rojo
├── CLAUDE.md                  instrukcje dla Claude Code
├── DOKUMENTACJA.md            ten plik
└── README.md
```

| Plik | Co robi |
|---|---|
| `src/gui/HUD.model.json` | ScreenGui HUD: panel gracza i dwie kolumny przycisków |
| `src/client/HUDClient.client.luau` | logika HUD: pokazanie po ekranie ładowania, animacje, dane z atrybutów, kliknięcia, klawisz Tab dla ekwipunku (D-355; lista graczy Robloxa przy klawiaturze ukryta) |
| `src/server/PlayerStatsDefaults.server.luau` | domyślne staty gracza jako atrybuty (tymczasowo, do czasu DataStore) |
| `src/shared/Config.luau` | wspólna konfiguracja serwera i klienta (na razie nazwa gry) |
| `swiat/postacie/koty_ras_v3*.py` | gładkie koty ras: wszystkie siedem w Studio (D-337, D-339), gra nieopublikowana; wgranie, podmiana i cofnięcie: `koty_ras_v3_roblox.py` |
| `swiat/postacie/przymiarka_v3.py` | przymiarka wszystkich przedmiotów z gry (zbroje, bronie, tarcze, kołczany) na gładkim kocie: przebicia, prześwity, ruch, plansze |
| `swiat/postacie/pety_v3*.py`, `swiat/pety_proba/pety_v3_gra.py`, `pety_siatki.py` | gładkie pety (D-341): modele w Blenderze, plik na każdą kość, wgranie i wstawienie do `ReplicatedStorage/PetySiatki`; 25 petów w Studio od 24.12.2026, gra nieopublikowana; powrót do brył: usunąć `"siatki": "v3"` w `swiat/pety_proba/ustawienia.json` i wdrożyć `zbuduj.py --skrypty` |
| `swiat/postacie/bronie_ikony_v4*.py`, `bronie_v4_gra.py` | bronie startowe, legendy i Unique od nowa według ikon (D-342, D-345): modele i podmiana samych siatek w `ReplicatedStorage/BronieKlas` |
| `src/shared/StrojeKota.luau` | 💡 stroje na kocie gracza: bryły przedmiotów przypinane do kości kota, osłony uszu z uszu rasy (D-183); podgląd `tools/studio/koty_zestawy_podglad.py` |
| `src/shared/KlipyKota/` | 💡 14 klipów ruchu kota jako dane i odtwarzacz (tory jak `AnimationTrack`) — ruch kota w świecie działa także w opublikowanej grze; konwerter `tools/studio/klipy_kota_z_animsaves.py`, próba `tools/studio/klipy_kota_proba_play.py` |
| `src/server/KotyKlatkiPorzadki.server.luau` | 💡 poza Studio usuwa na starcie foldery `AnimSaves` z `KotyRasSwiat` i `WyborKlasyModele` (91 tys. obiektów mniej dla gracza) |
| `src/server/GraczeBezZderzen.server.luau` | 💡 gracze przechodzą przez siebie (D-349, 25.12.2026), bo samouczek i teleport stawiają wszystkich w jednym punkcie; powrót do zderzeń: atrybut `Workspace.ZderzeniaGraczy = true`; próba `tools/proba_zderzen.py` |
| `src/server/AutoWalka.server.luau`, `src/client/AutoWalkaClient.client.luau` | 💡 seria auto-walki w krainach i przycisk AUTO (D-287); od 16.12.2026 (D-291) tylko z przepustką AUTO PASS, bez limitu serii; wybrane tempo walki ×1–×4 zapisane w profilu (pakiet `autowalka`, pole `t`, serwer sprawdza odblokowanie w drzewku); od 16.12 wieczorem (D-292) w walce przycisk stoi pod strzałką statystyk gracza (ramka `MiejsceAuto` okna walki); od 19.12 (D-303) z AUTO PASS od pierwszej walki, bez 5 własnych wygranych z gatunkiem — [Auto-walka (D-287)](B%26C/Gra/Auto-walka%20%28D-287%29.md) |
| `src/server/Przepustki.server.luau` | 💡 przepustki za Robuxy jako atrybuty gracza (`AutoPass`, `SkipPass`) z `SklepRobuxDane` (pole `atrybut`, numer Game Passa w `produkt`); od 18.12.2026 prawdziwe Game Passy: sprawdzenie przy wejściu (z ponowieniami) i po zakupie (`PromptGamePassPurchaseFinished`); od 19.12.2026 (D-306) także `StarterPack`, `Vip`, `Exp2x` |
| `src/server/Pojedynki.server.luau` | pojedynki graczy i ranking tygodnia (D-373, 1.01.2027): wyzwanie przez E, walka z silnika krain, punkty w OrderedDataStore `RankingPojedynkow`, nagroda za miejsce; liczby w `src/shared/PojedynkiDane.luau`, okno HALL OF HONOR i tablica: `src/client/PojedynkiClient.client.luau`, nick i poziom nad głową: `src/client/NazwyGraczyClient.client.luau`; testy: `swiat/stan_gracza/testy/test_pojedynkow.py` |
| `src/server/NagrodyWspolne.luau` | wypłata nagrody złożonej z Rybek, diamentów, jajek i przedmiotu; używają jej nagrody dzienne i ranking |
| `src/server/NagrodyDzienne.server.luau` | nagrody dzienne (D-354, 26.12.2026): siedem dni, raz na dobę UTC, opuszczony dzień niczego nie kasuje; liczby w `src/shared/NagrodyDzienneDane.luau`, okno i przycisk w HUD: `src/client/NagrodyDzienneClient.client.luau`; próba w Play: `tools/proba_nagrod_dziennych.py` |
| `src/server/SklepRobux.server.luau` | 💡 zakupy za Robuxy (18.12.2026): `SklepRobuxZdalna` (klient podaje tylko id pozycji, okno zakupu otwiera serwer), jedyny `ProcessReceipt` w grze — numer zakupu w profilu gracza (pakiet `sklep_robux`) razem z Diamentami, zapis od razu (`StanGracza/Sygnaly/ZapiszTeraz`), dopiero potem `PurchaseGranted`; Diamenty nie dla graczy z `PolicyService.ArePaidRandomItemsRestricted`; haczyki prób tylko w Studio (`ServerStorage/SklepRobux`); próba `tools/proba_sklepu_robux.py`; od 19.12.2026 (D-306) korzyści STARTER PACK (broń Rare z oceną B od kuźni przez `Kuznia/Sygnaly/Sklep`, 150 Diamentów raz na konto) i VIP (30 Diamentów na dzień UTC, napis [VIP], 6. miejsce w zagrodzie w `pety_proba`), boost 2X EXP 30 MIN (`ProcessReceipt`, reszta sekund gry w profilu, atrybut `BoostXPDo`) i atrybut `PremiaXPSklep` (2X EXP +1, VIP +0,1, boost +1, razem do ×3,1), który `stan_gracza` dolicza do EXP z walk; próba `tools/proba_sklepu_d306.py` |
| `src/server/Walka/*.luau` | 💡 silnik walki v2 (czyste moduły: `Silnik`, `Statystyki`, `Umiejetnosci`, `Przeciwnicy`, `Los`, wygenerowany `Dane`) — nic nie uruchamia się samo |
| `src/shared/Walka/Dziennik.luau` | 💡 format dziennika walki i jego niezmienniki dla klienta (`sprawdz`) |
| `tools/studio/build_loading_screen.luau` | buduje `ReplicatedFirst.LoadingScreen` i `LoadingClient` |
| `src/server/Hello.server.luau`, `src/client/Hello.client.luau`, `src/gui/FigmaTest.model.json` | pliki testowe Rojo i pipeline'u, do usunięcia |
| `.claude/skills/figma-to-roblox/SKILL.md` | przepis dla Claude Code: ramka z Figmy → `.model.json` |

### 6.2 Rojo
[Rojo i struktura projektu](B%26C/Technika/Rojo%20i%20struktura%20projektu.md) · Rojo **7.6.1** · konfiguracja: [`default.project.json`](default.project.json)

| Folder na dysku | Miejsce w Roblox | Typy plików |
|---|---|---|
| `src/server` | `ServerScriptService.Server` | `*.server.luau` → Script, `*.luau` → ModuleScript |
| `src/client` | `StarterPlayer.StarterPlayerScripts.Client` | `*.client.luau` → LocalScript |
| `src/shared` | `ReplicatedStorage.Shared` | `*.luau` → ModuleScript |
| `src/gui` | `StarterGui` | `*.model.json` → jeden ScreenGui na plik |

Zasady:
- Każdy węzeł ma `$ignoreUnknownInstances: true`. Rojo **nie usuwa** niczego, co istnieje tylko w `.rbxl`, ale takiej zawartości **nie widać w plikach**, więc narzędzia plikowe (i Claude) jej nie znają. Rozwiązanie: wyeksportować skrypty w Studio (prawy przycisk → *Save to File*) do `src/`.
- `ReplicatedFirst`, `Workspace`, `Lighting`, `ServerStorage` itd. nie są mapowane. Treść z tych miejsc żyje tylko w `.rbxl`.
- Zmiany z Rojo trafiają do pliku `.rbxl` dopiero po zapisaniu w Studio (**Ctrl+S**).
- Grafik nie da się wgrać przez Rojo. W plikach zostaje tylko `rbxassetid://…`.
- 💡 Proponowana docelowa struktura: `ReplicatedStorage/{Modules, Remotes, Assets, Config}`, `ServerScriptService/{Services, Systems, Data}`, `StarterGui/{HUD, MainMenu, TavernUI, PetUI, InventoryUI, LoadingScreen}`, `ServerStorage/{Templates, Models}`.

### 6.3 Mapa obiektów w grze
| Obiekt w Roblox | Typ | Skąd się bierze | Rola |
|---|---|---|---|
| `ReplicatedFirst.LoadingScreen` | ScreenGui | tylko `.rbxl` (odtwarzany przez `tools/studio/build_loading_screen.luau`) | szablon ekranu ładowania |
| `ReplicatedFirst.LoadingClient` | LocalScript | jak wyżej | logika ekranu ładowania |
| `StarterGui.HUD` | ScreenGui | `src/gui/HUD.model.json` | HUD |
| `StarterGui.FigmaTest` | ScreenGui | `src/gui/FigmaTest.model.json` | test pipeline'u (wyłączony), do usunięcia |
| `StarterPlayerScripts.Client.HUDClient` | LocalScript | `src/client/HUDClient.client.luau` | logika HUD |
| `ServerScriptService.Server.PlayerStatsDefaults` | Script | `src/server/PlayerStatsDefaults.server.luau` | domyślne staty gracza |
| `ReplicatedStorage.Shared.Config` | ModuleScript | `src/shared/Config.luau` | wspólna konfiguracja |
| `ReplicatedStorage.HUDButtonPressed` | BindableEvent | tworzony w locie przez `HUDClient` (tylko na kliencie) | sygnał kliknięcia przycisku HUD |
| `…Server.Hello`, `…Client.Hello` | Script / LocalScript | `src/*/Hello.*.luau` | test połączenia Rojo, do usunięcia |

### 6.4 Start gry krok po kroku
1. **Klient:** `ReplicatedFirst` uruchamia się pierwszy. `LoadingClient` wyłącza domyślny ekran Robloxa i pokazuje `LoadingScreen`.
2. **Serwer:** `PlayerStatsDefaults` przy wejściu gracza ustawia atrybuty `Level = 1, XP = 0, XPMax = 100, Gold = 0, Gems = 0`, o ile nie są już ustawione.
3. **Klient:** `HUDClient` czeka na `PlayerGui.HUD`, podpina się pod zmiany atrybutów i czeka na `LoadingDone`. Najdłużej 30 s; po tym czasie pokazuje HUD mimo braku sygnału i wypisuje ostrzeżenie.
4. **Klient:** `LoadingClient` kończy pasek, ustawia `LoadingDone = true` i wygasza ekran.
5. **Klient:** `HUDClient` odczekuje 0,7 s na koniec wygaszania, ustawia wartości startowe bez animacji, włącza HUD i odpala animacje wejścia.

### 6.5 Kontrakty danych (API między skryptami)
**Atrybuty na obiekcie `Player`:**

| Atrybut | Typ | Kto ustawia | Kto czyta | Domyślnie |
|---|---|---|---|---|
| `Level` | number | serwer (dziś `PlayerStatsDefaults`, docelowo system RPG / DataStore) | `HUDClient` | 1 |
| `XP` | number | serwer | `HUDClient` | 0 |
| `XPMax` | number | serwer | `HUDClient` | 100 |
| `Gold` | number | serwer | `HUDClient` | 0 |
| `Gems` | number | serwer | `HUDClient` | 0 |
| `LoadingDone` | boolean | klient (`LoadingClient`) | `HUDClient` | brak, `true` po ładowaniu |

`LoadingDone` jest ustawiany na kliencie, więc **nie trafia na serwer**. Służy tylko skryptom klienta. Docelowo staty mają pochodzić z DataStore (osobne zadanie, Faza 5).

```lua
-- serwer: zmiana statów (HUD aktualizuje się sam, z animacją)
player:SetAttribute("XP", 40)
player:SetAttribute("Level", 2)
player:SetAttribute("Gold", player:GetAttribute("Gold") + 250)

-- klient: reakcja na kliknięcie przycisku HUD
game:GetService("ReplicatedStorage"):WaitForChild("HUDButtonPressed").Event:Connect(function(name)
	-- "Teleport" | "Equipment" | "Pets" | "Index" | "Shop" | "Guilds"
end)
```

### 6.6 Format `.model.json` (sprawdzony na Rojo 7.6.1)
- `UDim2` **musi** mieć jawny typ: `{"UDim2": [[xScale, xOffset], [yScale, yOffset]]}`. Zapis bez typu nie przechodzi.
- `UDim`: `{"UDim": [scale, offset]}`.
- Font: `{"Font": {"family": "rbxasset://fonts/families/<Nazwa>.json", "weight": "Bold", "style": "Normal"}}`.
- `ColorSequence`: `{"ColorSequence": {"keypoints": [{"time": 0, "color": [r, g, b]}, …]}}`.
- `Color3` jako `[r, g, b]` (0–1), `Vector2` jako `[x, y]`, enumy jako tekst (`"TextXAlignment": "Left"`).
- Obiekt główny pliku nie ma `Name`: nazwą jest nazwa pliku. Kolejność dzieci w pliku = kolejność rodzeństwa.
- Walidacja: `rojo build default.project.json -o <katalog_tymczasowy>/check.rbxlx`.

### 6.7 Assety (Asset ID)
| Asset | Asset ID | Gdzie użyty |
|---|---|---|
| Key-art ekranu ładowania | `rbxassetid://129202798952612` | `LoadingScreen.Background` |
| Przycisk Teleport | `rbxassetid://133130837278176` | HUD, lewa kolumna |
| Przycisk Equipment | `rbxassetid://72063518170257` | HUD, lewa kolumna |
| Przycisk Pets | `rbxassetid://114125804667140` | HUD, lewa kolumna |
| Przycisk Quests | `rbxassetid://97193506181159` | nieużywany od 25.11 (questy w szufladzie) |
| Przycisk Index | `rbxassetid://78578283184741` | HUD, dolny rząd |
| Przycisk Shop | `rbxassetid://101275423490142` | HUD, prawa kolumna |
| Przycisk Guilds | `rbxassetid://133105071163555` | HUD, prawa kolumna |
| Ramka portretu (PNG 416×476) | `rbxassetid://128244393062229` | `HUD.PlayerPanel.FrameArt` |
| Moneta (Złoto) | `rbxassetid://139011825868727` | `HUD.PlayerPanel.GoldIcon` |
| Diament (Gems) | `rbxassetid://130974323293639` | `HUD.PlayerPanel.GemsIcon` |

Ramka portretu ma w PNG wypalony zielony pasek. Pasek XP w HUD jest nałożony dokładnie na niego (współrzędne wyliczone z PNG 416×476), więc ramki nie wolno podmieniać na inaczej przycięty plik.

**Fonty:** `LuckiestGuy` (napisy, liczby, poziom) i `Arcade` (pikselowe wskazówki pod paskiem ładowania).

### 6.8 Skalowanie i urządzenia
- Pozycje i rozmiary są w **Scale** (ułamek ekranu albo rodzica), liczone względem ramki z Figmy (HUD: 1920×1080, pasek ładowania: kadr 2752×1536).
- Kształt pilnują `UIAspectRatioConstraint`, minimalny i maksymalny rozmiar `UISizeConstraint`.
- Grubości obrysów (`UIStroke`) są zapisane w px dla 1080p, a skrypty przeliczają je w grze (HUD według wysokości ekranu, ekran ładowania według szerokości paska). W edytorze, przed uruchomieniem gry, obrysy mają grubość bazową.
- Telefony: HUD respektuje bezpieczne marginesy (`CoreUISafeInsets`), a przyciski przesuwają się nad kontrolki dotykowe.

## 7. Narzędzia
[Narzędzia](B%26C/Technika/Narz%C4%99dzia.md)

### Używane na co dzień
| Narzędzie | Do czego | Uwagi |
|---|---|---|
| **Roblox Studio** | silnik, edycja miejsca, testy (Play Solo, Device Emulator) | plik `Blocky&Crycket.rbxl` |
| **Rojo 7.6.1** | synchronizacja plików `src/` ↔ Studio | `rojo serve` + wtyczka Rojo w Studio (port 34872); `rojo build` do walidacji |
| **VS Code** | edytor kodu i plików projektu | |
| **Claude Code** (rozszerzenie VS Code) | asystent AI: kod Luau, GUI z Figmy, praca w Studio przez MCP, prowadzenie sejfu, Git | instrukcje projektu w [`CLAUDE.md`](CLAUDE.md) |
| **Skill `figma-to-roblox`** | przepis Claude Code na zamianę ramki z Figmy na `.model.json` | [`.claude/skills/figma-to-roblox/SKILL.md`](.claude/skills/figma-to-roblox/SKILL.md) |
| **Figma** + **Figma MCP** | projekty UI (źródło prawdy wyglądu); Claude odczytuje układ, kolory, fonty i zrzuty | konto Figma z miejscem typu *View* wystarcza do odczytu |
| **Roblox Studio MCP** | Claude steruje otwartym Studio: uruchamia Luau, robi zrzuty ekranu, startuje i zatrzymuje Play, czyta Output, symuluje mysz | Studio musi być otwarte |
| **Obsidian** | sejf `B&C`: wiedza, zadania, decyzje, dziennik | szablony w `B&C/Szablony` |
| **Git + GitHub** | wersjonowanie i kopia zapasowa | [repozytorium](https://github.com/przeczkowskyy/Blocky-Crycket) (publiczne), gałąź `main` |
| **Pipeline assetów `/asset`** | grafiki z Higgsfield (MCP) → obróbka → Figma → upload przez Roblox Open Cloud, zawsze z akceptacją Game Directora | w projekcie gry (`.claude/skills/asset`, `tools/*.py`, `assets/`); zainstalowany 12.11.2026, czeka na klucz Open Cloud i logowanie Higgsfield ([Pipeline assetów](B%26C/Technika/Pipeline%20asset%C3%B3w.md)) |
| Python | jednorazowe skrypty pomocnicze Claude (np. generowanie `.model.json`) | nie jest częścią gry |
| ✅ **Panel zespołu** | lokalna strona dla dwóch osób i miejsce pracy na sejfie: odpowiedzi na pytania, zadania i decyzje zapisywane do sejfu, raporty z wdrożeń z akceptacją, podgląd 3D mapy (także z telefonu), agent Claude Code na subskrypcji (zadania z polem „· agent: Imię” wykonuje agent tej osoby, na jej koncie i jej komputerze — propozycja D-072), głosówki, graf sejfu, analityka oraz zakładka **Sesja** — rozmowa głosowa w panelu z przyciskiem „Agent słucha” (lokalna transkrypcja na żywo, notatki, ustalenia jako propozycje) i listą tematów z notatki [Sesje główne](B%26C/Produkcja/Sesje%20g%C5%82%C3%B3wne.md) | `panel\start.bat` albo `python panel/serwer.py` → `http://127.0.0.1:8787` (start otwiera panel z kluczem lokalnym — tylko wtedy działa agent, git i nowa migawka); instrukcja [`panel/INSTALACJA.md`](panel/INSTALACJA.md); D-012 i D-028 zatwierdzone 13.11.2026 ([Panel zespołu](B%26C/Technika/Panel%20zespo%C5%82u.md)). Nagrania i pełna transkrypcja sesji zostają w danych lokalnych komputera z panelem, poza repozytorium |
| 💡 **Studio marketingowe** | klipy z gry na TikToka i Instagram Reels z wirtualnymi streamerami z Higgsfield (zawsze z etykietą AI, D-126): montaż 1080 × 1920, kolejka i harmonogram postów (od 30.12.2026) w zakładce **Marketing** panelu, akceptacja człowieka, publikacja przez Postiz, budżet kredytów i wyniki | skill `marketing` z biblioteką pobranych skilli (`.claude/skills/marketing/biblioteka/`: TikTok, Instagram, viral, marketingskills); filary treści: seria filmowa z historią, momenty z gry, trendy; `tools/marketing/montaz.py` (wiele ujęć, lektor, efekty, animowane napisy), `tools/marketing/komiks.py` (ruchomy komiks z kadrów: plansze wskakujące po kolei, ruch kamery, napisy czcionką gry), `tools/marketing/sciezka.py` (ścieżka dźwiękowa z planu co do klatki: utwór na siatce uderzeń, ściszanie pod lektorem, osobne ścieżki), `tools/marketing/nagraj.py`, `tools/marketing/reklama_gra/` (film z prawdziwej rozgrywki: nagranie w Play, montaż do 60 klatek na sekundę, film na stronę gry), `tools/marketing/modele_z_gry.py` (kopie modeli z gry do osobnego miejsca filmowego), `swiat/zapowiedz_film/` (zapowiedź „In this town” zrobiona w Roblox Studio: 14 ujęć w kodzie, nagranie w zwolnieniu, plansza stopklatek, montaż z logo, wykrywacze przenikania brył `kolizje.py` i migotania ścianek `migotanie.py` — README w folderze; cała metoda w notatce `B&C/Marketing/Filmy z Roblox Studio — jak je robimy.md`), `swiat/serial_film/` (serial „The Gate Took My Dad” w Blenderze: aktorzy z naszych siatek kotów z futrem i mimiką, plany, 16 ujęć odcinka 1 w kodzie, dźwięk i napisy z jednego pliku czasów, montaż, kontrola klatek; README w folderze, metoda w `B&C/Marketing/Filmy w Blenderze — jak je robimy.md`), `panel/narzedzia/marketing.py`; media i klucz Postiz poza repozytorium (`%LOCALAPPDATA%\BlockyCrycket\marketing\`, konfiguracja lokalna panelu) ([Studio marketingowe — plan](B%26C/Marketing/Studio%20marketingowe%20%E2%80%94%20plan.md)) |
| 💡 **Narzędzia do interfejsu** | skill `ui-ux-pro-max` (lokalna baza stylów, palet, krojów i zasad użyteczności) i katalog komponentów 21st.dev przez połączenie MCP (klucz w prywatnej konfiguracji Claude Code, poza repozytorium) — do przebudowy panelu | [Narzędzia do interfejsu](B%26C/Technika/Narz%C4%99dzia%20do%20interfejsu%20%E2%80%94%2021st.dev%20i%20UI%20UX%20Pro%20Max.md), [Panel v2 — brief](B%26C/Technika/Panel%20v2%20%E2%80%94%20przebudowa%20%28brief%29.md) |
| 💡 **Klocki: Blender ↔ Roblox** | mapa z prostych brył z jednego pliku `czesci.json`: Blender (podgląd, edycja), Studio (części), panel (model 3D) | `swiat/`, `tools/blender/klocki.py`, `tools/studio_buduj.py`; demo `Workspace/DemoLesnaBaza` (usunięte z miejsca 26.11.2026, źródła w `swiat/demo_lesna_baza`) ([Klocki — Blender i Roblox](B%26C/Technika/Klocki%20%E2%80%94%20Blender%20i%20Roblox.md)) |
| 💡 **Postacie 3D** | postacie, pety i ekwipunek opisane kodem: w Blenderze siatki ze szkieletem i animacjami, w Studio postacie z części Roblox ze stawami i klipami (bez wgrywania zasobów); od 3.12.2026 bronie gładkie z ikon UI (kontur i linie środkowe z ikony, profile obrotowe, metaballe, chwyt sprawdzany w klipach walki) i zbroje gładkie przypinane do kości kota (3 Unique i 6 legend Bagna i Dżungli; `zbroje_gladkie.py`, szablony części `zbroje_gladkie_szablony.py`, serie `zbroje_gladkie_unique.py` i `zbroje_gladkie_legendy.py`, moduł gry `Shared.StrojeKotaSiatki`; trzy Unique mają części ruchome — krążenie, obrót i kołysanie względem kości, pole „ruch” siatki, a od 4.12.2026 w nocy ruch może zależeć od biegu kota (skrzydła Smoka i szal Ninja machają mocniej, gdy kot się porusza — D-229); seria zwykłych i epickich zestawów Bagna zaczęta w `zbroje_gladkie_bagno.py` (pilot Rycerz Muchomor do oceny, pytanie 168); od 4.12.2026 wieczorem modele 45 części są w grze — wzory w `ReplicatedStorage/ZbrojeKota`, ikony w `Shared.IkonyPrzedmiotow` (`zbroje_gladkie_ikony.py`), zbroja widoczna na kocie w świecie i w walce (`KotRasySwiatClient`), próba Play `zbroje_gladkie_proba_play.py`; katalog przedmiotów to propozycja `zbroje_gladkie_sklep.py`, części nie da się jeszcze zdobyć — pytanie otwarte 166; od 5.12 także 22 zestawy zwykłe i epickie krain — 12 Bagna z `zbroje_gladkie_bagno.py` i 10 Dżungli z `zbroje_gladkie_dzungla.py` — razem 155 wzorów i 31 zestawów; 5.12 doszło 8 zestawów Lasu Maga i Zwiadowcy z `zbroje_gladkie_las.py` (40 części pod id strojów Lasu, które zastępują klockowe) — razem 195 wzorów; 5.12 peleryny dostały wspólny szablon `Plaszcz` w `zbroje_gladkie_szablony.py` (fałdy, dwa kołyszące się segmenty), a 29 części Bagna, Dżungli, legend i Lasu poprawiono pod ikony (wgrane 5.12); 5.12 doszło też 5 zestawów Wojownika Lasu z `zbroje_gladkie_las_wojownik.py` (25 części z arkuszy Pawła pod id przedmiotów gry) — razem 220 wzorów i 44 zestawy; w komplecie Ninja kot ma własny bieg z łapami do tyłu (propozycja D-233, `biegNinja` w `KotRasySwiatClient`); zbroje Unique na kocie nie mają tęczowej obwódki (Paweł 5.12); pilot dobicia bronią Unique — piorun przy ciosie kończącym Mieczem Gromu (propozycja D-234, `src/client/DobiciaUniqueClient.client.luau`); od 5.12 składniki kuźni wypadają z potworów w losowej liczbie (ustawienia `lup` min–max) i są widoczne w ekwipunku w zakładce OTHERS (`EkwipunekStan.zeSkladnikow`, propozycja D-235 — tokeny krain na razie zostają); okno Index pokazuje wszystkie zestawy z `src/shared/ZbrojeGladkieIndeks.luau` i pozwala je przymierzyć; 16.12 (D-285) sety epickie i legendarne Lasu — pilot legendy Wojownika „Strażnik Gaju”: zbroja `zbroje_gladkie_las_legendy.py`, miecz `bronie_gladkie_las_legendy.py`, osobne katalogi `sety_las_sklep.py`, arkusze `assets/refs/przedmioty_las/`; 16.12 także epickie zbroje Dżungli Wojownika i Zwiadowcy — Strażnik Słońca i Złoty Jaguar w `zbroje_gladkie_dzungla.py`, Lv 28; 16.12 trzy epickie sety Lasu — Leśny Troll, Cierniowy Wilk, Leśny Szlam, zbroja i broń, w `zbroje_gladkie_las_epickie.py` i `bronie_gladkie_las_epickie.py`, Lv 8; 16.12 dwie pozostałe legendy Lasu — Świetlisty Jeleń (Zwiadowca, łuk) i Złoty Żołądź (Mag, berło) w `zbroje_gladkie_las_legendy.py` i `bronie_gladkie_las_legendy.py`, cała seria Lasu w oknie Index (`zbroje_gladkie_sklep.py` czyta katalog Lasu) i z premią za komplet (`premie_setow.py`), bronie Lasu na kocie przez przymierzalnię i tabelę rodzajów broni walki; 17.12 modele trzech legend Pustyni z arkusza Pawła — Strażnik Klepsydry (z tarczą), Spojrzenie Sfinksa (łuk) i Insygnia Kociego Faraona (berło) w `zbroje_gladkie_pustynia.py` i `bronie_gladkie_pustynia.py` (plansze zbiorcze `bronie_gladkie_pustynia.py zestaw <id>`); 22.12 komplet 15 setów Gór (zbroje `zbroje_gladkie_gory_*.py`, bronie i tarcze `bronie_gladkie_gory_*.py`; w danych gry, ale nie wypadają, dopóki kraina jest zamknięta w `swiat/kuznia/ustawienia.json`) i trzy nowe Unique — Kapitan Kocia Bródka z tarczą, Kosmokot, Szef Kuchni Magii (`zbroje_gladkie_unique_gory.py`, `bronie_gladkie_unique_gory.py`; w puli kuźni)) | `swiat/postacie/` (`README.md`), `python -B swiat/postacie/roblox_postac.py`, `python -B swiat/postacie/bronie_gladkie.py wszystko`; kontener `Workspace/TestPostaci` ([Postacie 3D — Blender i Roblox](B%26C/Technika/Postacie%203D%20%E2%80%94%20Blender%20i%20Roblox.md)) |

### Przewidziane w dokumentacji do tworzenia assetów ✅
| Obszar | Narzędzia |
|---|---|
| UI i grafika 2D | Figma (Design System), Aseprite (pixel art), Midjourney / DALL-E 3 / Higgsfield AI |
| Modele 3D | Blockbench (low-poly z malowanymi teksturami), Meshy AI |

Oryginalna dokumentacja wymienia też Cursor/Copilot do skryptów Luau. W praktyce tę rolę pełni Claude Code.

### Archiwum: `dashboard/`
„AI Development Studio” to lokalna aplikacja webowa (React + Vite, serwer Node 24, SQLite) z 10 agentami AI i własną „pamięcią projektu”. **Porzucona 11.11.2026** na rzecz sejfu Obsidian (decyzja D-008). Zostaje w repo jako archiwum i nie jest rozwijana. Instrukcja uruchomienia jest w [`dashboard/README.md`](dashboard/README.md). Klucz API (`.env`), baza danych (`data/`) i `node_modules/` nie trafiają do repozytorium.

## 8. Workflow

### 8.1 Pierwsze uruchomienie (nowy komputer)
1. Zainstaluj: Roblox Studio, Git, Rojo 7.6.1 (CLI), VS Code z rozszerzeniem Claude Code, Obsidian.
2. Sklonuj repo: `git clone https://github.com/przeczkowskyy/Blocky-Crycket.git`.
3. Zainstaluj wtyczkę Rojo w Studio: `rojo plugin install`.
4. Otwórz `Blocky&Crycket.rbxl` w Roblox Studio.
5. W folderze projektu uruchom `rojo serve`, a w Studio kliknij **Plugins → Rojo → Connect**.
6. W Obsidianie: **Open folder as vault** → folder `B&C`.
7. Otwórz folder projektu w VS Code. Claude Code sam wczyta `CLAUDE.md`. Do pełnego workflow potrzebne są połączenia MCP z Figmą i z Roblox Studio.

### 8.2 Codzienna praca
1. `git pull`, żeby mieć najnowszą wersję.
2. Otwórz Studio z `Blocky&Crycket.rbxl`.
3. Uruchom `rojo serve` i kliknij **Connect** w Studio. Trzeba to robić **po każdym ponownym otwarciu Studio**; bez połączenia zmiany w plikach nie trafiają do gry.
4. Sprawdź w sejfie [Zadania](B%26C/Produkcja/Zadania.md) i [Pytania otwarte](B%26C/Produkcja/Pytania%20otwarte.md).
5. Pracuj z Claude Code. Opisuj, co ma powstać; Claude czyta sejf przed pracą i aktualizuje go po pracy.
6. Na koniec: **Ctrl+S** w Studio, potem commit i push (8.7).

### 8.3 Zasady sejfu
[Jak prowadzimy sejf](B%26C/Jak%20prowadzimy%20sejf.md)
- Każda notatka ma w nagłówku `status`: `kanon`, `propozycja` albo `do-decyzji`.
- Na `kanon` zmienia coś i decyzję zatwierdza (✅) Karol albo Paweł — obaj mają takie same prawa i wystarczy decyzja jednego (D-030, 13.11.2026). Każda decyzja zostaje w logach: podpis `zdecydował: <imię> <data>` w Rejestrze decyzji i wpis w Dzienniku zmian. Zatwierdzonej decyzji się nie przepisuje: dodaje się nową, która ją zastępuje.
- Od 13.11.2026 na sejfie pracuje się też z panelu zespołu (D-028): odpowiedzi na pytania, zadania i statusy decyzji zapisują się do tych samych plików sejfu.
- Gdy prośba jest sprzeczna z kanonem, konflikt trafia do [Pytań otwartych](B%26C/Produkcja/Pytania%20otwarte.md), a kanon się nie zmienia.
- Po pracy aktualizuje się:
  - notatki, których dotyczyła zmiana (np. „Stan implementacji” w `B&C/UI/*.md`),
  - [Zadania](B%26C/Produkcja/Zadania.md), z datą,
  - [Dziennik zmian](B%26C/Produkcja/Dziennik%20zmian.md): wpis na górze.
- Nowe pomysły zapisuje się jako notatki `propozycja` albo wpisy 💡 w [Rejestrze decyzji](B%26C/Produkcja/Rejestr%20decyzji.md).
- Sejf pisze się po polsku i linkuje `[[wikilinkami]]`. Folderu `B&C/Źródła/` nie edytuje się (tylko cytuje), a nowe notatki zaczyna od szablonów z `B&C/Szablony/`.

### 8.4 Nowy ekran z Figmy do Roblox
[Pipeline Figma → Roblox](B%26C/Technika/Pipeline%20Figma%20%E2%86%92%20Roblox.md)
1. **Figma:** prawy przycisk na ramce → **Copy link to selection**.
2. **Claude Code:** wklej link z prośbą, np. „przenieś to do Robloxa”.
3. **Claude czyta projekt** przez Figma MCP: strukturę warstw, kolory, fonty i zrzut ekranu. Gdy trzeba, mierzy pozycje na renderze w pełnej rozdzielczości. Sprawdza też kanon w sejfie, a konflikty zapisuje w Pytaniach otwartych.
4. **Claude buduje:**
   - elementy w obszarach Rojo (GUI w `StarterGui`, skrypty) trafiają do plików: `src/gui/<Nazwa>.model.json` i logika w `src/client/…`;
   - elementy spoza Rojo (np. `ReplicatedFirst`) dostają skrypt budujący w `tools/studio/`, który Claude uruchamia w Studio przez MCP.
5. **Grafiki:** wgrywasz je według 8.5 i podajesz Claude ID.
6. **Test** według 8.6.
7. **Claude aktualizuje sejf**, a Ty zapisujesz Studio (Ctrl+S) i robisz commit.

Zamiany warstw: Frame → `Frame`, tekst → `TextLabel`, przycisk → `TextButton`/`ImageButton`, zaokrąglenia → `UICorner`, obrys → `UIStroke`, gradient → `UIGradient`, auto layout → `UIListLayout`. Proste kształty odtwarza się natywnie, a obrazy wgrywa tylko tam, gdzie to konieczne. Fonty spoza Robloxa zastępuje się najbliższymi. Cienie, rozmycia i tryby mieszania nie mają odpowiedników w Roblox.

### 8.5 Grafiki i Asset ID
1. Wyeksportuj PNG z Figmy: przycięte, z przezroczystym tłem.
2. Studio → **View → Asset Manager → Bulk Import** → zaznacz pliki.
3. Na każdym obrazku: prawy przycisk → **Copy Asset ID**, a potem wklej ID Claude razem z nazwą.
4. Jeśli nie wiadomo, które ID jest którym obrazkiem, Claude wyświetla je w Studio i rozpoznaje po podglądzie.
5. ID są zapisywane w notatce ekranu w sejfie i w tabeli 6.7.

Rojo nie wgrywa grafik. **W trakcie wdrażania:** pipeline `/asset` wgrywa obrazki sam przez Roblox Open Cloud (po akceptacji Game Directora) i zapisuje ID w manifeście. Zob. [Pipeline assetów](B%26C/Technika/Pipeline%20asset%C3%B3w.md) i propozycję D-011.

### 8.6 Testowanie
- **Walidacja plików:** `rojo build default.project.json -o <katalog_tymczasowy>/check.rbxlx` musi się udać.
- **Podgląd w edytorze:** tymczasowa kopia GUI z `Enabled = true` w `StarterGui`, z nazwą zaczynającą się od `_`. Po zrzucie ekranu kopia jest usuwana.
- **Play Solo** (w Studio albo przez MCP): sprawdzanie Output, odczyt stanu obiektów po stronie klienta i serwera, symulacja kliknięć.
- **Testy statów** w Command Bar, w trybie serwera, w trakcie gry:
  ```lua
  game.Players:GetPlayers()[1]:SetAttribute("XP", 50)        -- pasek XP do 50%
  game.Players:GetPlayers()[1]:SetAttribute("Gold", 125430)  -- licznik „125 430”
  game.Players:GetPlayers()[1]:SetAttribute("Level", 2)      -- poziom „2”
  ```
- **Ręcznie:** emulator telefonu (Test → Device), hover myszą, test na prawdziwym serwerze.

### 8.7 Zapisywanie i Git
[Workflow i Git](B%26C/Technika/Workflow%20i%20Git.md) (💡: zalecenia do akceptacji)
- **Repozytorium:** <https://github.com/przeczkowskyy/Blocky-Crycket>, gałąź `main`. Repo jest **publiczne**, więc widzi je każdy.
- **Nie trafia do repo** (`.gitignore`):
  - `node_modules/`;
  - w dashboardzie: `data/` i `.env`;
  - pliki `*.rbxl.lock`;
  - stan okien Obsidiana (`workspace.json`);
  - `.claude/settings.local.json`.
- **Zalecenia:**
  - Commituj po skończonym kawałku pracy, razem z aktualizacją sejfu.
  - Przed commitem zapisz Studio (**Ctrl+S**). Część gry, np. ekran ładowania, istnieje tylko w `.rbxl`.
  - `Blocky&Crycket.rbxl` jest binarny i Git nie umie go scalać. Miejsce naraz edytuje jedna osoba, a przed otwarciem Studio robi się `git pull`.
  - Nigdy nie commituj sekretów (`.env`, kluczy API, tokenów).
  - Claude Code robi commit i push tylko na wyraźną prośbę.
- ❓ Gra jest już opublikowana na Roblox i Studio otwiera wersję z chmury. Czy `.rbxl` w repo dalej aktualizujemy (File → Save to File), jest do ustalenia.

```bash
git pull
git add -A
git commit -m "Krótki opis zmian"
git push
```

### 8.8 Grafiki generowane przez AI
Każdy prompt składa się według instrukcji „Glossy Ink” (sekcja 4): stały początek, zmienny środek, stały koniec i osobny negative prompt. Wynik sprawdza się z zasadami instrukcji, a dopiero potem wgrywa do gry (8.5). Model Higgsfield: Nano Banana 2.1.

## 9. Decyzje, pytania i roadmapa

### Rejestr decyzji
[Rejestr decyzji](B%26C/Produkcja/Rejestr%20decyzji.md) · ✅ zatwierdzona · 🕓 do decyzji · 💡 propozycja

| ID | Decyzja | Status |
|---|---|---|
| D-001 | Obowiązkowy prefiks Style Lock w promptach 2D/UI | ♻️ zastąpiona przez D-027 |
| D-002 | Hybryda trzech estetyk (komiks, voxel, pixel-art) | ✅ (pixel-art ikon i płaski interfejs zastąpione przez D-027) |
| D-003 | Projekty głównych postaci (Rycerz, Kot-Mag, pety) | ✅ |
| D-004 | Aktywna rozgrywka zamiast pasków czasu | ✅ |
| D-005 | Priorytet: Faza 1 — Frontend | ✅ |
| D-006 | Mapowanie Rojo z `$ignoreUnknownInstances` | 🕓 (w praktyce stosowane) |
| D-007 | GUI z Figmy jako pliki `.model.json` | 🕓 (w praktyce stosowane w HUD) |
| D-008 | Sejf Obsidian `B&C` jest mózgiem projektu; dashboard porzucony | ✅ |
| D-009 | Karczma: poziomy misji i Energia | 💡 |
| D-010 | Fazy roadmapy 2–6 | 💡 |
| D-011 | Pipeline assetów `/asset` i moduł `AssetIds` (ID obrazków nie wpisane na sztywno) | 💡 |
| D-027 | Instrukcja promptów „Glossy Ink” zastępuje prefiks Style Lock | ✅ 13.11.2026 |
| D-028 | Panel jako miejsce pracy: zapis do sejfu z panelu | ✅ 13.11.2026 |
| D-030 | Decyzje zatwierdza Karol albo Paweł; każda zostaje w logach | ✅ 13.11.2026 |

Propozycje D-012–D-026 i D-029 (💡) są opisane w rejestrze.

### Pytania otwarte
[Pytania otwarte](B%26C/Produkcja/Pytania%20otwarte.md)
1. Oficjalna pisownia nazwy gry: „Blocky n Crycket” czy „BLOCKY & CRYCKET”?
2. Gdzie jest zaprojektowane drzewo obiektów Karczmy (`.rbxl`, Figma, gdzie indziej)?
3. Czy w `.rbxl` są już skrypty lub GUI, które trzeba wyeksportować do `src/`?
4. Czy propozycje D-006, D-007, D-009, D-010 są zatwierdzone?
5. Przyciski HUD: Figma (6 przycisków, angielskie napisy) czy kanon (5 zakładek)? Gdzie trafią Tycoon i Arena?
6. Diamenty (Gems) w HUD a Magiczne Kryształy w kanonie: ta sama waluta? Waluta premium?

Dalsze pytania są w notatce:
- pytania 7–27 pochodzą z rozmowy 12.11, nocnej diagnozy i decyzji z 13.11 (odpowiedzi mają już #15, #22 i #23);
- pytanie 28 (Paweł): mapa teleportacji — czy lista 7 lokacji (z Kuźnią zamiast Targu) jest dobra, w jakim języku mają być nazwy i czy zostawić cienką ramkę mapy. Jego druga część, o prefiksie Style Lock bez nazwy cudzej gry, jest rozstrzygnięta: prefiks zastąpiła instrukcja Glossy Ink (D-027).
- pytanie 44 (Paweł): Rybki — do czego służy trzecia waluta z HUD (u Pawła miało numer 29; na sesjach 14.11 trzecia waluta dostała rolę w D-040).

### Roadmapa
[Roadmapa](B%26C/Produkcja/Roadmapa.md)

**▶ Faza 1 — Frontend ✅ (w trakcie)**
- [x] Synchronizacja Rojo
- [x] Pipeline Figma → Roblox
- [x] Ekran ładowania w Roblox
- [ ] Logika HUD (gotowa wersja z Figmy: panel gracza i przyciski; brakuje pasków HP/Many i okien)
- [ ] Architektura UI (StarterGui)
- [ ] Okno Karczmy
- [ ] Modele postaci w ViewportFrame
- [ ] Menu główne

**Fazy 2–6 💡 (do zatwierdzenia)**
- **Faza 2 — System postaci:** postać gracza, podglądy ViewportFrame, statystyki.
- **Faza 3 — Systemy rozgrywki:** walka, questy, lochy, pety, ekwipunek.
- **Faza 4 — Tycoon:** działki, budynki, droppery, dochód pasywny.
- **Faza 5 — Integracja:** systemy serwerowe, DataStore.
- **Faza 6 — Testy i szlif:** QA, wydajność, balans.

### Najbliższe zadania
Z [Zadań](B%26C/Produkcja/Zadania.md), Sprint 1:
- wyeksportować skrypty z `.rbxl` do `src/`;
- uporządkować hierarchię StarterGui;
- moduł statystyk gracza (HP / Mana / EXP / Level) z replikacją do klienta;
- pasek HP w HUD;
- Okno Karczmy (najpierw ustalić, gdzie jest drzewo);
- test HUD na telefonie i ręczny test hovera;
- decyzja w sprawie przycisków HUD.

## 10. Znane problemy i pułapki
- **Znak `&` w nazwie folderu.** Na Windows psuje skróty `.cmd` w `node_modules/.bin` (dotyczy archiwalnego dashboardu: skrypty npm wołają `node` bezpośrednio). W terminalu ścieżki trzeba brać w cudzysłów, a w linkach Markdown na GitHubie `&` zapisuje się jako `%26`.
- **Rojo po ponownym otwarciu Studio.** Wtyczka się rozłącza. Trzeba uruchomić `rojo serve` i kliknąć Connect, inaczej zmiany w plikach nie dochodzą do Studio.
- **`ReplicatedFirst` poza Rojo.** Ekran ładowania istnieje tylko w `.rbxl`. Po zmianach trzeba zapisać Studio (Ctrl+S); źródłem do odtworzenia jest `tools/studio/build_loading_screen.luau`.
- **Treść tylko w `.rbxl` jest niewidoczna dla plików** (pytanie otwarte #3).
- **Font `Arcade` nie ma wielkiego „Ó”**, więc pod paskiem ładowania widać „WSKAZóWKA”.
- **Ostrzeżenia `rbxassetid://203785492 … Asset type does not match`** w Output nie pochodzą z obiektów projektu (sprawdzone 11.11.2026). To najpewniej domyślny zasób Robloxa albo awatara i jest niegroźne.
- **W Studio wszystko ładuje się w ~1 s.** Dlatego ekran ładowania ma minimalny czas wyświetlania.
- **Symulowana mysz przez MCP nie wywołuje `MouseEnter`**, więc hover trzeba sprawdzać ręcznie.
- **Pliki testowe** `Hello.server.luau`, `Hello.client.luau` i `FigmaTest.model.json` są do usunięcia.
- **Windows blokuje `rembg`** (Inteligentna kontrola aplikacji nie wpuszcza biblioteki `numba`). Pipeline assetów sam przełącza się na wycinanie tła flood fill, które dobrze działa przy białym tle.

## 11. Słowniczek
| Pojęcie | Znaczenie |
|---|---|
| **Sejf** | baza notatek Obsidian w folderze `B&C/`; źródło prawdy o projekcie |
| **Kanon / propozycja / do decyzji** | statusy notatek i decyzji (zob. początek dokumentu) |
| **Rojo** | narzędzie synchronizujące pliki z dysku z Roblox Studio |
| **MCP** | Model Context Protocol; pozwala Claude korzystać z Figmy i sterować Roblox Studio |
| **`.rbxl`** | binarny plik miejsca (place) Roblox |
| **ScreenGui** | kontener interfejsu 2D na ekranie gracza |
| **StarterGui / PlayerGui** | `StarterGui` przechowuje szablony GUI; przy wejściu gracza trafiają one do jego `PlayerGui` |
| **ReplicatedFirst** | miejsce w grze ładowane jako pierwsze; tu działa ekran ładowania |
| **Scale / Offset** | rozmiar i pozycja jako ułamek rodzica (Scale) albo w pikselach (Offset) |
| **Asset ID** | numer obrazka wgranego do Robloxa, `rbxassetid://…` |
| **Play Solo** | test gry w Studio z jednym graczem |
| **Atrybut** | własna wartość zapisana na obiekcie Roblox (`SetAttribute` / `GetAttribute`) |
| **Dropper** | budynek w Twierdzy, który pasywnie generuje walutę |
| **Glossy Ink** | obowiązująca instrukcja składania promptów do grafik (D-027) |
| **Style Lock** | dawny prefiks promptów do grafik 2D/UI, zastąpiony przez Glossy Ink |

## 12. Historia zmian
Pełna historia: [Dziennik zmian](B%26C/Produkcja/Dziennik%20zmian.md).
- **11.11.2026:**
  - konfiguracja Rojo i skill `figma-to-roblox`;
  - zbudowany i porzucony dashboard; sejf Obsidian ustanowiony mózgiem projektu (D-008);
  - ekran ładowania w Roblox: key-art i natywny pasek z Figmy, potem minimalny czas ładowania i rotujące wskazówki;
  - HUD: najpierw 6 przycisków (160 px, wyśrodkowane), potem pełny HUD z Figmy (panel gracza i przyciski 128 px niżej przy krawędzi), na koniec przyciski powiększone do 150 px.
- **12.11.2026:** projekt w repozytorium GitHub, ten dokument; instalacja pipeline'u assetów `/asset`; specyfikacja i prompty mapy teleportacji.
- **12.11.2026 (wieczór, Claude Code u Karola):** rozmowa o grze spisana i skomentowana, sześć notatek badawczych i ocena potencjału (`B&C/Badania/`), propozycje D-012–D-018 i pytania 7–14; 💡 panel zespołu (`panel/`); 💡 pipeline klocków i demo mapy „Leśna baza startowa” w Blenderze i w Studio (`swiat/`). Wszystko jako propozycje do zatwierdzenia.
- **13.11.2026 (Claude Code u Game Directora):** okno ekwipunku: grafika pocięta na komponenty, Figma, GUI, przeciąganie przedmiotów, przyciski „+” przez serwer, zasłonki slotów; grafiki wgrane do Roblox.
- **13.11.2026 (noc i poranek, Claude Code u Karola):** diagnoza całego pomysłu (dziś 3,8/10) i propozycja v2 „krzywy montaż” z uczciwą oceną 6,0/10 i planem pomiarów (`B&C/Gra/*v2*.md`, `B&C/Badania/Diagnoza pomysłu 2026-11-13.md`; propozycje D-019–D-027, pytania 16–22); 💡 mapa v2 „Krzywe Miasteczko” i biblioteka krzywych brył (`swiat/biblioteka/`, `swiat/krzywe_miasteczko/`, `Workspace/KrzyweMiasteczko`); 💡 test cutscenki walki w samym Roblox (`swiat/test_walki_roblox/`, `Workspace/TestWalki`); panel: zakładka Assety, telemetria gry (`src/server/Telemetria`, bezwładna do włączenia), tunel sprawdzony naprawdę; instrukcja promptów „Glossy Ink” od Game Directora (`B&C/Styl/`). Wszystko jako propozycje do zatwierdzenia.
- **13.11.2026 (popołudnie, Claude Code u Karola):** 💡 postacie, pety i ekwipunek z kodu (`swiat/postacie/`: 6 postaci, 3 zestawy, 8 broni, 20 klipów animacji) oraz te same postacie w Studio jako postacie z klocków ze stawami (`Workspace/TestPostaci`), animacje sprawdzone w trybie Edit i Play; import siatek nie sprawdzony (propozycja D-029, pytanie 24); 💡 zapis do sejfu z panelu (D-028, wyłączony do decyzji).
- **13.11.2026 (wieczór, Karol z Claude Code):** ✅ D-030 — decyzje zatwierdza Karol albo Paweł, wystarczy jeden, każda zostaje w logach (zdecydował Karol; potwierdzenie Pawła czeka w pytaniu 27); ✅ D-027 — instrukcja „Glossy Ink” zastępuje prefiks Style Lock; ✅ D-028 — panel jako miejsce pracy, zapis do sejfu z panelu włączony; propozycja D-024 o walce zmieniona na „trzy długości”; import siatek sprawdzony na Rycerzu (postać R15 z 15 części w `Workspace/TestPostaci`).
- **14.11.2026 (Claude Code u Game Directora):** okno ekwipunku: rozmiary napisów 15/16/20 px i wyśrodkowane zakładki; skill `/asset`: model Nano Banana 2.1, prompty mapy teleportacji w formacie Glossy Ink; HUD: trzecia waluta Rybki (ikona wgrana do Roblox).
- **15–17.11.2026 (Claude Code u Karola):** 💡 pierwszy las w Studio z potworami w ruchu (`swiat/biom_las/`, `swiat/las_potwory/`); sesja główna 16.11 i decyzje D-073–D-093 (świat jako wąski pas biomów, pomijanie walk, miasteczko jak bazar, podział: Paweł 2D, Karol 3D i dźwięk); 💡 sesja główna 17.11 i propozycje D-097–D-104 (statystyki z poziomu i treningu, przegrana, Gemy i Rebirth, pety z żywiołami, Kowal na premierę, ikony w stylu HUD, modele z rzutów Pawła); 💡 silnik walki v3 (`tools/walka/`, `src/server/Walka/`), 17.11 wdrożony w Studio razem z nowym ekranem walki i pomijaniem walk (prototyp i oba lasy); 💡 las jako pas i miasteczko-bazar zbudowane i sprawdzone w grze w Studio (`swiat/las_pas*/`, `swiat/miasteczko_bazar*/`), przejście przez chmury zamiast okna mapy (`swiat/teleport_chmury/`); 💡 muzyka i dźwięki (`assets/audio/`); panel: zakładka Assety na bieżąco i szybsza synchronizacja. Szczegóły dzień po dniu: `B&C/Produkcja/Dziennik zmian.md`.
- **18.11.2026 (noc, Claude Code u Karola):** 💡 Dżungla jako trzeci biom z własną areną walki; Kowal na próbę (D-102) ze wskazówką celu; komplet sześciu mini-gier Training Center; pety z żywiołami (D-101); premia do pierwszej wygranej nowego gracza; zapis postępu napisany, wyłączony; rozkład statystyk klas według odpowiedzi Karola na pytanie 56 (czeka na Pawła); pytania 58–62.
- **7.12.2026 (wieczór, Karol z Claude Code):** ✅ D-248 — jeden podpis wystarcza, druga osoba nie potwierdza decyzji (zastępuje D-043; panel nie kolejkuje już decyzji do potwierdzenia); ✅ D-192 — Training Center i trener poza grą; sesja z przewodnikiem 7.12 spisana z zapisu rozmowy (D-244 broń schowana w świecie, D-245 ulepszanie ocen statystyk, D-246 Sesja pyta o przyszłość).
- **7.12.2026 (wieczór, Karol z Claude Code):** D-246 w panelu — Sesja pyta tylko o przyszłość (bez raportów z wdrożeń), kolejka stała w trakcie rozmowy, przewodnik zapisuje ustalenia spoza kolejki jako decyzje (`zapisz_ustalenie`) i zamyka pytania jako nieaktualne; panel sam pobiera zapisy rozmów z przewodnikiem (lokalnie, poza repo).
- **8.12.2026 (wieczór, Karol z Claude Code):** ✅ D-253 — przewodnik głosowy ElevenLabs wyłączony, bo był za drogi (minuta rozmowy ok. 600 kredytów); Sesja na kliknięciach lokalnie i w chmurze, kod uśpiony (włącza konfiguracja lokalna właściciela klucza i zmienna `PRZEWODNIK` w chmurze).
