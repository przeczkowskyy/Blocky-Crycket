---
status: kanon
tags: [produkcja, prompt, kuznia, enchanter, przedmioty, ui]
źródło: "polecenie Pawła na czacie z Claude Code, 2026-12-01 (dyktowane); spisał i uporządkował agent Pawła"
zatwierdził: "Karol Balucki 2026-12-01 (Telegram /promot: „Wykonaj tę prośbę Pawła – zatwierdzamy”) — D-214"
---
# Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01)

> [!info] Co to jest
> Propozycja Pawła z 1.12.2026, spisana jako polecenie dla agenta Karola. **Zatwierdzona 1.12.2026 przez Karola** (Telegram: „Wykonaj tę prośbę Pawła – zatwierdzamy”) jako **D-214** w [[Rejestr decyzji]]; zastępuje propozycje D-193 i D-198 z sesji 30.11, rozstrzyga pytania 143 i 145. Pięć pytań do Karola na końcu notatki czeka na odpowiedź — do tego czasu obowiązują założenia z pytania 146 w [[Pytania otwarte]]. Dane, liczby i plan wdrożenia: [[Kuźnia i enchanter — dane i balans (propozycja)]].

## W skrócie
- **Znika sklep z bronią.** Przedmioty zdobywa się głównie przez **wykuwanie w kuźni** ze składników, które wypadają z pokonanych przeciwników.
- **Znika sklep magiczny.** Na jego miejscu staje **enchanter** — mag, który nakłada na przedmiot zaklęcie.
- Oba miejsca mają **scenkę i bęben losujący** (rzadkość przedmiotu albo zaklęcie), żeby gracz widział, że coś się dzieje, i czekał na wynik.
- **Podział pracy:** agent Karola robi mechanikę, dane, serwer i scenki w świecie; agent Pawła robi oba okna i grafiki do nich.

## Podział pracy
| Kto | Co |
|---|---|
| **Agent Karola** | Składniki jako łup z potworów i bossów (każdy z wartością szczęścia) · serwer kuźni: sprawdzenie składników, losowanie rzadkości i statystyk, zapis przedmiotu · katalog wszystkich przedmiotów do wykucia · serwer enchantera · scenki w świecie (kowal bije młotem, mag macha różdżką) · balans szans · wygaszenie sklepu z bronią i sklepu maga |
| **Agent Pawła** | Okno kuźni i okno enchantera (układ, przeciąganie składników i przedmiotów, wskaźnik szczęścia, bęben na ekranie, animacja rzadkiego trafienia) · grafiki z Higgsfield · podpięcie okien pod zdalne funkcje serwera |

**Styk obu stron** (propozycja do uzgodnienia, zanim ktokolwiek zacznie kodować) jest w sekcji „Styk serwer – okno”.

## Część 1 — Kuźnia

### Zasady
1. **Wykuwanie zamiast kupowania.** Gracz przynosi składniki do kowala i wykuwa przedmiot. Sklepu z bronią nie ma.
2. **Składniki** wypadają z pokonanych przeciwników. Każdy składnik ma przypisaną **wartość szczęścia**: pospolity łup z najsłabszych potworów podnosi wskaźnik niewiele, składnik z bossa — wielokrotnie więcej.
3. **Cztery sloty na składniki.** Do jednego wykucia wchodzi **najmniej 4 i najwyżej 16 składników** (odczytanie agenta Pawła: cztery sloty, w każdym stos do czterech sztuk jednego składnika — do potwierdzenia). Górna granica jest po to, żeby nie dało się nabić nieskończonego szczęścia łupem z najsłabszych potworów.
4. **Wskaźnik szczęścia** rośnie z każdym wrzuconym składnikiem o jego wartość. Im wyższy, tym lepsze szanse na wyższą rzadkość.
5. **Gracz wybiera, co kuje** — zakładkę i rodzaj przedmiotu (broń, hełm, napierśnik, rękawice, buty, pas). Który konkretnie przedmiot z tej grupy wypadnie i w jakiej rzadkości, rozstrzyga los.
6. **Rzadkość** według D-194: Common, Rare, Epic, Legendary, Unique.
7. **Losowe statystyki.** Ten sam przedmiot może wypaść z innymi statystykami: raz +30 zdrowia i +20 siły, innym razem +15 inteligencji (D-186, D-194).
8. **Ramki rzadkości** na kafelkach, jak w pracy agenta Karola nad obrysami (D-195, `tools/ramki_obrysu.py`).

