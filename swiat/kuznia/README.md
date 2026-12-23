# Kuźnia i enchanter — wykuwanie przedmiotów ze składników, zaklęcia (D-214)

Status: **etap 1 wdrożony w Studio 1.12.2026** (kroki 1–3 planu: składniki z potworów, pakiet logiki, serwer wykuwania
bez okna); **etap 2 wdrożony 1.12.2026** (kroki 4–5: serwer enchantera, scenki kowala i maga; próba w Play 13/13,
miejsce zapisane, wersja 741). Wygaszenie sklepów — następna praca. D-214 zatwierdzona przez Karola 1.12.2026 na
propozycję Pawła (`B&C/Produkcja/Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01).md`). Liczby i
uzasadnienie: `B&C/Gra/Kuźnia i enchanter — dane i balans (propozycja).md`. Jedyne źródło liczb dla kodu:
`ustawienia.json` (liczby robocze, pytanie 146).

**D-283 (Karol 15.12.2026) — składnik wybiera przedmiot, rzadkość ze stałych szans.** Rzadkość
losuje się ze stałych szans; Legendary podnoszą tylko heks LUCKY FORGE i — od D-323 (Paweł 22.12.2026) — rzadkie składniki
i składniki Strażnika z krainy wykucia (`szanse.skladniki`),
a najlepszy składnik wsadu wskazuje przedmiot w puli swojej krainy. Reguła, tabela i symulacja:
`B&C/Gra/Kuźnia — składnik wybiera przedmiot (D-283).md` (symulacja `symulacja_d283.py`, plansza `plansza_d283.py`).

**Pustynia (D-299, agent Karola 17.12.2026, Paweł na wakacjach).** Czwarta kraina (`krainy.pustynia`, Lv 31–40),
5 składników z łupu Pustyni (Scarab Shell, Whirl Salt, Cactus Stinger, Sphinx Whisker, Hourglass Sand). W puli są trzy legendy Lv 40,
trzy epiki Lv 38, trzy rzadkie Lv 35 i sześć zwykłych (Lv 31 i 33) — `swiat/postacie/sety_pustynia_sklep.py` (epiki, rzadkie i zwykłe od
18.12.2026, Karol). Wszystkie szczeble mają własne przedmioty Pustyni, więc **pole `zapasZPoprzedniej` jest usunięte** (18.12.2026, zwykłe Pustyni) —
nic nie jest już pożyczane z Dżungli; `dane.py zapas_szczebli` zostaje na przyszłe krainy (kraina bez tego pola nic nie pożycza). Kolejny set Pustyni:
dopisać go w `sety_pustynia_sklep.py` (opis „JAK DOPISAĆ KOLEJNY SET PUSTYNI”), potem `python -B swiat/kuznia/dane.py`. Próba w Play: `testy/proba_play_pustynia.py`.

