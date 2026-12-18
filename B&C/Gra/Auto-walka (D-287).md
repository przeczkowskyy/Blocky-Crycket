---
status: propozycja
tags: [gra, walka, auto-walka, drzewko, monetyzacja]
źródło: "D-287 (Karol 16.12.2026, zatwierdzona; pytanie 209 wariant a), zmieniona przez D-291 (Karol 16.12.2026, zatwierdzona); wykonanie i szczegóły oznaczone niżej jako robocze — agent Karola 16.12.2026"
---
# Auto-walka (D-287)

> [!info] Co to jest
> Wykonanie części „auto-walka” decyzji D-287 z [[Rejestr decyzji]]. Sama decyzja jest zatwierdzona (Karol 16.12): odblokowanie węzłem drzewka po pierwszym Strażniku (seria 20 walk) albo płatną przepustką (seria bez limitu), bez pomijania walk, stop po przegranej i przy pełnym plecaku, nigdy Strażnik, pierwsze 5 wygranych z każdym gatunkiem ręcznie. **Szczegóły z sekcji „Robocze” wybrał agent** — do potwierdzenia albo zmiany przez Karola lub Pawła.

> [!warning] Od D-291 (Karol 16.12.2026, po południu)
> Auto-walka **tylko z przepustką AUTO PASS** za Robuxy — heksa AUTO FIGHT w drzewku i serii 20 walk już nie ma. **Pomijanie walk w krainach tylko z przepustką SKIP PASS.** Drzewko daje **tempo walki ×2 → ×3 → ×4**. Składnik ma **limit 99 sztuk**. Opis wykonania niżej, w sekcji „D-291 w grze”; punkt 1 z listy niżej jest nieaktualny.

## Jak to działa w grze
1. ~~**Odblokowanie.** W drzewku (zakładka PLAYER) jest heks **AUTO FIGHT** tuż nad HERO. Da się go kupić dopiero po pokonaniu Strażnika Gaju (atrybut `PokonalStraznikaLasu`); wcześniej okno drzewka pokazuje na czerwono „BEAT THE GROVE GUARDIAN”. Daje serię **20 walk**. Koszt jak każdy heks pierwszego pierścienia: 15 Diamentów.~~ (usunięte, D-291)
2. **Przepustka AUTO PASS** daje serię bez limitu, także przed Strażnikiem — od D-291 jedyna droga do auto-walki. Od 18.12 to prawdziwy Game Pass w sklepie (249 R$, cena robocza — [[Sklep za Robuxy — lista i ceny (propozycja)]]); stuknięcie zablokowanego AUTO otwiera okno zakupu.
3. **Przycisk AUTO** pojawia się, gdy postać stoi w krainie z potworami (Las, Bagno, Dżungla), u góry po prawej (w walce schodzi na środek prawej krawędzi, bo u góry stoi karta wroga). Stuknięcie włącza i wyłącza serię. W serii napis „AUTO 7/∞”, przycisk lekko pulsuje i zostaje na ekranie także w walce. Zablokowany przycisk ma kłódkę, a po stuknięciu dymek, jak go odblokować.
4. **Seria.** Postać sama podchodzi do najbliższego wolnego potwora i zaczyna walkę. Walka gra się normalnie, w tempie wybranym przez gracza (od D-291 ×1–×4, tyle, ile odblokował w drzewku); POMIŃ jest w serii wyłączone. Okno wyniku zamyka się samo.
5. **Kiedy seria staje:** po przegranej; gdy gracz stuknie AUTO; gdy w pobliżu nie ma żadnego potwora, z którym wolno walczyć (powód w dymku: brak potworów, za mało własnych wygranych albo pełny plecak); gdy gracz wyjdzie z krainy.
6. **Nigdy Strażnik** — klient go nie wybiera, a serwer odrzuca walkę z serii ze Strażnikiem.
7. ~~**5 własnych wygranych z gatunkiem** — dopiero wtedy seria walczy z tym gatunkiem.~~ Od 19.12 (D-303, auto-akcept nocny) z AUTO PASS seria walczy od pierwszej walki z każdym gatunkiem; Strażnicy dalej tylko ręcznie. Licznik wygranych zostaje w zapisie gracza (próg `WYGRANYCH_DO_AUTO = 0`).

