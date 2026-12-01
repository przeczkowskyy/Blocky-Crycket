---
status: propozycja
tags: [gra, przedmioty, kuznia, enchanter, balans, ekonomia]
źródło: "D-214 (Paweł 1.12.2026 — propozycja dyktowana agentowi; Karol 1.12.2026 — zatwierdzenie na Telegramie); liczby dobrał agent Karola 1.12.2026, do zmiany po próbie z graczami"
---
# Kuźnia i enchanter — dane i balans (propozycja)

> [!info] Co to jest
> Liczby i dane do zatwierdzonej D-214 (zasady: [[Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01)]]). **Zasady są kanonem (D-214), liczby są robocze** — zmienimy je po pierwszej próbie z graczami. Źródło liczb dla kodu: `swiat/kuznia/ustawienia.json` (pakiet w budowie; 1.12 wieczorem nic nie wdrożone). Założenia, które czekają na potwierdzenie: pytanie 146 w [[Pytania otwarte]].

## Składniki — 15 gatunków, 15 składników
Każdy gatunek zostawia własny składnik (D-198 → D-214). Z wygranej walki wypada: zwykły potwór **1 sztuka** (druga z szansą 50%), rzadki **2**, strażnik **3**. Przegrana nic nie daje (D-098). **Wartość szczęścia zależy od rangi potwora, nie od krainy** — krainę przedmiotu rozstrzyga pochodzenie składników (niżej).

| Kraina | Potwór (ranga) | Składnik | id | Szczęście / szt. |
|---|---|---|---|---:|
| Las | Slime (zwykły) | Kula slime'a | `kula_slime` | 1 |
| Las | Muchomornik (zwykły) | Grzybek muchomornika | `grzybek_muchomornika` | 1 |
| Las | Cierniowy Wilk (zwykły) | Kieł wilka | `kiel_wilka` | 1 |
| Las | Leśny Troll (rzadki) | Mech trolla | `mech_trolla` | 4 |
| Las | Strażnik Gaju (strażnik) | Serce gaju | `serce_gaju` | 12 |
| Bagno | Rechotek (zwykły) | Pęcherz rechotka | `pecherz_rechotka` | 1 |
| Bagno | Bulgotnik (zwykły) | Zarodnik bulgotnika | `zarodnik_bulgotnika` | 1 |
| Bagno | Kłodokłap (zwykły) | Kora kłodokłapa | `kora_klodoklapa` | 1 |
| Bagno | Ropucha z Chatką (rzadki) | Komin ropuchy | `komin_ropuchy` | 4 |
| Bagno | Strażnik Topieli (strażnik) | Perła topieli | `perla_topieli` | 12 |
| Dżungla | Zwijogon (zwykły) | Liść zwijogona | `lisc_zwijogona` | 1 |
| Dżungla | Gębokwiat (zwykły) | Pyłek gębokwiatu | `pylek_gebokwiatu` | 1 |
| Dżungla | Kokosowy Siłacz (zwykły) | Łupina kokosa | `lupina_kokosa` | 1 |
| Dżungla | Pancernik Ruin (rzadki) | Płyta pancernika | `plyta_pancernika` | 4 |
| Dżungla | Wąż Stu Lian (strażnik) | Łuska węża | `luska_weza` | 12 |

Nazwy po polsku jak w katalogu kowala (okna pokazują nazwy z danych). Ikony: **jeden arkusz Higgsfield z 15 składnikami** (agent Pawła, format jak `KuzniaSylwetki` z notatki-promptu). **Tokeny krain** (D-058, dziś w łupie każdego potwora) są „bazą” wykucia: jeden token wybiera pulę krainy (poprawka 1 z sekcji „Zdanie agenta Karola” notatki-promptu).