## Pliki
| Plik | Co to |
|---|---|
| `ustawienia.json` | liczby i teksty (składniki, stałe szanse `szanse.stale` i haczyk drzewka `szanse.drzewko`, `drabina` — D-283: szansa na następny przedmiot za każdą sztukę ponad 4, limit poziomu gracza, `uniqueBezLimitu`; pusta lista `przepisy` na przyszłość, koszty, ochrona, rzut statystyk; `oceny` — D-269: mnożniki F–SSS, `mnoznikCiosu` (ocena obrażeń mnoży cios broni w walce), `rozrzutBroni` (własny rozrzut ciosu wykutej broni), wagi przy wykuciu, szanse na kole, `losoweStatystyki` (które statystyki dodatkowe dostaje egzemplarz, losuje się przy wykuciu, bez powtórzeń; egzemplarz pamięta je w `bazy`)) |
| `dane.py` | generator `zrodla/DaneKuzni.luau` i `zrodla/DaneKuzniPrzypadki.luau` (przypadki wzorcowe osobno — Source jednego skryptu ma limit 200 000 znaków) z ustawień i katalogu kowala (pula = przedmioty stopni las/bagno/dzungla), `--sprawdz`; sprawdza gatunki z danymi potworów krain |
| `logika_kuzni.py` + `zrodla/LogikaKuzni.luau` | czysta logika z lustrem: najlepszy składnik wsadu (kraina i pozycja), stałe szanse z premią drzewka, drabina puli i szczebel (D-283), losowanie rzadkości i przedmiotu, rzut statystyk, ochrona, wejście, zakładanie, wpis Modyfikatory |
| `zrodla/SerwerKuzni.server.luau` | zdalne funkcje `Kuznia` i `Enchanter`, łup składników, płatność, egzemplarze, zaklęcia, Modyfikatory, zdarzenie `Scenka`, haczyki testowe |
| `zrodla/KlientScenekKuzni.client.luau` | klient: scenki kuźni (sylwetka, iskry, błysk rzadkości) i maga (krąg runiczny, gest maga), dźwięki z katalogu gry |
| `zbuduj.py` | budowa kontenera `Workspace/Kuznia` (`--sucho`, `--skrypty`, `--usun`) |
| `testy/test_kuzni.py` | testy bez Studio (dane, kontrola Luau, lustro Python ↔ Luau, reguły i balans) |
| `testy/proba_play.py` | celowana próba w Play (K01–K09, z K07d — składnik wybiera przedmiot), wynik w `testy/wynik_play.json` |
| `symulacja_d283.py`, `plansza_d283.py` | symulacja tempa D-283 (3 krainy × 250 walk, trzy sposoby wsadu, `--tabele` porównuje stałe szanse) i plansza PNG z jej wynikami |
| `symulacja_d323.py` | ile Legendary wypada dawniej, ze składnikami i z heksem LUCKY FORGE (D-323), wsad 4 albo 16 sztuk |
| `symulacja_d309.py` | symulacja ukrytej litości Legendary (D-309) na logice gry: wykucia nowego gracza do pierwszego Legendary albo Unique i do samego Legendary, dziś i dawniej (2,5% bez litości); domyślnie 40 000 graczy |
| `testy/proba_play_enchanter.py` | próba etapu 2 w Play (E01–E11: enchanter, odmowy, Modyfikatory, scenki), wynik w `testy/wynik_play_enchanter.json` |

## Jak to działa (serwer rozstrzyga wszystko)
- **Składniki z łupu:** serwer słucha `Sygnaly/WynikWalki` serwerów potworów (`LasPasGra`, `BagnoPasGra`,
  `DzunglaPasGra`, `LasPotwory`) — wygrana = składnik gatunku: zwykły 1 (+1 z szansą 50%), rzadki 2, strażnik 3;
  przegrana nic. Kod walk i stanu gracza bez zmian.
- **Profil:** `StanGracza/Sygnaly/DanePakietu`, pakiet `kuznia`: `{ skladniki = {id = n}, egzemplarze = { {uid, id,
  rzadkosc, statystyki, kraina, kiedy, zaklecie?} }, zalozone = {slot = uid}, odkryte = {id = true}, wykuc, bezEpika,
  bezLegendy, nastepny, bilansTokenow }` (`bezLegendy` — licznik ukrytej litości, D-309; zapis bez pola = 0). Najwyżej 80 egzemplarzy (`egzemplarzeMaks`).
- **Skala statystyk (Karol 18.12, statystyki ×10, D-280):** pakiet ma pole `skalaStatystyk` (dziś 10, z `tools/walka/dane_walki.json`). `czyste()` mnoży `statystyki` i `bazy` egzemplarzy z pakietu bez tego pola (zapis sprzed skali = 1) przez bieżącą skalę jeden raz; tarcza (ułamek bloku) zostaje. Zapis w bieżącej skali nie mnoży się drugi raz (test `test_4j`, przypadek lustra „czyste”).
- **Tokeny:** dostępne = atrybut `TokenyKrainy_<kraina>` (pisze StanGracza z łupu) + `bilansTokenow` (wykucie −1).
  Kuźnia atrybutu nie zmienia, więc łup kowala z przyrostu tokenów działa jak dawniej.
- **Rybki:** `WydajZloto` (źródło `Kuznia`, cel `wykucie`) **przed** losowaniem; odmowa = nic nie zabrane.
  `swiat/stan_gracza/dane.py` dopuszcza źródło `Kuznia` od 1.12.2026.
- **Walka:** założony egzemplarz zastępuje w swoim slocie przedmiot kowala — wpis `Modyfikatory` źródła `kuznia` =
  statystyki egzemplarza minus statystyki przedmiotu kowala założonego w tym slocie (+ blok tarczy, gdy kowal odjął go
  za brak tarczy). Przedmioty kowala czytamy jego modułami (tylko odczyt), co 2 s i po każdym założeniu.
  Założyć można egzemplarz własnej klasy przy poziomie ≥ wymaganego poziomu przedmiotu.
