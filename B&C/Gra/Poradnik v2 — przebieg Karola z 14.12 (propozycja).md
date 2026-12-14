---
status: propozycja
tags: [gra, poradnik, onboarding, game-design, bc]
źródło: "Karol na czacie z agentem 2026-12-14: „na nas przypada bardzo obszerne zadanie… które musi być najlepsze, bo to jest pierwsze wrażenie całej gry… tutorial… Zaprogramuj coś takiego, zaprojektuj coś takiego do gry. Na razie lokalnie tylko u mnie i potem przedyskutujemy co dalej.”"
---
# Poradnik v2 — przebieg Karola z 14.12 (propozycja)

> [!info] W skrócie
> Karol podał 14.12 cały przebieg pierwszych minut. Król prowadzi nowego gracza: klucz i brama, pierwszy slime, kowal, mag, jajko i zagroda. Wszystko za darmo i ze strzałkami, a na końcu król znika. Budujemy to **tylko w Studio i tylko dla Karola**: bez publikacji i bez wpływu na innych graczy w Team Create. Potem rozmowa na sesji głównej (D-209, D-274). Zastępuje kolejność z [[Poradnik — pierwsze minuty gracza (propozycja)]] — tamte warianty K i A były przed tym przebiegiem.

## Przebieg (słowa Karola w cudzysłowie)
| Krok | Co widzi i robi gracz | Kiedy krok się kończy |
|---|---|---|
| 0. Start | Gracz pojawia się w miasteczku; strzałka i linijka celu: „podejdź do króla” | gracz przy królu |
| 1. Król | Król w jednym zdaniu mówi o porwanej kotce (D-274: ukochana biała kotka króla w koronie, porwał ją zły czarnoksiężnik-kocur; postacie bez imion) i „daje nam klucz, inaczej od samego początku”, brama Lasu otwiera się normalnie (scenka „król daje klucz” jak dziś) | brama otwarta |
| 2. Slime | Strzałka do jednego slime'a 1. poziomu za bramą: „żeby zabić jednego slime'a”; po wygranej gracz dostaje 6 składników slime'a („6 slime'ów od bomby, tylko na potrzeby tutorialu”) i żadnych Rybek | wygrana z tym slime'em |
| 3. Kowal | Strzałka do kowala; wykucie pierwszego przedmiotu z tych składników — za darmo | pierwszy przedmiot wykuty |
| 3b. Ulepszenie | Ta sama kuźnia, zakładka UPGRADE: jedno ulepszenie oceny (tier) tego przedmiotu na kole — za darmo; pudło = następna rolka też darmowa | jeden awans oceny |
| 4. Mag | Strzałka do maga; zaklęcie pierwszego przedmiotu — za darmo | zaklęcie nałożone |
| 4b. Biżuteria | Ten sam mag, zakładka JEWELRY: jedna leśna sakwa (x1) — za darmo; po otwarciu wyskok „znajdziesz ją w COLLECTION, EQUIP” | sakwa otwarta |
| 5. Jajko | Strzałka do jajka; wyklucie pierwszego jajka — za darmo | pierwszy pet |
| 6. Zagroda | Przejście do zagrody; plansza „co dają pety, jak je zakładać i odkładać”, strzałki po oknie petów | gracz przeklikał planszę |
| 6b. Drzewko | Przycisk SKILLS w HUD; pierwszy węzeł drzewka — król daje Diamenty dokładnie na ten zakup | węzeł kupiony |
| 7. Koniec | Król żegna się i znika — „sobie musimy radzić sami” | — |

- **Dopisek Karola (14.12, ten sam dzień):** „Dodaj jeszcze poradnik drzewka, naszyjników oraz ulepszania teir itemów. Zróbmy to sprawnie” — kroki 3b, 4b i 6b w kolejności, w której gracz nie biega tam i z powrotem (ulepszenie przy tym samym kowalu, biżuteria przy tym samym magu, drzewko po zagrodzie). Sakwa daje losową biżuterię (naszyjnik, pierścień albo talizman) — naszyjnika nie da się wymusić bez zmiany w pakiecie biżuterii.

- **Król jako przewodnik:** „podchodzimy obaj” — król czeka przy kolejnym celu (kowal, mag, jajko, zagroda) z wykrzyknikiem i dymkiem, a nie chodzi za graczem (pewniej na telefonie). Po kroku 7 znika z miasteczka.
- **Za darmo i bez nagród:** „Te wszystkie akcje są za darmo. Nie będziemy dostawać żadnych z tego rybek.”
- **Strzałki:** „taki strzałkowy” — strzałka w świecie nad celem i przy krawędzi ekranu, linijka celu u góry, w oknach strzałka na właściwy przycisk.