## Wykuwanie
- **Sloty:** 4; w slocie stos do 4 sztuk **jednego** składnika. Razem 4–16 sztuk. FORGE aktywny od 4.
- **Wskaźnik szczęścia** L = suma wartości wrzuconych sztuk: od 4 (cztery zwykłe) do 192 (szesnaście strażnika).
- **Kraina przedmiotu** = kraina **tokenu** włożonego w osobny slot bazy (1 token na wykucie; Las / Bagno / Dżungla). Składniki w czterech slotach liczą tylko szczęście i mogą pochodzić z dowolnej krainy. Dzięki temu „pula według odblokowanych krain” z D-193 działa sama: token Dżungli ma tylko ten, kto był w Dżungli — i tokeny mają zastosowanie. Zapas (gdyby tokenów nie było w profilu gracza): kraina z większości składników.
- **Rodzaj:** gracz wybiera zakładkę i slot (broń, druga ręka [tarcza / łuk], hełm, napierśnik, rękawice, buty, pas). Przedmiot losuje się z puli **klasa gracza × slot × kraina** z katalogu kowala (`swiat/postacie/sklep_przedmioty.json`, bronie Lv 1–10 z `bronie_klas_sklep.json`; dziś po 1 przedmiocie na slot i krainę, po pięciu zestawach na krainę z D-193 pula urośnie). Przedmioty startowe (stopień 0) nie są do wykucia — gracz ma zestaw startowy klasy od początku.
- **Koszt w Rybkach** (założenie, pytanie 146): **Las 100, Bagno 250, Dżungla 450** — ok. połowa dawnej ceny sklepowej, bo gracz dokłada składniki. Płatność przez `StanGracza/Sygnaly/WydajZloto` (źródło `Kuznia`, cel `wykucie`) przed losowaniem; odmowa stanu gracza = nic się nie dzieje.
- **Egzemplarze** (D-194, wariant b): każdy wykuty przedmiot to osobny wpis `{ uid, id, rzadkosc, statystyki, zaklecie, kraina, kiedy }` w profilu (`DanePakietu`, pakiet `kuznia`). Można mieć dwa takie same o innych liczbach; zbędne sprzedaje się w ekwipunku (D-197).
- **Katalog w oknie:** wszystkie przedmioty puli klasy gracza; `odkryty = true` po pierwszym wykuciu danego id (na stałe, w profilu), nieodkryte jako „?”.

### Szanse rzadkości według szczęścia
Serwer liczy szanse z tabeli (między wierszami liniowo) i **pokazuje je przed kliknięciem FORGE** (D-015: losowanie tylko za łup i Rybki, szanse jawne od początku).

| Szczęście L | Common | Rare | Epic | Legendary |
|---:|---:|---:|---:|---:|
| 4 (cztery zwykłe) | 85% | 12% | 3% | 0,03% |
| 16 (szesnaście zwykłych) | 66% | 22% | 11,5% | 0,5% |
| 48 (np. 4 rzadkie × 4 szt. = 16 szt.) | 39% | 33% | 26% | 2% |
| 96 (mieszanka ze strażnikiem) | 22% | 33% | 40% | 5% |
| 192 (16 szt. strażnika) | 10% | 30% | 52% | 8% |

- **Unique** (D-194: osobne przedmioty, nie wersja zwykłych): pole na bębnie jest, szansa 0 dopóki w katalogu nie ma przedmiotów Unique; potem np. 1% przy L ≥ 96.
- **Ochrona** (jak „najpóźniej co 10. wygrana” w dawnym łupie): pierwsze wykucie w życiu gracza co najmniej **Rare**; po 10 wykuciach bez Epic lub lepszego następne co najmniej **Epic**. Liczniki w profilu. Ochronę okno pokazuje jako „gwarancja” przy szansach.
- Górna granica 16 sztuk pilnuje, żeby zwykłym łupem nie dało się „nabić” legendarnego: 16 zwykłych = 0,5%.

### Statystyki egzemplarza
Baza przedmiotu z katalogu (`baza`, a `krok` × poziom ulepszenia jak dziś); rzadkość mnoży i losuje:

| Rzadkość | Mnożnik | Rzut na każdą statystykę | Dodatkowa statystyka |
|---|---:|---|---|
| Common | ×1,0 | 0,85–1,15 | — |
| Rare | ×1,25 | 0,85–1,15 | — |
| Epic | ×1,5 | 0,85–1,15 | +1 losowa (Siła / Kondycja / Inteligencja / Zręczność / Szczęście) o wartości 2 / 4 / 6 według krainy (Las / Bagno / Dżungla) |
| Legendary | ×2,0 | 0,85–1,15 | +1 losowa jak wyżej, podwojona; „unikalna zdolność” z D-155 — później |

Każda liczba zaokrąglana, najmniej 1 (przy bazach 1–4 rzut inaczej nic nie zmienia — uwaga z D-194); blok tarczy w punktach procentowych tak samo. Legendary ≥ 1,5× zwykłego — spełnione (D-155). Wymagany `poziom` jak w katalogu.