- **Wykucie (D-283, Karol 15.12.2026):**
  - *Rzadkość* — szanse bazowe `szanse.stale` (Common 64 / Rare 25 / Epic 8,5 / Legendary 2 / Unique 0,5 %, od D-309),
    plus D-323: składnik Strażnika +0,25, rzadki +0,1 punktu Legendary za sztukę (tylko z krainy wykucia, najwyżej +4;
    `L.premiaSkladnikow`). Drzewko gracza też je podnosi: atrybut gracza `DrzewkoKuzni_<rzadkość>` (punkty
    procentowe, najwyżej `szanse.drzewko.maks` = 10 na rzadkość, zabierane z Common). Pisze go heks
    LUCKY FORGE (`ForgeLuck`, +0,4 za poziom, 5 poziomów). Od D-327 (Paweł 23.12.2026) liczy się też liczba sztuk:
    `szanse.ilosc` — każda sztuka ponad 4 dodaje Rare +0,8, Epic +0,5 i Legendary +0,15 punktu (`L.premiaIlosci`),
    więc pełne 16 sztuk to +9,6 / +6 / +1,8; zabiera to Common, Unique bez zmian. Ochrona bez zmian: pierwsze wykucie Rare, Epic najpóźniej po 10 bez Epica.
  - *Ukryta litość na Legendary (D-309, Karol 20.12.2026)* — `ochrona.litosc`: licznik `bezLegendy` w profilu liczy
    wykucia od ostatniego Legendary albo Unique (zeruje go każde z nich). Wykucie nr i (1 = pierwsze po ostatnim)
    ma Legendary = baza (z premią drzewka) + max(0, i − 60) × 2 pkt % (61. → 4%, 62. → 6% … od 109. Legendary albo
    Unique pewne); punkty idą z Common, potem Rare, potem Epic. Unique zawsze 0,5%, bez litości. Liczy to tylko
    `L.plan` (rzut serwera); okno pokazuje szanse bez litości, a od D-327 także pasek postępu „GUARANTEED LEGENDARY n / 109” (z pełnym heksem LUCKY FORGE 108)
    (`stan` → `litosc = { ile, prog }`). Ochrona Epica nakłada się po litości. Test `test_4k`, symulacja `symulacja_d309.py` (40 000 graczy,
    20.12): do Legendary albo Unique średnio 32,8 wykucia, 90% graczy do 68, najdłużej 86 (dawniej 33,2 / 76 / 342);
    do samego Legendary średnio 39,4, 90% do 72, najdłużej 266 — Unique po drodze zeruje licznik (dawniej 39,9 / 92 / 427).
  - *Przedmiot* — składnik ma `pozycja` 1–5 w swojej krainie (trzy zwykłe gatunki w kolejności stref, rzadki potwór,
    Strażnik; `dane.py` sprawdza kolejność ze strefami potworów). Najlepszy składnik wsadu = najdalsza kraina, potem
    najwyższa pozycja; wyznacza krainę wykucia (token i koszt tej krainy). Drabina = przedmioty puli krainy w grupie
    stopnia wylosowanej rzadkości (`stopnie_wg_rzadkosci`, D-230), ułożone poziomem; ten sam poziom i stopień = jeden
    szczebel (np. trzy sety zbroi Bagna na poz. 11 — przedmiot w szczeblu losowy). Szczebel = 1 + ⌊(pozycja − 1)(n − 1) / 4⌋.
  - *Więcej sztuk* — szansa na następny szczebel: (sztuk − 4) × 4 %, najwyżej 48 % (`drabina.wyzej`). Rzadkości to nie zmienia.
  - *Limit poziomu* — liczą się tylko szczeble z przedmiotami o poziomie ≤ poziomu gracza; gdy wskazany jest wyżej,
    wypada najlepszy, który gracz może nosić. Dotyczy też Unique (`drabina.uniqueBezLimitu` = false — wariant A).
  - *Unique* — mała stała szansa widoczna w oknie jako „UNIQUE x%”; sam przedmiot to niespodzianka „???”.
  - *Słabe składniki* — liczą się do sztuk wsadu (szansa na następny przedmiot), druga droga to sprzedaż (D-277).
  - *Przepisy specjalne* — NIE teraz: w ustawieniach czeka pusta lista `przepisy.lista`, nic jej jeszcze nie czyta.