## Jak to zrobić (plan agenta)
- **Nowy pakiet Karola `swiat/poradnik`** (kontener `Workspace/Poradnik`): dane kroków (teksty po angielsku), serwer (stan kroku gracza w profilu — pakiet `poradnik` przez `StanGracza/Sygnaly/DanePakietu`), klient (strzałki, linijka celu, dymki króla, plansza petów). Wzory: wskazówki celu w `swiat/wskazowki_gry` (strzałka przy przycisku HUD-u, znacznik nad celem) — na czas poradnika wskazówki milkną.
- **Za darmo bez ruszania plików Pawła:** kuźnia (wykucie, zaklęcie) i jajka płacą przez `StanGracza/Sygnaly/WydajZloto`. Serwer stanu (Karol) dostaje „bon” poradnika na jedną akcję (źródło i cel) — wydatek przechodzi z kwotą 0. Rybki się nie pojawiają, więc gracz ich nie dostaje.
- **6 składników slime'a:** po wygranej z poradnikowym slime'em serwer poradnika dodaje je przez kuźnię (dziś haczyk `SterowanieSerwera "daj_skladniki"`, działa tylko w Studio). Do wydania potrzebny będzie zwykły sygnał kuźni (sprawa Pawła — D-275 pozwala mu zmieniać i nasze pliki).
- **Rozpoznanie kroków:** brama — atrybut gracza `BramaOtwarta`; slime — wynik walki z serwera lasu-pasa; kowal i mag — zdarzenie scenki kuźni (`ReplicatedStorage/Kuznia/Scenka`: `miejsce = "kuznia"` / `"enchanter"`) albo profil kuźni; jajko — `PetyLiczba`; zagroda — gracz przy zagrodzie i plansza przeklikana.
- **Tylko u Karola:** pakiet działa tylko w Studio (strażnik jak w innych prototypach). Uruchamia się tylko dla gracza, którego numer konta zapisano w atrybucie kontenera przy budowie (konto, na którym otwarte jest Studio — atrybut tylko w miejscu, nie w repozytorium). Nie wchodzi do wydania ani do publikacji.

## Stan implementacji (14.12.2026, prototyp tylko u Karola, nic nie wysłane na GitHub)
- [x] Pakiet `swiat/poradnik` (kontener `Workspace/Poradnik` w Studio): jedna mechanika kroku w danych (`etapy`: cel, bon, dar, warunek końca, rada) i reguły strzałek w oknach (`okna.wskazowki`); lustro logiki w Pythonie, testy offline (`testy/test_poradnika.py`), próba w Play (`testy/proba_play.py`).
- [x] Tylko u Karola: strażnik Studio, atrybut kontenera `TylkoDlaGracza` (konto z Studio, numer nie trafia do repozytorium), wyłączony w próbach gry ze znacznikiem próby, poza listą wydania (`tools/publikacja_bc.json` → `poza_wydaniem`).
- [x] **Od zera:** atrybut kontenera `Workspace/Poradnik` → `PoradnikOdNowa = true` (domyślnie po budowie) — każde Play zaczyna poradnik od pierwszego kroku, a brama jest zamknięta tylko w pamięci serwera bramy; `false` = postęp z profilu i poradnik tylko raz.
- [x] Za darmo: „bon” w stanie gracza (`swiat/stan_gracza`: jedna akcja ze źródła i na cel z kwotą 0; dla sakwy najwyżej cena jednej sakwy); drzewko płaci Diamentami wprost z atrybutu (plik Pawła), więc zamiast bonu król daje dokładnie koszt pierwszego węzła (nowe źródło nagrody „Poradnik”).
- [x] Zdanie króla o porwanej kotce w scence „król daje klucz” (dla wszystkich graczy, napis w dolnym pasie kinowym przed „TAKE THIS KEY!”); wskazówki celu milkną na czas poradnika (atrybut gracza `PoradnikTrwa`).
- [x] **Próba w Play (14.12, 22:45):** `swiat/poradnik/testy/proba_play.py` — świeży gracz przechodzi cały poradnik za strzałkami (klika dokładnie to, co wskazuje strzałka) — 12/12: scenka króla ze zdaniem o kotce, slime i +6 składników, wykucie, ulepszenie oceny, zaklęcie, sakwa i biżuteria, jajko — wszystko za 0 Rybek; plansza petów, węzeł drzewka z darem Diamentów, pożegnanie i baner, profil `koniec = true`, wskazówki celu wracają, konsola bez błędów. Próba bramy `proba_krola.py --bramy-krain` 16/16. Zrzuty kroków poza repo: folder „Poradnik v2 — próba 2026-12-14” w Obrazach na komputerze Karola.
- [ ] **Do wydania brakuje:** zwykłego sygnału kuźni zamiast haczyków testowych `daj_skladniki` i `daj_tokeny` (sprawa Pawła — `swiat/kuznia`), zgody na bon i dar w stanie gracza, przycisku „pomiń poradnik”, próby na telefonie i zdjęcia blokad „tylko Studio” / „tylko konto Karola”.
- [ ] **Do decyzji Pawła (jego pliki, nie ruszane):** okno kuźni przy rodzaju WEAPON losuje slot broni albo drugiej ręki, więc co drugi nowy gracz wykuwa tarczę, której mag nie zaklnie — prototyp wtedy daje broń od króla (haczyk kuźni `wykuj_ziarno`, tylko Studio); lepiej, żeby pierwsze wykucie było zawsze bronią. Król przy bramie ma imię „King Acorn”, a D-274 mówi o postaciach bez imion (część o grze bez podpisu).
- [ ] **Uwagi z budowy:** koło ocen w kuźni sprawdza Rybki na rolkę przed płatnością (plik Pawła), więc ulepszenie za darmo działa, gdy gracz ma co najmniej 15 Rybek — po walce ze slime'em ma ich 16–24; Rybki z samej walki zostają (poradnik nie daje żadnych); jajko stoi w Lesie, a zagroda w zachodniej części miasteczka — najdłuższy marsz w poradniku.

## Do rozmowy przed wydaniem
- Prolog z przegraną w sali tronowej czarnoksiężnika (D-274, film „Zero to Hero”) — przed krokiem 0 czy później.
- Na telefonie: rozmiar dymków i planszy, czas na każdy krok, przycisk „pomiń poradnik” dla drugiego konta.
- Pomiar: ilu graczy kończy każdy krok (zdarzenia lejka) — po wydaniu.

## Powiązane
- [[Poradnik — pierwsze minuty gracza (propozycja)]] · [[Rejestr decyzji]] (D-209, D-274, D-275) · [[Seria z historią — Zamknięte bramy (propozycja)]] · [[Pytania otwarte]]