### Ile czasu do wykucia (szacunek z liczb lasu, do przeliczenia w symulatorze)
Zwykła walka w lesie z podejściem ok. 1 min; 1,5 składnika na wygraną → **4 składniki po ~3 wygranych (3–4 min)**, 16 po ~11 wygranych (~10–12 min). Strażnik: 3 sztuki na wygraną, odrodzenie 120 s → 16 sztuk strażnika to ~6 wygranych (ok. 15 min, na poziomie wyjścia z krainy). Przeliczyć w symulatorze przejścia razem z D-200 (po wdrożeniu, „spokojną ręką”).

## Enchanter
- Jeden przedmiot na stół, ENCHANT, koszt w Rybkach według krainy przedmiotu: **150 / 400 / 700** (założenie, pytanie 146). Płatność przed losowaniem.
- Bęben losuje **zaklęcie i jego rzadkość** (bez wskaźnika szczęścia, stała tabela): Common 60%, Rare 28%, Epic 10%, Legendary 2%. Rzadkość = szansa zadziałania przy trafieniu: C 15%, R 25%, E 35%, L 50% (dziś zaklęcia silnika mają 25–30%).
- **Nowe zaklęcie zastępuje poprzednie** (założenie); gdy poprzednie było rzadsze, okno pyta ponownie (jak przy sprzedaży, D-197).
- Zaklęcia: silnik walki zna dziś **Jad** (`trucizna`) i **Ogień** (`podpalenie`) — pierwsza wersja ma te dwa (pola bębna: Jad C/R/E/L, Ogień C/R/E/L). Cztery następne wymagają pracy w silniku (`tools/walka/silnik.py`, `src/server/Walka`): **Mróz** (spowolnienie — efekt z `lodowy_pocisk` istnieje), **Krwawienie** (efekt istnieje), **Piorun** (dodatkowe obrażenia magiczne), **Światło** (leczenie części ciosu). Arkusz ikon z notatki-promptu (6 zaklęć) pasuje do tej listy.
- Zaklęcie trzyma egzemplarz (`zaklecie = { id, rzadkosc }`); do walki wchodzi przez `Modyfikatory` (`bron.zaklecie` + szansa) tylko z **założonej broni**; zaklęcia na zbroi — nie w pierwszej wersji.

## Styk serwer – okno (doprecyzowanie propozycji Pawła)
Zdalne funkcje `ReplicatedStorage/Kuznia` i `ReplicatedStorage/Enchanter` (RemoteFunction); klient wysyła tylko akcję, slot i wsad `{ [idSkładnika] = ile }` albo `uid`. **Serwer rozstrzyga przed bębnem**, okno tylko odgrywa wynik.

| Wywołanie | Odpowiedź |
|---|---|
| `Kuznia("stan")` | `{ klasa, rybki, tokeny = { las, bagno, dzungla }, katalog = { {id, nazwa, slot, kraina, odkryty, ikona} }, skladniki = { {id, nazwa, ile, szczescie, kraina} }, granice = { min = 4, max = 16, sloty = 4, stos = 4 }, koszty = { las = 100, bagno = 250, dzungla = 450 }, tabelaSzans = { {L, common, rare, epic, legendary} … }, gwarancja = "rare" \| "epic" \| nil, egzemplarze = { {uid, id, rzadkosc, statystyki, zaklecie} } }` — okno liczy wskaźnik i szanse **lokalnie** z `tabelaSzans` (poprawka 5 agenta Karola) |
| `Kuznia("szanse", kraina, wsad)` | opcjonalne sprawdzenie: `{ ok, szczescie, koszt, szanse = { common, rare, epic, legendary, unique } }` albo `{ ok = false, tekst }` |
| `Kuznia("wykuj", kraina, slot, wsad)` | `{ ok, przedmiot = { uid, id, nazwa, slot, kraina, rzadkosc, statystyki, ikona }, nowy, rybki, tokeny }` albo `{ ok = false, tekst }` — pola bębna składa klient z wyniku |
| `Enchanter("stan")` | `{ rybki, przedmioty = { {uid, id, nazwa, rzadkosc, zaklecie, koszt} }, zaklecia = { {id, nazwa, opis} }, szanse = { common, rare, epic, legendary } }` |
| `Enchanter("zaklnij", uid)` | `{ ok, zaklecie = { id, nazwa, rzadkosc, opis, szansa }, poprzednie, rybki }` albo `{ ok = false, tekst }` |