### Katalog przedmiotów w oknie
- Lewa strona okna ma dwie zakładki: **WEAPONS** i **ARMOR**.
- Pokazują **wszystkie przedmioty, jakie da się w grze wykuć**. Niezdobyte są ukryte pod znakiem zapytania (sylwetka albo „?”), zdobyte odsłaniają się na stałe — jak w typowych grach kuźni na Roblox.
- ARMOR dzieli się na hełmy, napierśniki, rękawice, buty i pasy.
- Przedmioty ułożone **według rzadkości**: najpierw Common, potem Rare, Epic, Legendary, Unique.

### Scenka wykuwania
- Przycisk **FORGE** jest aktywny dopiero od 4 składników.
- Po kliknięciu rusza scenka: na kowadle leży **zamglona sylwetka** tego, co gracz kuje (miecz albo hełm, z pytajnikiem), a kowal bije w nią młotem.
- Na ekranie kręci się **bęben z rzadkościami**. Zwalnia i zatrzymuje się na wyniku.
- Przy rzadkim trafieniu (Epic, Legendary, Unique) jest **osobna, mocniejsza animacja**: rozbłysk w kolorze rzadkości, wstrząs, fanfara.
- Na końcu odsłania się przedmiot z ramką rzadkości i wylosowanymi statystykami.

## Część 2 — Enchanter

### Zasady
1. **Znika sklep magiczny**, w jego budynku stoi mag-enchanter.
2. Gracz kładzie **jeden przedmiot** na stole arkanicznym i klika **ENCHANT**.
3. Mag macha różdżką nad stołem, a na ekranie kręci się **bęben z zaklęciami**. Wynik to zaklęcie nałożone na przedmiot.
4. Zaklęcia też mają rzadkość; lepsze trafienie ma mocniejszą animację.

Silnik walki zna dziś dwa zaklęcia broni: podpalenie i truciznę (`bron.zaklecie`). To dobry punkt wyjścia — lista zaklęć do rozbudowy po stronie Karola.

### Mnożniki szczęścia na bębnie — na później
Pomysł Pawła: bęben może zatrzymać się na polu „LUCK ×2”, potem dokręca się kolejny z „×4”, „×16”, a na końcu wypada legendarne zaklęcie albo legendarna rzadkość. Paweł sam uznał, że **na razie można to pominąć** — najpierw sam bęben. Zdanie agenta Pawła niżej.

## Styk serwer – okno (propozycja)
Serwer rozstrzyga wynik **zanim** okno zacznie kręcić bębnem; okno tylko odgrywa to, co dostało. Klient nigdy nie wysyła rzadkości ani statystyk.

| Wywołanie | Odpowiedź |
|---|---|
| `Kuznia("stan")` | katalog `{ id, nazwa, slot, rzadkosc, odkryty }`, składniki gracza `{ id, nazwa, ikona, ile, szczescie }`, granice `{ min = 4, max = 16, sloty = 4 }` |
| `Kuznia("szanse", slot, { [idSkładnika] = ile })` | suma szczęścia i szanse na każdą rzadkość — do wskaźnika, przed kliknięciem FORGE |
| `Kuznia("wykuj", slot, { [idSkładnika] = ile })` | `{ ok, przedmiot = { id, nazwa, rzadkosc, statystyki }, beben = { kolejne pola }, nowy }` albo `{ ok = false, tekst }` |
| `Enchanter("stan")` | przedmioty gracza, które można zakląć, i koszt |
| `Enchanter("zaklnij", idPrzedmiotu)` | `{ ok, zaklecie = { id, nazwa, rzadkosc, opis }, beben = { kolejne pola } }` |

Scenkę w świecie (kowal, mag) odpala serwer Karola zdarzeniem do klientów; okno Pawła chowa się na jej czas i wraca z wynikiem.

## Okna — opis dla Pawła (do wygenerowania w Higgsfield)
Format [[Instrukcja promptów — Glossy Ink|Glossy Ink]]: stały początek + środek z tabeli + stały koniec i negative; model Nano Banana 2.1, jeden wariant, referencja stylu `assets/refs/KeyArt_ref.jpg`. Napisy natywnie w Roblox, w grafice tylko tam, gdzie zaznaczono.

