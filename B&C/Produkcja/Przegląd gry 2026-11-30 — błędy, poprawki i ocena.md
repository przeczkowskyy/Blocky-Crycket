---
status: propozycja
tags: [produkcja, przegląd, raport]
źródło: "Karol 2026-11-30: „Mamy dużo tokenów. Odpalam ci Fabla z celu przeglądu całej gry, przerobieniu bugów i niedociągnięć UI i logiki. Możesz się popisać tutaj. Oceń obiektywnie gre”; przegląd agenta Karola: granie w Play, cztery przeglądy kodu (serwer, UI, walka, świat), testy offline i próby w Studio"
---
# Przegląd gry 2026-11-30 — błędy, poprawki i ocena

> [!info] Dla kogo i jak czytać
> Dla Karola i Pawła oraz ich Claude Code. Co naprawione i co zostało, z podziałem na właściciela pliku. **Plików Pawła nie zmieniałem** — jego punkty są tylko opisane. Oceny gry tu nie ma: Karol ją odłożył do czasu, aż gra będzie skończona.

## 1. Ocena gry — odłożona
> [!note] Karol 30.11.2026
> „Nie rób oceny gry teraz - jeszcze nie jest skończona”. Ocenę agenta (karta 0–3, mocne i słabe strony, proponowana kolejność prac) zdjąłem z tej notatki i z raportu w panelu. Wrócimy do niej przy gotowej wersji gry; dawna treść jest w historii repozytorium.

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
