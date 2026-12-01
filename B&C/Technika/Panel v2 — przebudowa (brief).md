---
status: propozycja
tags: [panel, technika, przebudowa, brief]
źródło: "Karol 2026-12-01 na czacie (dyktowane, sesja marketingowa): wymagania do całkowitej przebudowy panelu; uporządkował i ocenił Claude Code (D-114). Praca ma iść w OSOBNEJ rozmowie."
---
# Panel v2 — przebudowa (brief)

> [!info] W skrócie
> Karol chce przebudować panel od nowa: **jeden ekran zamiast zakładek** (klik w kafel robi płynne przybliżenie), stały adres dostępny zawsze z telefonu i komputera, agent Pawła podłączony do panelu przez MCP, lepsza Sesja, a później agent głosowy jako trzeci uczestnik rozmowy. To jest brief dla **osobnej rozmowy** Claude Code — tu nic nie jest jeszcze zbudowane ani zatwierdzone. Polecenie startowe jest na końcu.

> [!success] Rozstrzygnięte 1.12 wieczorem (D-217, podpis Karola; potwierdzenie Pawła czeka)
> - **Adres:** teraz stały link do panelu na komputerze Karola, docelowo ekran w chmurze z pomocnikiem na komputerze każdej osoby.
> - **Kolejność:** teraz porządki i nowy jeden ekran; pytania w Sesji, połączenie dla agenta Pawła, analityka marketingu i agent głosowy po premierze gry.
> - **Technologia:** czysty JavaScript, bez kroku budowania.
> - **Makieta:** układ przyjęty — sześć pokojów (Dziś, Do obejrzenia, Sesja, Wytwórnia, Plan gry, Marketing), klik przybliża pokój; wygląd jeszcze oceniany. Zakładka Pytania znika z nawigacji, ale do czasu „pytań w Sesji” jej treść otwiera się z pokoju Dziś.

> [!question] Uwagi Karola po makiecie, 1.12 późnym wieczorem (propozycja D-220, pytania 151 i 152)
> - **Pięć pokojów:** „Do obejrzenia” znika; raporty i pytania prowadzi agent w Sesji — zaczyna rozmowę, pokazuje zdjęcia, pyta po kolei, a akceptacja działa kliknięciem albo słowem „akceptujemy”.
> - **Dziś** obrazami zamiast tekstu; **Plan gry** jako harmonogram z terminami (wymaga dat, których zadania dziś nie mają).
> - **Serwer:** panel zawsze włączony, bez komputera Karola i bez kupowania domeny — zmienia wybór „stały link teraz”; droga do wyboru w pytaniu 151.
> - Styl neonowy może zostać; marketing wygląda dobrze.

> [!success] Stan budowy, 1.12 późną nocą
> Pierwsza działająca wersja nowego ekranu jest pod adresem panelu z końcówką `/v2.html` (stary panel działa obok bez zmian). Opis plików i tras: `panel/README.md`, sekcja „Panel v2 — jeden ekran”. Terminy do wykresu: [[Harmonogram]] (propozycja). Kolejne kroki: ocena Karola, stały adres na Cloudflare (ekran do czytania), potem szybki zapis mowy i głos agenta.

## Wymagania Karola (jego słowa, uporządkowane)
**1. Jeden ekran, bez zakładek**
- Cały panel to jedna duża płaszczyzna widoczna „na jeden rzut oka”; kliknięcie w obszar robi czyste przybliżenie do niego.
- **Prawy górny róg: Sesja.** **Lewy górny róg: podstawowe wskaźniki** — ile pytań czeka, co jest na dziś, co się zrobiło od ostatniego logowania, co się teraz robi.
- **Prawy dolny róg: Marketing** — osiągi z naszych kont (co wychodzi wiralem, głębsza analityka) i generowanie treści; ma z niego korzystać także Paweł.
- Gdzieś na ekranie: **Wytwórnia** (pomysły na gry, nie tylko B&C; jej silnik też do przebudowy) i **kto jest teraz w panelu**.

**2. Co wyrzucić**
- Na razie niepotrzebne: Ustawienia, Sieć, Agent, Podgląd. Zostają: Sesja i Pulpit (jako ten jeden ekran).
- **Zakładka Pytania znika** — na pytania odpowiadamy w Sesji, rozmową; ręczne wpisanie odpowiedzi zostaje jako opcja.

**3. Stały adres**
- Panel ma stać „na Cloudflare”, dostępny w każdej chwili z telefonu i komputera, bez wysyłania Pawłowi nowego linku.

**4. Agent Pawła**
- Paweł podłącza do panelu **swojego** Claude'a (przez MCP) i pracuje na żywo, razem z repozytorium na GitHubie — nie wszystko ma wykonywać agent Karola na komputerze Karola.
- Paweł też ma Higgsfield i Claude Code, więc ma móc generować w panelu to samo co Karol (także marketing).

**5. Sesja**
- Transkrypcja na żywo szybsza i lepiej wyłapywana; notatki agenta szybsze i celniejsze.
- **Agenda i pytania to to samo:** odpowiedź w rozmowie ma zdejmować pytanie z listy. Wybór tematu sesji zostaje.