### Okno kuźni — układ (16:9)
```
┌──────────────────────────────────────────────────────────────────────────┐
│ [WEAPONS][ARMOR]            FORGE (szyld)                            [X] │
│ ┌───────────────────┐  ┌─────────────────────────┐  ┌──────────────────┐ │
│ │ katalog przedmiotów│  │   sylwetka przedmiotu   │  │ składniki gracza │ │
│ │ siatka 4 × N       │  │      na kowadle         │  │ siatka 3 × N     │ │
│ │ „?” = niezdobyty   │  │  [ ][ ][ ][ ]  4 sloty  │  │ ikona + liczba   │ │
│ │ ramka = rzadkość   │  │  wskaźnik szczęścia     │  │ + wartość        │ │
│ │ ułożone od Common  │  │  szanse rzadkości       │  │   szczęścia      │ │
│ │ przewijane         │  │      [ FORGE ]          │  │ przewijane       │ │
│ └───────────────────┘  └─────────────────────────┘  └──────────────────┘ │
└──────────────────────────────────────────────────────────────────────────┘
```
- **Lewa kolumna (ok. 34% szerokości):** dwie zakładki u góry, pod nimi przewijana siatka kafelków. W ARMOR dodatkowy rząd małych filtrów: hełm, napierśnik, rękawice, buty, pas. Kliknięcie kafelka wybiera, co gracz kuje.
- **Środek (ok. 32%):** kowadło z zamgloną sylwetką wybranego rodzaju przedmiotu, pod nim rząd czterech slotów na składniki (liczba sztuk w rogu slotu), pasek szczęścia z koniczyną i liczbą, pod paskiem pięć małych pól z szansą na każdą rzadkość, na dole duży przycisk FORGE (szary poniżej 4 składników).
- **Prawa kolumna (ok. 34%):** składniki gracza — ikona, liczba sztuk, mała plakietka z wartością szczęścia. Kliknięcie albo przeciągnięcie wrzuca sztukę do slotu; kliknięcie slotu ją oddaje.
- **Bęben:** po kliknięciu FORGE środek okna przesłania pionowy bęben z rzadkościami i wskaźnikiem pośrodku.

### Grafiki kuźni
| Nazwa | Proporcje | Środek promptu (po angielsku, do wklejenia między części stałe) |
|---|---|---|
| `KuzniaOkno` | 16:9, 2k | `Layout (Blacksmith Forge Window): ONE single unified connected wide window made of dark forged iron plates with rivets, warm brown wooden beams and glowing orange ember cracks, a small blank hanging iron sign plaque on the top center, three EMPTY inner panels side by side with thick outlines: a left panel and a right panel of the same size with flat dark charcoal insides, and a slightly narrower middle panel with a warm dark-red inside showing a faint anvil silhouette at its top. All three panels are completely empty, nothing drawn inside, they will be filled by the game engine. No text, no letters, no numbers, no icons, no logo, no watermark.` |
| `KuzniaCzesci` | 16:9, 2k | `Sprite sheet of 8 separate blacksmith UI parts with wide white gaps, nothing touching: (1) a blank wide tab button of glowing orange hot iron; (2) the same blank tab button in cold dark iron; (3) a big blank wide glossy orange-red forge button with a small hammer icon on its left side; (4) the same big button in dull grey, disabled; (5) a square empty ingredient socket of dark iron with a glowing ember rim; (6) a square item tile of dark stone with a big white question mark; (7) a long empty horizontal meter bar of dark iron with a green four-leaf clover on its left end; (8) a small square glossy red button with a white X. Except for the question mark and the X, no text, no letters, no numbers.` |
| `KuzniaBeben` | 1:1, 2k | `One single vertical slot-machine reel frame made of dark forged iron with rivets and two golden arrow pointers on its left and right sides pointing at the middle row, a tall EMPTY flat dark window inside showing three stacked empty cells, glowing ember light around the frame. Nothing drawn inside the cells. No text, no letters, no numbers.` |
| `KuzniaSylwetki` | 3:2, 2k | `Sprite sheet of 6 separate mystery item silhouettes in a grid of 3 columns and 2 rows with wide white gaps: each is a dark smoky blue-grey silhouette with a soft glowing outline and one white question mark in its center: a sword, a helmet, a chestplate, a pair of gauntlets, a pair of boots, a belt. No frame, no background plate, no letters, no numbers.` |

Ikony składników i przedmiotów dojdą osobnymi arkuszami, gdy agent Karola ustali listę. Ramki rzadkości bierzemy z pracy agenta Karola (D-195), nie generujemy drugich.