- **Dawny łup przedmiotów** z walk działa bez zmian; wyłącza go `swiat/kowal_proba/ustawienia.json → lup.wlaczony =
  false` (potem `dane.py` i `zbuduj.py --skrypty` kowala) — razem z wygaszeniem sklepów.

## Okna Pawła na serwerze (2.12.2026)
Okna kuźni, enchantera i EQ (`src/client`) rozmawiają z tym serwerem przez moduł `src/client/KuzniaSerwer.luau` (atrapa `KuzniaAtrapa` tylko, gdy serwera brak): wykucie (`szanse` + `wykuj`, kraina wybierana przez serwer, slot losowany z rodzaju okna), zaklinanie, a założenie / zdjęcie egzemplarza w EQ woła `zaloz` / `zdejmij`. Egzemplarze z profilu wczytują się do EQ po wejściu gracza.

## Styk z oknami Pawła — `ReplicatedStorage/Kuznia` (RemoteFunction)
Tworzy go serwer kuźni w Play (z dzieckiem `Scenka`, RemoteEvent na scenki z etapu 5). Odmowa zawsze
`{ ok = false, powod, tekst }` (tekst po angielsku do pokazania graczowi). Limit 1 zapytanie / 0,25 s.

| Wywołanie | Odpowiedź |
|---|---|
| `("stan")` | `{ ok, klasa, klasaKatalogu, rybki, tokeny = {las, bagno, dzungla}, katalog = { {id, nazwa, slot, kraina, poziom, odkryty, ikona} }, skladniki = { {id, nazwa, ile, pozycja, kraina, ranga} }, granice = {min, max, sloty, stos}, koszty = {las, bagno, dzungla}, szanse = {common, rare, epic, legendary, unique} (procenty: stałe z premią drzewka i ochroną), unique (procent), gwarancja = "rare" \| "epic" \| nil, pozycji = 5, wyzej = {odSztuk, naSztuke, maks}, poziom, krainy = {las = 1, bagno = 2, dzungla = 3}, egzemplarze = { {uid, id, nazwa, slot, kraina, rzadkosc, statystyki, zaklecie, ikona, poziom, kiedy, zalozony} }, zalozone = {slot = uid} }` |
| `("szanse", kraina?, wsad, slot?)` | `{ ok, kraina, koszt, szanse = {common, rare, epic, legendary, unique}, unique, gwarancja?, skladnik, pozycja, razem, szansaWyzej, podglad? }` — szanse w procentach, z gwarancją; ze slotem `podglad = {id, nazwa, ikona, poziom, ile, szczebel, szczebli, szansaWyzej, nastepny?, nazwaNastepnego?}` (D-283: co wskazuje wsad przy rzucie Common, z limitem poziomu); slot zakładki WEAPONS (`Weapon`, `OffHand`) — też `podglady = { podglad + slot, szansaSlotu }` dla każdego slotu, który może wypaść (Karol 16.12: okno losuje broń albo tarczę po równo, gracz bez broni w ręku dostaje broń) |
| `("wykuj", kraina?, slot, wsad)` | `{ ok, przedmiot = {uid, id, nazwa, slot, kraina, rzadkosc, statystyki, ikona, poziom, …}, nowy, rybki, tokeny, koszt, pozycja, szansaWyzej, gwarancja? }`; tylko przy kowalu (≤ 16 st od punktu E kuźni) |
| `("zaloz", uid)` | `{ ok, zalozone, przedmiot }` — egzemplarz wchodzi do walki |
| `("zdejmij", uid \| slot)` | `{ ok, zalozone }` |

