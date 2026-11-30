---
status: propozycja
tags: [produkcja, przegląd, raport, ocena]
źródło: "Karol 2026-11-30: „Mamy dużo tokenów. Odpalam ci Fabla z celu przeglądu całej gry, przerobieniu bugów i niedociągnięć UI i logiki. Możesz się popisać tutaj. Oceń obiektywnie gre”; przegląd agenta Karola: granie w Play, cztery przeglądy kodu (serwer, UI, walka, świat), testy offline i próby w Studio"
---
# Przegląd gry 2026-11-30 — błędy, poprawki i ocena

> [!info] Dla kogo i jak czytać
> Dla Karola i Pawła oraz ich Claude Code. Na górze ocena i to, co dalej. Niżej: co naprawione i co zostało, z podziałem na właściciela pliku. **Plików Pawła nie zmieniałem** — jego punkty są tylko opisane. Ocena to opinia agenta (karta z [[Karta oceny pomysłu]]), nie decyzja.

## 1. Ocena gry (agent, 30.11)
| # | Kryterium | Ocena 0–3 | Dlaczego |
|---|---|---|---|
| 1 | Jedno zdanie | 1 | Świat kotów, ale w walce rycerz-człowiek; „Shield & Sword” z młotem w ręku. Trudno powiedzieć w sekundę, o czym jest gra. |
| 2 | Pierwsze 10 sekund | 1 | Ekran wczytywania, wybór klasy, wybór rasy, scenka z królem. Pierwsza walka po ok. minucie. |
| 3 | Hak ciekawości | 2 | Jajka z losowym petem, łup z potworów, zamknięte krainy z kłódką. |
| 4 | Głębia | 2 | Klasy, statystyki, trening, zestawy, kowal, drzewko. Drzewko nie działa jeszcze w walce (pytanie 119). |
| 5 | Inni gracze | 0 | Brak handlu, drużyn, wspólnej walki i rankingów. Gracze grają obok siebie. |
| 6 | Pokazanie się | 1 | Pet chodzi za graczem, stroje są. Poziomu ani rzadkich zdobyczy nie widać z daleka. |
| 7 | Moment do nagrania | 2 | Rzut klucza przez króla, przelot w chmurach z najazdem na krainę, konfetti awansu. |
| 8 | Powód powrotu | 2 | Questy dzienne (od 30.11 zapisane w profilu), trening AFK, jajka. Brak wydarzeń czasowych. |
| 9 | Trend | 1 | Auto-walka RPG z petami — popularne, ale bez własnego wyróżnika widocznego na miniaturze. |
| 10 | Koszt dla nas | 2 | Większość systemów już stoi; brakuje spięcia i porządków. |
| | **Suma** | **14 / 30** | Według karty: „popraw pomysł”, zanim dokładamy systemy. |

**Mocne strony:** porządna inżynieria (testy offline, silnik walki zgodny z kalkulatorem 592/592, próby w Studio), dopracowane chwile pokazowe (Teleport w chmurach, brama z kłódką, płaski styl z kreską), dużo treści (3 krainy, 15 potworów, 119 ikon przedmiotów).

**Słabe strony:**
- **Gra nie zarabia.** W kodzie nie ma ani jednego zakupu za Robuxy (rasy premium i wzmacniacze treningu czekają na osobną decyzję).
- **Nie ma gry z innymi.** To największa luka względem celu „viral”.
- **Niespójność:** resztki po polsku, człowiek w walce i koty w świecie, statystyki w ekwipunku inne niż w walce, martwy przycisk SHOP.
- **Za dużo systemów naraz** (kowal, trening, Mistrz Gier, pety, jajka, zabawki, stroje, questy, drzewko). Żaden nie jest jeszcze domknięty od wejścia do nagrody.

**Co bym zrobił najpierw (propozycja agenta, kolejność):**
1. **Porządki widoczne dla gracza** (1–2 dni):
   - przycisk SHOP;
   - jedne statystyki w ekwipunku i w walce;
   - stare polskie napisy;
   - panel „ANIMACJE (podgląd)” schowany przed graczami;
   - kontenery podglądów usunięte z `Workspace`.
2. **Krótszy start:** pierwsza walka w 10–20 s (np. potwór pod bramą), wybór rasy później.
3. **Pierwszy zakup za Robuxy:**
   - najtańszy test to wzmacniacz treningu albo slot peta;
   - dopisek pod pytaniem 12 w [[Pytania otwarte]].
4. **Jedna rzecz z innymi graczami**, np. wspólna walka ze Strażnikiem albo ranking poziomów na placu.
5. **Rozstrzygnąć koty czy ludzie** (pytanie 111, D-145) — od tego zależy miniatura i „jedno zdanie”.

**Zmienię zdanie, jeśli:** 5–10 dzieci zagra 10 minut na telefonie i bez podpowiedzi wróci następnego dnia — wtedy porządki ważniejsze niż społeczność.

## 2. Naprawione 30.11 (pliki Karola i `src` bez właściciela Pawła; wgrane do Studio, sprawdzone)
**Questy** (`src/server/Questy.server.luau`, `src/client/OknoQuestowClient.client.luau`):
- stan questów w profilu gracza (pakiet „questy”) — wcześniej po ponownym wejściu osiągnięcia dało się odebrać jeszcze raz;
- „Win fights” liczy tylko wygrane (sygnał `WynikWalki` krain); wcześniej liczył przegrane, a wygraną z awansem dwa razy;
- odbiór czeka na wczytanie profilu;
- nagroda bez premii peta i Kowala (nowe polecenie stanu gracza „nagroda”);
- podpowiedzi okna po angielsku.