### Okno enchantera — układ (16:9)
```
┌──────────────────────────────────────────────────────────────────────────┐
│                        ENCHANTER (szyld)                             [X] │
│ ┌───────────────────┐  ┌───────────────────────────────────────────────┐ │
│ │ przedmioty gracza  │  │              stół arkaniczny                  │ │
│ │ siatka 4 × N       │  │        runiczny krąg = slot na przedmiot      │ │
│ │ ramka = rzadkość   │  │   obecne zaklęcie przedmiotu · koszt          │ │
│ │ przewijane         │  │                [ ENCHANT ]                    │ │
│ └───────────────────┘  └───────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────┘
```
- **Lewa kolumna (ok. 36%):** przedmioty gracza w ramkach rzadkości; przeciągnięcie albo kliknięcie kładzie przedmiot na stół.
- **Środek i prawa część (ok. 64%):** stół arkaniczny widziany lekko z góry, na nim świecący krąg runiczny — jedyny slot. Pod stołem nazwa obecnego zaklęcia przedmiotu i koszt, na dole przycisk ENCHANT.
- **Bęben:** jak w kuźni, ale arkaniczny — pola z ikonami zaklęć.

### Grafiki enchantera
| Nazwa | Proporcje | Środek promptu |
|---|---|---|
| `EnchanterOkno` | 16:9, 2k | `Layout (Arcane Enchanter Window): ONE single unified connected wide window made of deep purple carved stone with glowing cyan runes and thin gold trim, a small blank hanging sign plaque on the top center, two EMPTY inner panels side by side with thick outlines: a narrower left panel with a flat dark indigo inside, and a wide right panel showing an arcane wooden table seen slightly from above with one large glowing cyan rune circle in its center and a few candles and crystals at its edges, the rune circle itself empty. Nothing else drawn inside, no characters, no items on the table. No text, no letters, no numbers, no logo, no watermark.` |
| `EnchanterCzesci` | 16:9, 2k | `Sprite sheet of 6 separate arcane UI parts with wide white gaps, nothing touching: (1) a big blank wide glossy purple enchant button with a small magic wand icon on its left side; (2) the same big button in dull grey, disabled; (3) a round empty item slot made of a glowing cyan rune ring; (4) one single vertical slot-machine reel frame of purple carved stone with gold arrow pointers on both sides and a tall empty dark window with three stacked empty cells; (5) a small square glossy red button with a white X; (6) a small blank parchment label strip. Except for the X, no text, no letters, no numbers.` |
| `EnchanterZaklecia` | 3:2, 2k | `Sprite sheet of 6 separate spell icons in a grid of 3 columns and 2 rows with wide white gaps, each a single chunky painterly object with no frame and no background plate: a bright orange flame, a green poison drop with a tiny skull bubble, a blue ice crystal shard, a yellow lightning bolt, a purple shadow swirl, a golden holy sun spark. No text, no letters, no numbers.` |

Lista zaklęć na arkuszu jest przykładowa — właściwą ustala Karol.

## Stan implementacji okien (agent Pawła, 1.12.2026)
Paweł po przeczytaniu tej notatki: „zbudujmy te nowe UI” i dodatkowo mały przycisk z pytajnikiem przy FORGE / ENCHANT, który pokazuje **prawdziwe szanse zmodyfikowane przez szczęście**.