`wsad = { [idSkładnika] = ile }` (najwyżej 4 rodzaje, stos ≤ 16 — Paweł 2.12.2026, wcześniej 4 — razem 4–16). Kraina wykucia
= kraina najlepszego składnika (D-283); `kraina` = nil wybiera ją sama, inna niż ta kraina → odmowa `zla_kraina`.
Podgląd przedmiotu liczy serwer (`szanse` ze slotem; okno pyta 0,35 s po zmianie wsadu). Od 16.12 (Karol, noc) okno w zakładce WEAPONS pokazuje oba możliwe przedmioty z szansą slotu („50% <miecz>”, „50% <tarcza>”) — dawniej „LIKELY: <miecz>”, a wypadała też tarcza. **Nazwy po angielsku:** `nazwa` przedmiotu w każdej odpowiedzi to `nazwa_en` z katalogów `swiat/postacie` (te same co w oknie Index), `nazwa` składnika — `nazwa_en` z `ustawienia.json` (polskie zostają tylko w danych). `statystyki` egzemplarza mają klucze statystyk kowala: `bron`, `pancerz`, `tarcza` (ułamek bloku),
`Strength`, `Constitution`, `Intelligence`, `Dexterity`, `Luck`.

## Styk enchantera — `ReplicatedStorage/Enchanter` (RemoteFunction, etap 2)
Ten sam serwer i profil co kuźnia (pakiet `kuznia`, pole `zaklecie = {id, rzadkosc}` egzemplarza). Osobny limit
1 zapytanie / 0,25 s (okno może wołać `Kuznia("stan")` i `Enchanter("stan")` naraz).

| Wywołanie | Odpowiedź |
|---|---|
| `("stan")` | `{ ok, rybki, przedmioty = { {uid, id, nazwa, slot, kraina, rzadkosc, statystyki, zaklecie, koszt, ikona, poziom, kiedy, zalozony} }, zaklecia = { {id, nazwa, opis, efekt, szansaWalki} }, szanse = {common = 60, rare = 28, epic = 10, legendary = 2}, szansaZadzialania = {common = 0.15, rare = 0.25, epic = 0.35, legendary = 0.5}, koszty = {las = 150, bagno = 400, dzungla = 700}, sloty = {"Weapon"} }` — `przedmioty` to tylko egzemplarze, które wolno zakląć (broń) |
| `("zaklnij", uid)` | `{ ok, zaklecie = {id, nazwa, rzadkosc, opis, szansa, szansaWalki, efekt}, poprzednie = (to samo) \| nil, rybki, koszt, przedmiot }`; tylko przy magu (≤ 16 st od punktu E sklepu magicznego) |

Odmowy (`{ ok = false, powod, tekst }`): `nie_masz` (cudzy, nieistniejący, nie-napis), `tylko_bron` (zbroja i inne
sloty), `za_malo_rybek` (+ `brakuje`, `koszt`), `za_daleko_mag`, `zle_argumenty` (każdy argument po `uid` — rzadkość
i zaklęcie losuje serwer), `zla_akcja`, `za_szybko`, `zajety`, `nieczynna`, `blad`. Rybki: `WydajZloto` (źródło
`Kuznia`, cel `zaklecie`) **przed** losowaniem. Nowe zaklęcie zastępuje poprzednie (odpowiedź zwraca `poprzednie` —
pytanie „poprzednie było rzadsze” zadaje okno przed wywołaniem). `zaklecie` egzemplarza jest też w `Kuznia("stan")`
(ten sam widok). `nazwa` zaklęcia jest po angielsku (Poison, Fire); polska nazwa w `ustawienia.json`.

**Zaklęcie w walce:** wpis `Modyfikatory` kuźni dostaje `zaklecie = id`, gdy broń-egzemplarz z zaklęciem jest
**założona** (`zaloz`); złożenie modyfikatorów StanGracza przenosi je do `bron.zaklecie` silnika. **Szansa
zadziałania jest dziś stała w silniku** (Jad 30%, Ogień 25% — `szansaWalki`), a nie według rzadkości (`szansa`):
Modyfikatory przenoszą tylko id zaklęcia, a premia silnika `szansa_zaklecia` ma granicę 0..1 (nie obniży Common do
15%). Zmiana wymaga pola w silniku (`src/server/Walka` + `tools/walka`), pola w złożeniu StanGracza i przebudowy
kopii silnika we wszystkich kontenerach walk — osobna praca.