## Robocze (agent, do potwierdzenia)
- **„Pełny plecak”** = składnik danego gatunku doszedł do limitu kuźni (od D-291: 99 sztuk). Taki gatunek seria pomija, a gdy nie zostaje żaden cel, staje z powodem „ingredient bag is full”. Osobnej pojemności plecaka gra nie ma (pytanie 237 rozstrzygnięte: wariant c, D-291).
- **Wygrane sprzed 16.12 się nie liczą:** gra wcześniej nie liczyła wygranych z gatunkami, więc każdy gracz robi swoje 5 od dnia wdrożenia.
- Cel szukany do 90 studs od postaci; 12 s bez celu = koniec serii; postać idzie do celu najwyżej 7 s (potem inny cel); okno wyniku zamyka się po 1,2 s; seria staje 4 s po wyjściu z krainy.
- ~~AUTO PASS jest w danych sklepu poza oknem sklepu (`SklepRobuxDane.Wkrotce`)~~ — od 18.12 w oknie sklepu jako Game Pass, cena robocza 249 R$ z wariantu (b).

## D-291 w grze (agent Karola 16.12.2026)
1. **Auto-walka tylko z AUTO PASS.** Heks AUTO FIGHT zniknął z drzewka. Serwer serii odblokowuje auto-walkę wyłącznie atrybutem gracza `AutoPass` — seria bez limitu, zasady stopu jak wyżej. Zablokowany przycisk AUTO ma kłódkę, a po stuknięciu dymek „AUTO FIGHT needs the AUTO PASS!” i okno zakupu Roblox (do 18.12: „Coming soon to the shop!”).
2. **Pomijanie walk tylko z SKIP PASS.** Walkę z krainy (Las, Bagno, Dżungla) pomija tylko gracz z atrybutem `SkipPass`. Bez przepustki serwer odmawia z powodem „brak_przepustki”, a przycisku SKIP w walce nie ma. Spacja pokazuje wtedy krótko „SKIP NEEDS THE SKIP PASS”. Dalej obowiązuje D-078: pierwszej walki z gatunkiem nie da się pominąć nawet z przepustką. Tablica prototypu walki w Studio (bez łupu) zostaje bez zmian. Poradnik nie korzysta z pomijania walk.
3. **Tempo ×1 / ×2 / ×3 / ×4 z drzewka.** W miejscu AUTO FIGHT, w gałęzi Income nad HERO, stoją trzy heksy BATTLE SPEED x2 → x3 → x4 po kolei, za 15, 20 i 25 Diamentów. Pierwszy jest tani i blisko startu.
   - Przełącznik tempa w walce pokazuje tylko odblokowane tempa; przy samym ×1 nie ma go wcale.
   - Wybór tempa zostaje do końca sesji gry.
   - Serwer krain liczy blokadę gracza i zajętość potwora dla najszybszego tempa, jakie gracz odblokował (`walka.czas / tempo`); bez węzłów to pełny czas ×1.
   - Stan gracza pokazuje łup najpóźniej po `czas / tempo + 6 s`, jeśli klient nie zgłosi końca walki.
4. **Limit 99 sztuk składnika** (pytanie 237 c, ustawienie kuźni `skladnikMaks`). Seria auto-walki omija pełny gatunek, tak jak dotąd.
   - **Nadmiar w zwykłej walce (robocze, agent):** do plecaka trafia tyle, ile się mieści, a reszta przepada. Karta wyniku pokazuje kafel składnika z podpisem **BAG FULL** na czerwono, a gdy nic się nie zmieściło, w miejscu liczby jest „MAX”.
   - Kuźnia ustawia wtedy atrybut gracza `PlecakPelny`.
   - Zapis z dawnych prób z więcej niż 99 sztukami jest przycinany do 99, nie wyrzucany.
   - Łup, który czeka w kolejce, bo kuźnia akurat wykuwa, też jest przycinany, ale bez napisu.
5. **Przepustki w kodzie.** `src/server/Przepustki.server.luau` czyta z `SklepRobuxDane` pozycje z polem `atrybut` i ustawia atrybut, gdy gracz ma Game Pass albo go kupi.
   - Pozycje AUTO PASS (`AutoPass`) i SKIP PASS (`SkipPass`, cena robocza 149 R$, ikona `HexSkipFight`) są w `SklepRobuxDane.Wkrotce`, jeszcze bez Game Passów (D-288).
   - Dziś przepustki włącza tylko próba w Studio.
   - Forma SKIP PASS (karnet czy jednorazowo) — przy cenniku sklepu, pytanie 236.