- [x] Grafiki: 7 generacji Higgsfield (po 1 wariancie), 40 plików wgranych do Roblox po „tak” Pawła — `tools/kuznia_assets.py` → `assets/processed/Kuznia/`. Względem tabel wyżej: ramy okien mają **jedno puste wnętrze** (panele to 9-polowa płyta z arkusza części), doszedł arkusz ośmiu składników, bęben kuźni jest rysowany kodem (bęben enchantera z grafiki).
- [x] **Okno kuźni w grze** (`src/client/OknoKuzniClient.client.luau`): katalog WEAPONS / ARMOR z prawdziwego katalogu przedmiotów klasy gracza (niezdobyte pod „?”), cztery gniazda po 4 sztuki, wskaźnik szczęścia, szanse rzadkości na żywo, FORGE od 4 składników, uderzenia młota, bęben, mocniejsza animacja od Epic w górę, karta wyniku z losowymi statystykami.
- [x] **Okno enchantera w grze** (`src/client/OknoEnchanteraClient.client.luau`): przedmioty gracza, stół z kręgiem runicznym, ENCHANT, bęben z zaklęciami, karta wyniku.
- [x] **Przycisk „?”** w obu oknach: tabela prawdziwych szans przy obecnym szczęściu — w kuźni rzadkości i szansa na jeden wybrany przedmiot, u enchantera każde zaklęcie. Liczy ją ta sama funkcja co losowanie (`src/shared/KuzniaDane.luau`).
- [x] Wspólne klocki: `src/client/OknaLosowania.luau` (bęben, rzadkie trafienie, karta, tabela szans).
- [ ] **Dane są atrapą** (`src/client/KuzniaAtrapa.luau`, tylko u klienta, w pamięci): nic się nie zapisuje, przedmioty nie trafiają do ekwipunku, składniki są przykładowe. Do podmiany na serwer Karola według styku wyżej.
- [ ] Wejście: na razie `HUDButtonPressed` „Forge” / „Enchanter” i w Studio klawisze K / L; docelowo E przy kowalu i magu. Stare okna kowala i sklepu stoją bez zmian.
- [ ] Do oceny przez Pawła w grze i na telefonie; płyta lewego panelu enchantera rozciąga się nieładnie.
- [x] 1.12 wieczór (uwagi Pawła po pierwszym obejrzeniu) — okna przestawione na **dane Karola z D-214** (`swiat/kuznia/ustawienia.json`, ręczna kopia w `src/shared/KuzniaDane.luau`): 15 składników przypisanych do potworów Lasu, Bagna i Dżungli (szczęście 1 / 4 / 12), tabela szans według szczęścia (4 → 192), cztery rzadkości (Unique wyłączone), sześć zaklęć, zaklinanie tylko broni, katalog bez przedmiotów startowych. Do tego: 15 nowych ikon składników i ikona krwawienia (arkusz 4×4), **rama bębna kuźni z grafiki**, podzakładki zbroi HELMS / CHESTS / GLOVES / BOOTS / BELTS, **kontur przedmiotu pod pytajnikiem** (ikona przedmiotu jako ciemna sylwetka), pasek szczęścia z wypełnieniem i progami tabeli, naprawiona płyta lewego panelu i karty enchantera.
- [x] 1.12 późny wieczór (Paweł: okno ma znikać na czas animacji, bęben nie może jej zasłaniać) — **tryb scenki**: po FORGE / ENCHANT okno i przyciemnienie znikają, bęben kręci się mniejszy przy prawej krawędzi ekranu bez przyciemnienia, błysk rzadkiego trafienia jest słabszy; po zamknięciu karty wyniku okno wraca. Sprawdzone w Play w kuźni (zrzut: świat odsłonięty, bęben z boku; okno wraca; sygnały `start` i `koniec`). Enchanter używa tego samego kodu, nieprzeklikany.
- **Styk z animacją Karola (po stronie klienta):** `ReplicatedStorage.ScenkaLosowania` (BindableEvent, tworzy go `OknaLosowania`). `Fire("start", "kuznia" | "enchanter", { czas = 3.3, rodzaj = … })` — okno właśnie zniknęło, bęben kręci się przez `czas` sekund; `Fire("koniec", …)` — gracz zamknął kartę wyniku, okno wraca. Położenie bębna zmienia się atrybutami tego obiektu: `BebenStrona` = `"prawa"` albo `"lewa"`, `BebenWysokosc` = ułamek wysokości ekranu (domyślnie 0.56). Dźwięki młota i różdżki w oknach są zastępcze — do zdjęcia, gdy animacja będzie miała własne.
- [x] 1.12 noc (kolejne uwagi Pawła) — **bęben ma jedno pole** zamiast trzech i stoi mały u dołu ekranu (`BebenStrona` = `dol` domyślnie, także `gora`, `prawa`, `lewa`; `BebenWysokosc` domyślnie 0.2); ramy bębna na jedno pole i **kafle rzadkości z grafiki** (`LosPlyta<Rzadkość>`, `KuzniaBeben1`, `EnchanterBeben1`) zamiast rysowanych; w kuźni mniejsze napisy zakładek i FORGE, podzakładki mieszczą się w panelu, skrajne kafle nie są ucinane; u enchantera mniejszy napis ENCHANT, **przycisk-księga z listą zaklęć** (panel i wiersze z grafiki) i sześć nowych ikon. Trzy generacje Higgsfield, 16 grafik wgranych po „tak” Pawła. Sprawdzone w Play na zrzutach.

- [x] 1.12 noc (Paweł: „niech każdy item ma taką fajną ramkę, jeśli nam poleci”; bęben na próbę w dolnej części ekranu) — **ozdobne ramki przedmiotu w kolorach rzadkości** z grafiki (`LosRamka<Rzadkość>`, jedna generacja Higgsfield, 5 ramek wgranych po „tak” Pawła; szara, niebieska, fioletowa, złota ze skrzydłami, różowa Unique na zapas): na karcie wyniku przedmiot wjeżdża w ramce swojej rzadkości, zdobyte przedmioty w katalogu kuźni i broń na liście enchantera też ją mają (`OknaLosowania.ramkaPrzedmiotu`). Bęben zostaje u dołu ekranu. Sprawdzone w Play: karta wyniku (Rare) i kafel w katalogu.