## Zdarzenie `ReplicatedStorage/Kuznia/Scenka` (RemoteEvent, etap 2)
Serwer strzela `FireClient` do graczy ≤ 60 st od miejsca, jeden argument (tabela):
- po udanym `wykuj`: `{ kto = UserId, nazwa = DisplayName, miejsce = "kuznia", rzadkosc, slot, czas = 2.5 }`;
- po udanym `zaklnij`: `{ kto, nazwa, miejsce = "enchanter", rzadkosc, zaklecie, czas = 2.5 }`.
Scenka trwa `czas` s do błysku rzadkości (błysk ok. 0,5 s po nim); okno Pawła może się schować na `czas + 0,5` s.
`KlientScenekKuzni` odgrywa ją lokalnie w folderze `Workspace/KuzniaScenka_<miejsce>` (znika ok. 2,4 s po `czas`):
kuźnia — sylwetka nad kowadłem (kształt według slotu), iskry co ok. 0,5 s, kolor i błysk rzadkości (Epic i wyżej:
większy błysk, słup światła, więcej iskier); kowal kuje klipem `kucie` w pętli jak dotąd (KlientKowala — scenka go nie
przełącza); mag — krąg runiczny z części Neon nad ladą, iskry magii, błysk; mag gra klip `gest` rigu NPC (`NpcGra`,
`Polecenie:Invoke("graj", "sklep_magiczny", "gest")`). Dźwięki: odcinki arkusza efektów gry (`Workspace/DzwiekGra`).
Sterowania i kamery scenka nie dotyka.

**Do podpięcia u Pawła:** okno kuźni — `stan` / `szanse` / `wykuj` jak wyżej; okno ekwipunku — lista
`egzemplarze` z `stan` (z polem `zalozony`) i przy zakładaniu / zdejmowaniu egzemplarza wywołanie `("zaloz", uid)`
/ `("zdejmij", uid)` — dziś EQ zmienia tylko stan klienta, a do walki wchodzi to, co serwer ma w `zalozone`.
Okno enchantera — `Enchanter("stan")` (lista `przedmioty`, koszt, tabela szans) i `Enchanter("zaklnij", uid)` bez
innych argumentów; bęben odgrywa `zaklecie` z odpowiedzi; pytanie o rzadsze `poprzednie` przed wywołaniem. Oba okna —
`Kuznia/Scenka.OnClientEvent`: schować się na `czas` (+ ok. 0,5 s) i wrócić z wynikiem.

## Haczyki testowe (Studio, `Workspace/Kuznia/Sygnaly/SterowanieSerwera`)
`"zgodnosc"` · `"stan", gracz` · `"daj_skladniki", gracz, wsad` · `"daj_tokeny", gracz, kraina, n` ·
`"wykuj_ziarno", gracz, ziarno, kraina, slot, wsad` · `"lup", gracz, gatunek, wynik` · `"zaloz"` / `"zdejmij", gracz, uid` ·
`"mod", gracz` · `"zaklnij_ziarno", gracz, ziarno, uid` (bez sprawdzania odległości) · `"enchanter", gracz` (widok).

## Polecenia
```
python -B swiat/kuznia/dane.py                 # DaneKuzni.luau i DaneKuzniPrzypadki.luau z ustawień
python -B swiat/kuznia/testy/test_kuzni.py     # testy bez Studio
python -B swiat/kuznia/zbuduj.py [--sucho | --skrypty | --usun]
python -B swiat/kuznia/testy/proba_play.py     # próba w Play (sama włącza i wyłącza Play, bez zapisu postępu)
python -B swiat/kuznia/testy/proba_play_enchanter.py   # próba etapu 2 (enchanter i scenki)
python -B swiat/kuznia/testy/proba_play_pustynia.py    # Pustynia: łup, wykucie, legenda na kocie, EQ
```

## Dalej (plan z notatki danych)
4. ~~Enchanter~~ i 5. ~~Scenki~~ — etap 2 (wyżej). Zostało z nich: szansa zaklęcia według rzadkości w silniku (opis
wyżej), klip maga z różdżką (dziś `gest` z kosturem), „radość” kowala na koniec scenki (polecenie w KlientKowala). 6. Wygaszenie sklepów (E zbrojmistrza, sklep maga → enchanter, `sklep_proba --usun`,
`lup.wlaczony = false` u kowala, dawne przedmioty → egzemplarze Common). Ulepszanie (D-187) jako druga czynność kuźni.
7. D-283 — do decyzji ludzi (notatka D-283): ceny wsadu w Rybkach (dziś najtańszy wsad 4 sztuk daje najwięcej
Legendary), różne poziomy setów zbroi Bagna i Dżungli albo set wskazany składnikiem, węzły drzewka piszące
`DrzewkoKuzni_<rzadkość>`, przepisy specjalne (`przepisy.lista`).