**Awans i stan gracza** (`swiat/stan_gracza`, `src/client/AwansClient.client.luau`):
- jeden baner awansu po angielsku, wcześniej dwa, w tym polski;
- komunikaty kary, punktów i Strażnika po angielsku;
- trening nie przekracza limitu statystyki;
- błąd zapisu ustawia atrybut `StanGraczaZapisBlad` i ostrzega;
- dane pakietów do 600 znaków.

**Walka w krainach** (`SerwerPotworow`):
- odmowa walki, gdy stan gracza nie jest gotowy albo nie ma bohatera — wcześniej walka szła bez nagrody.

**Brama krain i pas** (`KlientBramKrain`, `KlientPasa`):
- baner bramy i rzut klucza tylko przy bramie;
- pokonany Strażnik daleko od bramy otwiera ją od razu.

**Scenki** (`KotScenki`, `ScenkaBramy`):
- na czas scenki wyłączone podpowiedzi E i przyciski dotykowe;
- kamera wraca do gracza.

**Teleport:** odmowa w trakcie treningu AFK i scenki („postac_zajeta”); wcześniej postać zostawała przyklejona w krainie.

**Cutscenka biomu:** nie startuje w trakcie treningu.

**Pety:** limit zapytań „czekaj” (8 na sekundę), które spamowały serwer.

**Na telefon:**
- większe podpowiedzi E;
- okno wskazówek dopasowane do małego ekranu.

**Inne:**
- kolory treningu (krytyk, blok, unik);
- zabawki odrzucają pozycje spoza mapy;
- katalog dźwięków;
- testy: symulacja przejścia gry, stroje, cutscenka.

**Sprawdzone:**
- testy offline wszystkich zmienionych pakietów przechodzą;
- Play: jedna wygrana daje „Win fights 1/5” i zapis questów w profilu, jeden baner LEVEL UP, Teleport odmawia w trakcie treningu;
- próby: Teleport 6/6, punkty krain 8/8, król i bramy krain 12/12, zapis profilu bez błędów;
- próba pasa lasu ma dwa nieaktualne punkty (brama z kluczem od 29.11) — zadanie w [[Zadania]].

## 3. Do zrobienia u Pawła (jego pliki — nie ruszałem)
1. **Przycisk SHOP w HUD nic nie robi:** `HUDButtonPressed("Shop")` nie ma odbiorcy w `ShopClient`.
2. **Ekwipunek pokazuje inne statystyki niż walka** (np. HP 108 i 374). INT i DEX mają ten sam podpis „DEF”. Ekwipunek liczy się tylko po stronie klienta.
3. **Ekran wczytywania:** polski tekst i nieaktualna wskazówka o Twierdzy i dropperach (`tools/studio/build_loading_screen.luau`).
4. **Polskie podpowiedzi przy jajkach** („Kup jajko”, `JajkoKorowe`).
5. **Panel „ANIMACJE (podgląd)” widoczny dla graczy** (`KotRasySwiatClient`).
6. **Wybór klasy i rasy:**
   - Wojownik opisany jako „Shield & Sword”, a trzyma młot;
   - brak powrotu z rasy do klasy.
7. **Telefon:**
   - przyciski i teksty 13–30 px;
   - drzewko umiejętności się nie mieści;
   - czat zasłania panel gracza;
   - dwa okna naraz z tym samym DisplayOrder.
8. **Pad nieobsługiwany** w oknach UI.
9. **MistrzGier powinien płacić poleceniem „nagroda”**, jak questy. „przyznaj” dolicza premię peta i Kowala oraz licznik walk.
10. **Drzewko pozwala wydawać punkty przed wczytaniem profilu** (zgłoszenie agenta, niesprawdzone w Play).
11. **Brak paska XP w HUD.**

## 4. Do zrobienia u Karola (zgłoszenia agentów przeglądu, niesprawdzone w Play)
- **Zapis profilu:**
  - blokada sesji przy każdym wejściu;
  - wyścig przy wyjściu;
  - gra na pustym profilu, gdy blokada jest zajęta (ryzyko nadpisania).
  - Do sprawdzenia w `swiat/stan_gracza` przed premierą.
- **Kolejność rzeczy w trakcie wczytywania profilu:**
  - trening AFK w trakcie wczytywania;
  - flaga Strażnika zapisana przed Diamentami;
  - płatne ulepszenie u Kowala niezapisane od razu;
  - ranga Kowala liczona z różnicy żetonów.
- **Walka:** klient czeka na odpowiedź serwera bez limitu czasu (`InvokeServer`).
- **Kontenery podglądów w `Workspace`:**
  - `TestPostaci`, `LasLowPolyPodglad`, `KotyZestawyPodglad`, `PetyBagnaPodglad`, `JajkaBiomowPodglad`, `FigmaTest`;
  - trafiają do graczy, a `KotyZestawyPodglad` zasypuje konsolę błędami tekstury `rbxassetid://5`.
  - Propozycja: przenieść je do `ServerStorage` (odwracalne) — pytanie 138.
- **Stary katalog:** 59 z 80 przedmiotów Wojownika u kowala ma polskie nazwy i nie ma ikon. Naprawią to zestawy Wojownika i D-182.
- **„Coming soon”** na Twierdzy i Lochu, zasięg podpowiedzi treningu 4,5 studa.

## Powiązane
- [[Zadania]] · [[Dziennik zmian]] · [[Pytania otwarte]] · [[Karta oceny pomysłu]] · [[Mózg — zasady hitu Roblox]]