## Technika
- Serwer serii: `src/server/AutoWalka.server.luau` — atrybuty gracza `AutoWalka`, `AutoLicznik`, `AutoLimit`, `AutoPowod`, `AutoDostepna`, `AutoGatunki`, `AutoPelne`; zdalna funkcja `ReplicatedStorage/AutoWalkaZdalna` („start”, „stop”); sygnał `ServerStorage/AutoWalka/Sprawdz` dla serwera potworów; licznik wygranych w pakiecie zapisu `autowalka`. Przepustka: gdy `produkt` w `SklepRobuxDane` dostanie numer Game Passa, serwer sam sprawdzi posiadanie i zakup.
- Serwer potworów (`swiat/las_potwory/zrodla/SerwerPotworow.server.luau`, kontrola 6b): walka z polem `auto = true` przechodzi przez `Sprawdz`; nigdy Strażnik. Sygnał `WynikWalki` niesie `auto`.
- Klient potworów (`KlientPotworow.client.luau`): prowadzi postać do celu i prosi o walkę z flagą auto; nic nie wysyła do serwera sam — koniec serii zgłasza przyciskowi lokalnym atrybutem `AutoKoniecKlienta`.
- Przycisk: `src/client/AutoWalkaClient.client.luau`. Odtwarzacz walki nie chowa ScreenGui `AutoWalka`; serwer pominięć (`SerwerWalki2`) odmawia „auto”.
- Drzewko (pliki Pawła, w porozumieniu): od D-291 węzły `Player_Speed2/3/4` (statystyka `BattleSpeed`, atrybut `ST_BattleSpeed` = 0–3) w `src/shared/SkillTreeData.luau`; `REQUIRES` pusty, mechanizm został. Ikony `HexSpeed2/3/4` i `HexSkipFight` — rysunek PIL bez generowania (`tools/ikony_tempa_walki.py`), wgrane do Roblox. `HexAutoFight` zostaje jako ikona AUTO PASS.
- Tempo: `OdtwarzaczWalki2` (`tempoMaks` = 1 + `ST_BattleSpeed`, tablica prototypu ×4), `InterfejsWalki2` (pigułki ×1–×4, `_ulozTempo`), `SerwerPotworow.tempoGracza` (blokada i zajętość, pole `tempo` w łupie dla `SerwerStanu`).
- Pomijanie: `SerwerWalki2` (odmowa „brak_przepustki”), `OdtwarzaczWalki2.pomin` (napis przy spacji).
- Limit 99: `swiat/kuznia/ustawienia.json` → `DaneKuzni.luau` (`dane.py`), `SerwerKuzni.lupZWalki` (dodaje tylko to, co się mieści, `PlecakPelny`), `LogikaKuzni.czyste` i lustro `logika_kuzni.py` (przycinanie zapisu), `InterfejsWalki2` (kafel BAG FULL).