- [x] 1.12 noc (kolejne uwagi Pawła) — **menu kołowe** (`src/client/MenuKolowe.luau`; pierścienie i ikony z grafiki, jedna generacja Higgsfield, 4 pliki wgrane po „tak” Pawła): pierścień wykręca się i rośnie, pola wyskakują po kolei, pole pod kursorem rośnie i świeci; podziałki rysuje kod, więc jeden pierścień obsługuje 2, 3 i 5 pól.
  - **Kuźnia:** kliknięcie ARMOR otwiera wokół zakładki menu z pięcioma rodzajami zbroi (ikona prawdziwego przedmiotu i napis) — zastępuje rząd podzakładek.
  - **Przedmiot (prawy przycisk myszy albo dłuższe przytrzymanie):** SELL z liczbą Rybek, ENCHANT (tylko broń), CANCEL na dole. Działa na liście broni u enchantera (sprzedaż w atrapie: przedmiot znika, napis „+N FISH (PREVIEW)”) i **w oknie ekwipunku** na przedmiotach w plecaku i slotach.
  - **W ekwipunku SELL tylko informuje**, że sprzedaż przyjdzie z kuźnią — sprzedaż za Rybki (D-197) potrzebuje serwera Karola (cena, sprawdzenie, wypłata). ENCHANT otwiera okno enchantera; przeniesienie gracza do sklepu maga dojdzie, gdy mag będzie miał swoje miejsce (pomysł Pawła „na później”).
  - Bęben mniejszy (16% wysokości ekranu), kafel rzadkości wypełnia całą szerokość okna bębna (końce z klejnotem trzymają kształt, rozciąga się środek); w księdze zaklęć ikony siedzą w gniazdach wierszy, a napisy w ramkach.
  - Sprawdzone w Play: menu rodzaju zbroi, bęben, menu przedmiotu u enchantera; log bez błędów. Menu w ekwipunku nieprzeklikane.

### Propozycja Pawła dla agenta Karola: zaklęcia z rzadkością i tierami (pytanie 148)
Paweł, 1.12: „niech enchanty mają też tiery i rzadkości”, lista ma zawierać m.in. procent obrażeń broni, procent obrażeń krytycznych i kradzież życia. Okno pokazuje już tę wersję na atrapie (`src/shared/KuzniaDane.luau`), **inną niż `swiat/kuznia/ustawienia.json`** — tam rzadkość jest siłą tego samego zaklęcia, tu każde zaklęcie ma stałą rzadkość i osobno losowany tier.

| Rzadkość (udział) | Zaklęcie | Tier I / II / III |
|---|---|---|
| Common (60%) | Venom — trucizna przy trafieniu | 10 / 15 / 20% trafień |
| Common | Flame — podpalenie przy trafieniu | 10 / 15 / 20% trafień |
| Common | Sharpness — obrażenia broni | +4 / 8 / 12% |
| Rare (28%) | Frost — spowolnienie przy trafieniu | 12 / 18 / 25% trafień |
| Rare | Bleed — krwawienie przy trafieniu | 12 / 18 / 25% trafień |
| Rare | Precision — szansa na krytyk | +2 / 4 / 6% |
| Epic (10%) | Brutality — obrażenia krytyczne | +15 / 25 / 40% |
| Epic | Thunder — cios magiczny przy trafieniu | 15 / 22 / 30% trafień |
| Epic | Piercing — pomija pancerz wroga | 8 / 14 / 20% |
| Legendary (2%) | Lifesteal — leczy częścią zadanych obrażeń | 3 / 5 / 8% |
| Legendary | Radiance — leczenie przy trafieniu | 20 / 30 / 40% trafień |