**6. Później: agent głosowy w sesji**
- Do rozmowy Karola i Pawła dołącza trzeci uczestnik — agent mówiący głosem. Wtrąca się: „nie zgadzam się, to przeczy decyzji…”, „a może spróbujcie…”, podsuwa pomysły, gdy utkną.
- Włącznik odpowiedzi agenta (transkrypcja idzie zawsze). Wzór: rozmowa z agentem w projekcie Saga Studio Karola — sama rozmowa, bez wyskakujących okien.

**7. Jaśniejsza komunikacja panelu**
- Bez gołych numerów. Zamiast „Nagroda za pełny Index i sens Indexu (pytanie 141, D-208)” — zdanie po ludzku, co to jest i czego dotyczy; numer najwyżej drobno na końcu.

**8. Narzędzia do budowy**
- 21st.dev (połączenie MCP dodane 1.12) i skill `ui-ux-pro-max` — opis w [[Narzędzia do interfejsu — 21st.dev i UI UX Pro Max]].

## Ocena agenta (D-114): zgadzam się z poprawkami
Kierunek rozwiązuje prawdziwe kłopoty: link tunelu zmienia się po każdym restarcie, Paweł zależy od komputera Karola, zakładek jest za dużo, a etykiety są niezrozumiałe. Trzy rzeczy trzeba rozstrzygnąć, zanim ruszy budowa:

1. **„Postawić na Cloudflare” — co dokładnie.** Dzisiejszy panel to program na komputerze Karola: czyta i zapisuje pliki sejfu na dysku, steruje Roblox Studio, montuje klipy, transkrybuje rozmowy lokalnie. Do wyboru:
   - **(a) Stały adres przez nazwany tunel Cloudflare** (potrzebna własna domena): link się nie zmienia, ale panel działa tylko, gdy komputer Karola jest włączony. Praca: godziny.
   - **(b) Panel w chmurze, dane w repozytorium GitHub:** działa zawsze, także bez komputera Karola. Wymaga przepisania zapisu sejfu na GitHuba, logowania osób i osobnego miejsca na media; Studio, montaż i transkrypcja nadal potrzebują komputera. Praca: tygodnie.
   - **(c) Hybryda:** ekran w chmurze + mały pomocnik na komputerze każdej osoby (Karol, Paweł). Pomocnik to właśnie „agent Pawła u Pawła” — daje punkt 4 bez przenoszenia wszystkiego do chmury.
   - Zalecam **(a) od razu, (c) jako cel**.
2. **Kolejność.** Gra ma roboczą premierę ok. 5–6.12 (D-210), a pełna przebudowa z agentem głosowym to tygodnie pracy i miliony tokenów. Zalecam etapy, z których każdy da się używać:
   - **Etap 0 (1–2 wieczory):** ukrycie zbędnych zakładek, ludzkie etykiety zamiast numerów, stały adres (a).
   - **Etap 1:** jeden ekran z przybliżaniem; Sesja z pytaniami w środku.
   - **Etap 2:** połączenie MCP panelu dla agenta Pawła.
   - **Etap 3:** analityka marketingu. **Etap 4:** agent głosowy.
3. **Technologia ekranu.** Gotowe komponenty z 21st.dev są pisane w React + Tailwind (shadcn) i wymagają kroku budowania. Dzisiejszy panel jest celowo bez zależności i bez budowania (`panel/README.md`). Do wyboru: przejść na React (ładniej i szybciej z gotowych klocków, koniec zasady „bez zależności”) albo zostać przy czystym JavaScripcie i brać z 21st.dev tylko wzory wyglądu.

Zmienię zdanie co do kolejności, jeśli premiera gry przesunie się o tygodnie albo Karol uzna, że panel blokuje pracę z Pawłem bardziej niż brakujące części gry.

## Co już jest (żeby nie budować od zera)
- Serwer (`panel/serwer.py`) i moduły w `panel/bc/`: `sesje` (rozmowa, transkrypcja, agenda), `zapis` (zapis do sejfu z podpisem), `wytwornia`, `marketing` + `postiz` (kolejka klipów, D-215), `prace` (co się teraz robi), `obecnosc` (kto jest w panelu), `gry` (podział na gry), `telegram`, `gitsync`.
- Ekran: `panel/static/app.js` (lista zakładek `WIDOKI`), widoki w `panel/static/widoki/`. Ukrycie zakładki to usunięcie wpisu z `WIDOKI` — kod widoku może zostać.
- Opis działania: `panel/README.md`, [[Panel zespołu]].

## Polecenie startowe do nowej rozmowy
> Przebudowa panelu (Panel v2). Przeczytaj `B&C/Technika/Panel v2 — przebudowa (brief).md` i `B&C/Technika/Narzędzia do interfejsu — 21st.dev i UI UX Pro Max.md`, potem `panel/README.md`. Użyj skilla `ui-ux-pro-max` i połączenia 21st.dev. Zacznij w trybie planowania: zadaj mi pytania z sekcji „Ocena agenta” (hosting a/b/c, kolejność etapów, React czy czysty JavaScript), pokaż makietę jednego ekranu i dopiero potem buduj.

## Powiązane
- [[Panel zespołu]] · [[Narzędzia do interfejsu — 21st.dev i UI UX Pro Max]] · [[Studio marketingowe — plan]] · [[00 Wytwórnia pomysłów]] · [[Sesje główne]] · [[Rejestr decyzji]] · [[Pytania otwarte]]