## Stan implementacji
- [x] Serwer serii, kontrola w serwerze potworów, brak pomijania w serii
- [x] ~~Węzeł drzewka po Strażniku~~ (usunięty, D-291), ikona, zaślepka AUTO PASS
- [x] D-291: auto-walka tylko z AUTO PASS, pomijanie tylko z SKIP PASS, tempo ×2/×3/×4 w drzewku (klient i serwer), limit 99 i BAG FULL — wdrożone w Studio 16.12, bez publikacji gry
- [x] Przycisk AUTO z licznikiem, kłódką i dymkami
- [x] Wdrożone w Studio (Las, Bagno, Dżungla), bez publikacji gry
- [x] Prawdziwe Game Passy AUTO PASS (2130740975, 249 R$) i SKIP PASS (2128976976, 299 R$) — 18.12 wieczór na polecenie Karola („tak aby faktycznie już można było w nim kupić fizycznie”), ceny robocze (pytanie 236). Stuknięcie zablokowanego AUTO od razu otwiera okno zakupu Roblox; po zakupie dymek „AUTO PASS unlocked! AUTO is on.” i seria rusza sama, gdy postać stoi w krainie. Gdy w zasięgu są tylko potwory bez 5 własnych wygranych, dymek po starcie mówi „Beat this monster 5 times yourself first: n/5” (licznik z atrybutu `AutoWygrane`), a koniec serii z tego powodu: „AUTO stopped: beat each monster 5 times yourself first” (od 19.12, D-303, tych dymków już nie ma — warunek 5 wygranych zniesiony)
- [x] 18.12: przycisk AUTO był widoczny także w mieście, a seria w Lesie mogła stanąć po 12 s „bez celu” — klient potworów Pustyni (dane bez płyty biomu) uznawał, że postać jest w Pustyni wszędzie. Teraz biom bez płyty bierze obszar ze stref potworów (`KlientPotworow`, wszystkie cztery krainy wdrożone w Studio)
- [x] Sprawdzenie na telefonie w emulatorze (16.12, Samsung Galaxy A06, ekran 705×338): przycisk AUTO 64 px w Lesie i w walce, pigułki tempa ×1–×4 po 48×44 px, wszystko na ekranie. Przy prawym górnym rogu przycisk AUTO zachodzi na plakietkę „ADM” (widoczna dla nas w Studio)
- [x] Zapamiętanie tempa między sesjami gry (Karol 16.12: „tak”) — tempo wybrane przyciskiem ×N trafia do zapisu gracza (pakiet „autowalka”, pole `t`). Klient tylko prosi (`AutoWalkaZdalna` „tempo”), serwer przyjmuje tylko tempo odblokowane w drzewku (1 + `ST_BattleSpeed`), odrzuca „zablokowane” / „zle_tempo” / „za_szybko”. Po wejściu atrybut `TempoWalki` wraca z zapisu; zapis spoza 1–4 przepada (×1). Gdy zapisane tempo jest wyższe od odblokowanego, walka rusza z najwyższym odblokowanym, a zapis zostaje (drzewko wczytuje się osobno). Tablica prototypu i polecenia testowe nic nie zapisują. Wdrożone w Studio 16.12, bez publikacji gry

## Próby
**16.12, zapis tempa: 7/7** (`python -B tools/proba_tempa_zapisu.py <folder poza repo>`, magazyn próby, dwa Play jako wyjście i wejście): drzewko z ×3; prośby ×4 „zablokowane”, ×2.5 „zle_tempo”, ×3 przyjęte; `TempoWalki` 3 i `t` = 3 w profilu; po wyjściu rekord ma `t` = 3; po wejściu tempo wróciło, a walka rusza z ×1 / ×2 / ×3 / ×3 przy odblokowanych ×1 / ×2 / ×3 / ×4; rekord próby skasowany, konsola czysta.

**16.12, po D-291: 13/13 + telefon 2/2** (`python -B tools/proba_auto_walki.py <folder poza repo>` i to samo z `--telefon`):
- AUTO FIGHT zniknął z drzewka; SPEED ×3 nie da się kupić przed ×2; ×2 kosztuje 15 Diamentów i daje `ST_BattleSpeed` 1.
- Kłódka i dymek o AUTO PASS; z przepustką AutoDostepna = 0.
- W zwykłej walce pasek tempa ×1 ×2 bez SKIP („brak_przepustki”); prośba o ×4 odrzucona, ×2 przyjęte; z SKIP PASS zostaje tylko odmowa „pierwsza_walka”.
- Seria przy ×4 z paskiem ×1–×4: 3 walki w 23 s, „AUTO n/∞”, stop stuknięciem; pominięcie w serii odrzucone („auto”).
- Strażnik i przegrana jak wcześniej; pełny plecak przy 99 kończy serię.
- Wygrana ze slime przy 99 sztukach: karta „BAG FULL / MAX”, sztuk dalej 99; konsola czysta.
- Próby krain (Las, Bagno, Dżungla), które sprawdzają pomijanie i ×4, dają graczowi `SkipPass` i `ST_BattleSpeed` 3.

Wcześniej (D-287):
Próba w Play: `python -B tools/proba_auto_walki.py <folder poza repo>` (A01–A13). **16.12: 13/13** — seria 3 prawdziwych walk ze slime (postać sama podchodzi, okno wyniku zamyka się samo, licznik 3/3), odmowa nowego gatunku i samoczynny koniec serii bez gatunków, 5 własnych wygranych (1 prawdziwa + 4 sygnały), pominięcie odrzucone w serii, Strażnik odrzucony, przegrana kończy serię (wynik podany sygnałem), pełny składnik (9 999) kończy serię bez walki, AUTO PASS „AUTO 0/∞” i stop stuknięciem; konsola bez błędów.

## Powiązane
[[Drzewko umiejętności postaci]] · [[Sklep za Robuxy — lista i ceny (propozycja)]] · [[Balans v5 — gra na ok. 8 godzin (propozycja)]] · [[Biom Las]]