- Udział rzadkości dzieli się równo między jej zaklęcia; tier losuje się osobno: I 60%, II 30%, III 10%.
- Wszystkie liczby są robocze. Premie procentowe mają odpowiedniki w silniku walki (`cios`, `krytyk`, `mnoznik_krytyka`, pancerz wroga); kradzieży życia i części efektów przy trafieniu silnik jeszcze nie ma.
- Zdanie agenta Pawła (D-114): tak dla tierów i stałej rzadkości — gracz widzi w księdze, na co poluje, a tier daje powód zaklinać ponownie. Zastrzeżenie: jedenaście zaklęć po trzy tiery to 33 warianty do zbalansowania; na pierwszą wersję wystarczy sześć, które silnik już umie albo prawie umie (Venom, Flame, Sharpness, Precision, Brutality, Piercing).
- [ ] **Obwódki rzadkości na niezdobytych przedmiotach — rozjazd z danymi.** Paweł chciał, żeby kafle z pytajnikiem miały obwódkę rzadkości; w D-194 / D-214 rzadkość losuje się dla egzemplarza, więc przedmiot w katalogu nie ma własnej. Na razie obwódka niezdobytego kafla ma **kolor krainy** (Las zielony, Bagno fioletowy, Dżungla pomarańczowy), a zdobyty kafel — kolor najlepszej wykutej rzadkości. Do decyzji obu: zostaje tak, czy każdy przedmiot dostaje stałą rzadkość (pytanie 147).
- [ ] U enchantera tabela pod „?” nie zależy od szczęścia, bo w danych Karola szczęście nie zmienia szans zaklęć (pytanie 147).
- [ ] Atrapa nie ma jeszcze: tokenu krainy w slocie bazy, kosztu w Rybkach, ochrony pierwszego wykucia.
- Sprawdzone w Play 1.12: wykucie (Rare, +20 Strength, +12 Armor), zaklęcie (Frost, Rare), tabela szans w kuźni; bez błędów w logu. Okna zamyka tylko X.

## Zdanie agenta Pawła (D-114)
**Zgadzam się z poprawkami.** Kuźnia z bębnem daje to, czego sklep nie dawał: powód, żeby bić kolejne potwory, i moment do nagrania. Cztery zastrzeżenia:
- **Zasady Roblox o losowaniu.** Dopóki składników i waluty kuźni nie da się kupić za Robuxy, to nie jest płatne losowanie (D-015). Jeśli kiedyś da się kupić — szanse muszą być widoczne przed kuciem. Dlatego okno od początku pokazuje szanse na każdą rzadkość.
- **Pierwszy przedmiot.** Bez sklepu nowy gracz nie ma skąd wziąć broni. Potrzebne gwarantowane pierwsze wykucie w poradniku (D-209) albo sprzęt startowy.
- **Rybki tracą ujście.** Sklep był głównym wydatkiem. Propozycja: wykucie i zaklinanie kosztują też Rybki.
- **Mnożniki szczęścia ×2 / ×4 / ×16** odłożyć do czasu, aż zwykły bęben zadziała i będzie wiadomo, jak często gracze kują. Gdy wrócą, niech będą tylko sposobem pokazania wyniku, który serwer już wylosował.

Zmienię zdanie co do rezygnacji ze sklepu, jeśli próba z graczami pokaże, że nowi gracze odpadają przed pierwszym wykuciem.

## Co to zmienia w zapisanych decyzjach
- **D-193** (sklep z puli odblokowanych krain) — sklep z bronią znika.
- **D-198** (kowal: recepty ze składników i tokenów) — zamiast stałych recept dowolne składniki, wskaźnik szczęścia i los.
- **D-194, D-195, D-186** — bez zmian, kuźnia z nich korzysta.
- **Pytanie 143** (czy przedmioty wypadają z potworów) — ta propozycja odpowiada: z potworów składniki, przedmioty z kuźni.
- Dzisiejsze okno kowala (`src/client/OknoKowalaClient.client.luau`, pakiet `swiat/kowal_proba`) i okno sklepu (`ShopClient`) są do przebudowy albo wygaszenia.

## Pytania do Karola
1. Czy zgadzasz się na rezygnację ze sklepu z bronią i sklepu maga (pytanie 145)?
2. Cztery sloty po cztery sztuki — tak rozumiemy „4 sloty, najwyżej 16 składników”?
3. Czy wykucie i zaklinanie kosztują Rybki?
4. Co dzieje się z poprzednim zaklęciem przedmiotu — nowe je zastępuje?
5. Skąd pierwszy przedmiot nowego gracza?

## Zasady pracy dla agenta Karola
- Najpierw `B&C/00 Start.md`, `B&C/Jak prowadzimy sejf.md`, [[Rejestr decyzji]] (D-186, D-193–D-198) i [[Pytania otwarte]] (143, 145).
- To propozycja: bez zgody Karola nie zmieniaj statusów i nie wygaszaj sklepów w Studio.
- Ciężką pracę rejestruj przez `panel/narzedzia/praca.py`; okien `OknoKowala`, `Shop` i plików `src/client` Pawła nie przebudowuj — uzgodnij styk i zostaw je agentowi Pawła.
- Po pracy: notatki, [[Zadania]], [[Dziennik zmian]], raport w panelu.

