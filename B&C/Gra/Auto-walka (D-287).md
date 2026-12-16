---
status: propozycja
tags: [gra, walka, auto-walka, drzewko, monetyzacja]
źródło: "D-287 (Karol 16.12.2026, zatwierdzona; pytanie 209 wariant a); wykonanie i szczegóły oznaczone niżej jako robocze — agent Karola 16.12.2026"
---
# Auto-walka (D-287)

> [!info] Co to jest
> Wykonanie części „auto-walka” decyzji D-287 z [[Rejestr decyzji]]. Sama decyzja jest zatwierdzona (Karol 16.12): odblokowanie węzłem drzewka po pierwszym Strażniku (seria 20 walk) albo płatną przepustką (seria bez limitu), bez pomijania walk, stop po przegranej i przy pełnym plecaku, nigdy Strażnik, pierwsze 5 wygranych z każdym gatunkiem ręcznie. **Szczegóły z sekcji „Robocze” wybrał agent** — do potwierdzenia albo zmiany przez Karola lub Pawła.

## Jak to działa w grze
1. **Odblokowanie.** W drzewku (zakładka PLAYER) jest heks **AUTO FIGHT** tuż nad HERO. Da się go kupić dopiero po pokonaniu Strażnika Gaju (atrybut `PokonalStraznikaLasu`); wcześniej okno drzewka pokazuje na czerwono „BEAT THE GROVE GUARDIAN”. Daje serię **20 walk**. Koszt jak każdy heks pierwszego pierścienia: 15 Diamentów.
2. **Przepustka AUTO PASS** daje serię bez limitu, także przed Strażnikiem. Produktu w Roblox jeszcze nie ma (lista i ceny sklepu czekają na wybór — D-288, [[Sklep za Robuxy — lista i ceny (propozycja)]]), więc dziś przepustkę włącza tylko próba w Studio.
3. **Przycisk AUTO** pojawia się, gdy postać stoi w krainie z potworami (Las, Bagno, Dżungla), u góry po prawej (w walce schodzi na środek prawej krawędzi, bo u góry stoi karta wroga). Stuknięcie włącza i wyłącza serię. W serii napis „AUTO 7/20” (z przepustką „AUTO 7/∞”), przycisk lekko pulsuje i zostaje na ekranie także w walce. Zablokowany przycisk ma kłódkę, a po stuknięciu dymek, jak go odblokować.
4. **Seria.** Postać sama podchodzi do najbliższego wolnego potwora i zaczyna walkę. Walka gra się normalnie, w tempie wybranym przez gracza (×1, ×2, ×4); POMIŃ jest w serii wyłączone. Okno wyniku zamyka się samo.
5. **Kiedy seria staje:** po przegranej; po limicie serii; gdy gracz stuknie AUTO; gdy w pobliżu nie ma żadnego potwora, z którym wolno walczyć (powód w dymku: brak potworów, za mało własnych wygranych albo pełny plecak); gdy gracz wyjdzie z krainy.
6. **Nigdy Strażnik** — klient go nie wybiera, a serwer odrzuca walkę z serii ze Strażnikiem.
7. **5 własnych wygranych z gatunkiem** — dopiero wtedy seria walczy z tym gatunkiem. Licznik jest w zapisie gracza.

## Robocze (agent, do potwierdzenia)
- **„Pełny plecak”** = składnik danego gatunku doszedł do limitu kuźni (dziś 9 999 sztuk). Taki gatunek seria pomija, a gdy nie zostaje żaden cel, staje z powodem „ingredient bag is full”. Osobnej pojemności plecaka gra nie ma — pytanie w [[Pytania otwarte]].
- **Wygrane sprzed 16.12 się nie liczą:** gra wcześniej nie liczyła wygranych z gatunkami, więc każdy gracz robi swoje 5 od dnia wdrożenia.
- Cel szukany do 90 studs od postaci; 12 s bez celu = koniec serii; postać idzie do celu najwyżej 7 s (potem inny cel); okno wyniku zamyka się po 1,2 s; seria staje 4 s po wyjściu z krainy.
- AUTO PASS jest w danych sklepu poza oknem sklepu (`SklepRobuxDane.Wkrotce`), cena robocza 249 R$ z wariantu (b) D-288.

## Technika
- Serwer serii: `src/server/AutoWalka.server.luau` — atrybuty gracza `AutoWalka`, `AutoLicznik`, `AutoLimit`, `AutoPowod`, `AutoDostepna`, `AutoGatunki`, `AutoPelne`; zdalna funkcja `ReplicatedStorage/AutoWalkaZdalna` („start”, „stop”); sygnał `ServerStorage/AutoWalka/Sprawdz` dla serwera potworów; licznik wygranych w pakiecie zapisu `autowalka`. Przepustka: gdy `produkt` w `SklepRobuxDane` dostanie numer Game Passa, serwer sam sprawdzi posiadanie i zakup.
- Serwer potworów (`swiat/las_potwory/zrodla/SerwerPotworow.server.luau`, kontrola 6b): walka z polem `auto = true` przechodzi przez `Sprawdz`; nigdy Strażnik. Sygnał `WynikWalki` niesie `auto`.
- Klient potworów (`KlientPotworow.client.luau`): prowadzi postać do celu i prosi o walkę z flagą auto; nic nie wysyła do serwera sam — koniec serii zgłasza przyciskowi lokalnym atrybutem `AutoKoniecKlienta`.
- Przycisk: `src/client/AutoWalkaClient.client.luau`. Odtwarzacz walki nie chowa ScreenGui `AutoWalka`; serwer pominięć (`SerwerWalki2`) odmawia „auto”.
- Drzewko (pliki Pawła, w porozumieniu): węzeł `Player_AutoFight` i warunek `REQUIRES` w `src/shared/SkillTreeData.luau`, sprawdzenie w `SkillTree.server` i `SkillTreeClient`. Ikona `HexAutoFight`.

## Stan implementacji
- [x] Serwer serii, kontrola w serwerze potworów, brak pomijania w serii
- [x] Węzeł drzewka po Strażniku, ikona, zaślepka AUTO PASS
- [x] Przycisk AUTO z licznikiem, kłódką i dymkami
- [x] Wdrożone w Studio (Las, Bagno, Dżungla), bez publikacji gry
- [ ] Prawdziwy Game Pass AUTO PASS — po wyborze listy sklepu (D-288)
- [ ] Sprawdzenie na telefonie w emulatorze (rozmiar przycisku jest liczony od wysokości ekranu, najmniej 64 px)

## Próby
Próba w Play: `python -B tools/proba_auto_walki.py <folder poza repo>` (A01–A13). **16.12: 13/13** — seria 3 prawdziwych walk ze slime (postać sama podchodzi, okno wyniku zamyka się samo, licznik 3/3), odmowa nowego gatunku i samoczynny koniec serii bez gatunków, 5 własnych wygranych (1 prawdziwa + 4 sygnały), pominięcie odrzucone w serii, Strażnik odrzucony, przegrana kończy serię (wynik podany sygnałem), pełny składnik (9 999) kończy serię bez walki, AUTO PASS „AUTO 0/∞” i stop stuknięciem; konsola bez błędów.

## Powiązane
[[Drzewko umiejętności postaci]] · [[Sklep za Robuxy — lista i ceny (propozycja)]] · [[Balans v5 — gra na ok. 8 godzin (propozycja)]] · [[Biom Las]]