Limit zapytań 1 / 0,25 s na gracza, odległość od kowala / maga ≤ 16 st (jak w sklepie), typy i długości sprawdzane. Scenka w świecie: serwer strzela `ReplicatedStorage/Kuznia/Scenka` (RemoteEvent) `{ kto, miejsce = "kuznia" | "enchanter", rzadkosc }` do klientów w pobliżu — klip kowala `kucie` już istnieje (`swiat/postacie/kowal.py`), mag potrzebuje klipu z różdżką. Okno Pawła chowa się na czas scenki (ok. 2,5 s) i wraca z bębnem.

## Wygaszenie sklepów
- **Zbrojownia:** E zbrojmistrza (`OknoMiejsca("zbrojownia")`) przestaje otwierać sklep; dymek „Zbrojmistrz: przedmioty wykuwa teraz kowal — kuźnia obok” i wskazówka celu na kuźnię. Serwer `swiat/sklep_proba` odłączony (`zbuduj.py --usun`); katalog cen zostaje jako źródło `poziom` i puli. Okno `ShopClient` — decyzja Pawła (szuflada). Budynek stoi; co w nim dalej — na sesję (propozycja: witryna handlarza Robux z D-202 albo nic).
- **Sklep magiczny:** budynek zostaje, w środku mag-enchanter; E otwiera okno enchantera (`OknoMiejsca("enchanter")`), do czasu okna dymek „Mag: zaklęcia wkrótce”.
- **Kuźnia:** E kowala otwiera okno kuźni Pawła zamiast tymczasowego „KUŹNIA · PRÓBA”; ulepszanie (D-187, oba podpisy: pasek doświadczenia przedmiotu za składniki, 100% = +1) zostaje w kuźni jako **druga czynność** — pospolite składniki idą w ulepszanie, składniki bossów w szczęście kucia, więc pospolity łup nie staje się śmieciem (poprawka 2 agenta Karola); zakładka UPGRADE w oknie Pawła, serwer po wykuwaniu.
- Dawny łup przedmiotów z walk (10 / 30 / 50%) wyłączony — z potworów składniki, tokeny i Rybki (pytanie 143 → D-214). Przedmioty graczy testowych zostają jako egzemplarze Common.

## Plan wdrożenia (strona Karola) i szacunek
| Krok | Co | Czas |
|---|---|---:|
| 1 | Składniki w łupie: pole w `PrzyznajLup` / `SerwerPotworow` → pakiet `kuznia` w profilu, test | 1 h |
| 2 | Pakiet `swiat/kuznia`: `ustawienia.json` → `DaneKuzni.luau`, `LogikaKuzni.luau` + lustro w Pythonie (pula, kraina, szanse, rzut statystyk, ochrona), przypadki wzorcowe | 1,5 h |
| 3 | Serwer kuźni: zdalne, płatność, egzemplarze, odkrycia, `Modyfikatory` z założonych egzemplarzy, haczyki testowe | 2 h |
| 4 | Enchanter: serwer, zaklęcie w `Modyfikatory` → `bron.zaklecie`, próba w walce | 1 h |
| 5 | Scenki: kowal `kucie` przy wykuciu, mag z różdżką (klip i rig), zdarzenie do klientów | 1 h |
| 6 | Wygaszenie: E zbrojmistrza, sklep maga → enchanter, `sklep_proba --usun`, wskazówki | 0,5 h |
| 7 | Próba w Play (haczyki „daj składniki”, wykucie, zaklęcie, konsola), zrzuty, raport w panelu, sejf | 1 h |

Razem ok. **8 h pracy agenta (ok. 1,5–2 mln tokenów)**, przy następnym uruchomieniu z komputera — przebieg z Telegrama 1.12 wieczorem nie miał zgód na skrypty, Studio ani rejestrację pracy. Okna Pawła mogą powstawać równolegle na styku wyżej; do czasu okien serwer działa z haczykami testowymi.

## Powiązane
[[Rejestr decyzji]] (D-214, D-187, D-194, D-195, D-197, D-200) · [[Pytania otwarte]] (143, 145, 146) · [[Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01)]] · [[Okno ekwipunku]] · [[Zadania]] · [[00 Start]]