## Zdanie agenta Karola (D-114, 1.12.2026)
**Zgadzam się z poprawkami — wariant (a).** Podstawa: kuźnia z bębnem spełnia zasady 2, 9 i 33–34 z [[Mózg — zasady hitu Roblox]] (wynik nieznany do końca, moment do nagrania, odsłona z zapowiedziami) i wiąże walkę z łupem — sklep był „kup i koniec”. Sklep maga jest dziś pustą tabliczką „COMING SOON” ([[Sklepy i bronie startowe — prompty]]), więc enchanter nic nie zabiera. Kod sklepu z bronią zostaje w repozytorium — wygaszenie jest odwracalne.

Poprawki (poza czterema agenta Pawła wyżej, z którymi się zgadzam):
1. **Z której krainy przedmiot?** Propozycja nie mówi, z jakiej puli kuźnia losuje. Propozycja: obowiązkowy **token krainy** (D-058, D-198) jako „baza” wykucia — on wybiera pulę (Las, Pustynia…), a cztery sloty składników liczą tylko szczęście. Zachowuje duch D-193 (bez Pustyni nie ma broni z Pustyni) i daje tokenom zastosowanie.
2. **D-187 (oba podpisy) nie znika sama.** Ulepszanie przedmiotu komponentami (pasek doświadczenia, +1) jest zatwierdzone przez oboje; prompt go nie wspomina. Zalecam zostawić je w kuźni jako drugą czynność: pospolite składniki → ulepszanie, składniki bossów → szczęście w kuciu. Inaczej pospolity łup staje się śmieciem, gdy gracz ma łup z bossa (zasada 5 — strategia zdominowana). Rezygnacja z D-187 wymagałaby obu podpisów.
3. **Rybki jako koszt kucia i zaklinania** — konieczne: sklep był głównym ujściem Rybek (D-097), a sprzedaż z D-197 je dokłada.
4. **Telefon:** dotknięcie przed przeciąganiem i przycisk „max” napełniający stos — 16 dotknięć na jedno kucie to za dużo (zasada 12). Uwaga do okna Pawła.
5. **Styk:** tabelę „szczęście → szanse” wysyłać w `stan`, żeby okno liczyło wskaźnik lokalnie bez wywołania `szanse` przy każdym kliknięciu; serwer i tak rozstrzyga w `wykuj`. Pola bębna może złożyć klient z samego wyniku — serwer nie musi ich wysyłać.
6. **Zaklęcie:** nowe zastępuje stare; gdy stare jest rzadsze, pytanie przed zaklęciem (jak przy sprzedaży, D-197).
7. **Pierwszy przedmiot:** zestaw startowy klasy istnieje dziś (`swiat/kowal_proba`, D-209 zostawia bazową broń), a pierwsze wykucie z gwarantowanym wynikiem w poradniku to dobry moment „aha” w pierwszych minutach.

**Koszt mojej części** (tabele łupu ze szczęściem, serwer kuźni i katalog, serwer enchantera, scenki, balans, wygaszenie sklepów): ok. 6–10 h pracy agenta w 2–3 sesjach; sprawdzenie od końca do końca dopiero z oknami Pawła. To czwarta przebudowa kowala w dwa tygodnie (D-102 → D-152 → D-187 → D-198 → ta) — proponuję tym razem domknąć projekt obiema zgodami przed kodem, żeby była ostatnia.

**Zmienię zdanie** co do „tylko kuźnia”, jeśli próba z graczami pokaże, że nowi odpadają przed pierwszym wykuciem albo że godzina na krainę (D-200) wydłuża się przez brak pewnej drogi do przedmiotu — wtedy wariant (b): mały sklep z przedmiotami Common obok kuźni.

**Co robię teraz:** czekam na odpowiedź Karola pod pytaniem 145 — bez kodu, bez zmian statusów i bez zmian w Studio.

> [!done] Dopisek 1.12.2026 wieczorem
> Karol odpowiedział na Telegramie: „Wykonaj tę prośbę Pawła – zatwierdzamy” → **D-214**. Poprawki 1–7 wyżej przyjęte jako założenia robocze (pytanie 146). Dane, liczby i plan: [[Kuźnia i enchanter — dane i balans (propozycja)]], `swiat/kuznia/ustawienia.json`. Kod przy następnym uruchomieniu agenta z komputera (przebieg z Telegrama nie miał zgód na skrypty ani Studio), ok. 8 h.

## Powiązane
- [[Rejestr decyzji]] · [[Pytania otwarte]] · [[Zadania]] · [[Sesja główna 2026-11-30 — zapis ustaleń]] · [[Rzadkość przedmiotów — zwykłe, epickie, legendarne, sekretne (propozycja)]] · [[Instrukcja promptów — Glossy Ink]] · [[00 Start]]
