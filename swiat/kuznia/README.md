# Kuźnia i enchanter — wykuwanie przedmiotów ze składników, zaklęcia (D-214)

Status: **etap 1 wdrożony w Studio 1.12.2026** (kroki 1–3 planu: składniki z potworów, pakiet logiki, serwer wykuwania
bez okna). Enchanter, scenki i wygaszenie sklepów — następne prace. D-214 zatwierdzona przez Karola 1.12.2026 na
propozycję Pawła (`B&C/Produkcja/Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01).md`). Liczby i
uzasadnienie: `B&C/Gra/Kuźnia i enchanter — dane i balans (propozycja).md`. Jedyne źródło liczb dla kodu:
`ustawienia.json` (liczby robocze, pytanie 146).

## Pliki
| Plik | Co to |
|---|---|
| `ustawienia.json` | liczby i teksty (składniki, szanse, koszty, ochrona, rzut statystyk, `mnoznik_nizszej_krainy` = 0,5) |
| `dane.py` | generator `zrodla/DaneKuzni.luau` z ustawień i katalogu kowala (pula = przedmioty stopni las/bagno/dzungla), `--sprawdz`; sprawdza gatunki z danymi potworów krain |
| `logika_kuzni.py` + `zrodla/LogikaKuzni.luau` | czysta logika z lustrem: szczęście wsadu, kraina z tokenu, szanse (interpolacja), losowanie rzadkości i przedmiotu, rzut statystyk, ochrona, wejście, zakładanie, wpis Modyfikatory |
| `zrodla/SerwerKuzni.server.luau` | zdalna funkcja, łup składników, płatność, egzemplarze, Modyfikatory, haczyki testowe |
| `zbuduj.py` | budowa kontenera `Workspace/Kuznia` (`--sucho`, `--skrypty`, `--usun`) |
| `testy/test_kuzni.py` | testy bez Studio (dane, kontrola Luau, lustro Python ↔ Luau, reguły i balans) |
| `testy/proba_play.py` | celowana próba w Play (K01–K09), wynik w `testy/wynik_play.json` |

## Jak to działa (serwer rozstrzyga wszystko)
- **Składniki z łupu:** serwer słucha `Sygnaly/WynikWalki` serwerów potworów (`LasPasGra`, `BagnoPasGra`,
  `DzunglaPasGra`, `LasPotwory`) — wygrana = składnik gatunku: zwykły 1 (+1 z szansą 50%), rzadki 2, strażnik 3;
  przegrana nic. Kod walk i stanu gracza bez zmian.
- **Profil:** `StanGracza/Sygnaly/DanePakietu`, pakiet `kuznia`: `{ skladniki = {id = n}, egzemplarze = { {uid, id,
  rzadkosc, statystyki, kraina, kiedy, zaklecie?} }, zalozone = {slot = uid}, odkryte = {id = true}, wykuc, bezEpika,
  nastepny, bilansTokenow }`. Najwyżej 80 egzemplarzy (`egzemplarzeMaks`).
- **Tokeny:** dostępne = atrybut `TokenyKrainy_<kraina>` (pisze StanGracza z łupu) + `bilansTokenow` (wykucie −1).
  Kuźnia atrybutu nie zmienia, więc łup kowala z przyrostu tokenów działa jak dawniej.
- **Rybki:** `WydajZloto` (źródło `Kuznia`, cel `wykucie`) **przed** losowaniem; odmowa = nic nie zabrane.
  `swiat/stan_gracza/dane.py` dopuszcza źródło `Kuznia` od 1.12.2026.
- **Walka:** założony egzemplarz zastępuje w swoim slocie przedmiot kowala — wpis `Modyfikatory` źródła `kuznia` =
  statystyki egzemplarza minus statystyki przedmiotu kowala założonego w tym slocie (+ blok tarczy, gdy kowal odjął go
  za brak tarczy). Przedmioty kowala czytamy jego modułami (tylko odczyt), co 2 s i po każdym założeniu.
  Założyć można egzemplarz własnej klasy przy poziomie ≥ wymaganego poziomu przedmiotu.
- **Dawny łup przedmiotów** z walk działa bez zmian; wyłącza go `swiat/kowal_proba/ustawienia.json → lup.wlaczony =
  false` (potem `dane.py` i `zbuduj.py --skrypty` kowala) — razem z wygaszeniem sklepów.

## Styk z oknami Pawła — `ReplicatedStorage/Kuznia` (RemoteFunction)
Tworzy go serwer kuźni w Play (z dzieckiem `Scenka`, RemoteEvent na scenki z etapu 5). Odmowa zawsze
`{ ok = false, powod, tekst }` (tekst po angielsku do pokazania graczowi). Limit 1 zapytanie / 0,25 s.

| Wywołanie | Odpowiedź |
|---|---|
| `("stan")` | `{ ok, klasa, klasaKatalogu, rybki, tokeny = {las, bagno, dzungla}, katalog = { {id, nazwa, slot, kraina, poziom, odkryty, ikona} }, skladniki = { {id, nazwa, ile, szczescie, kraina, ranga} }, granice = {min, max, sloty, stos}, koszty = {las, bagno, dzungla}, tabelaSzans = { {L, common, rare, epic, legendary} }, gwarancja = "rare" \| "epic" \| nil, unique = {aktywne, od, procent}, mnoznikNizszejKrainy, krainy = {las = 1, bagno = 2, dzungla = 3}, egzemplarze = { {uid, id, nazwa, slot, kraina, rzadkosc, statystyki, zaklecie, ikona, poziom, kiedy, zalozony} }, zalozone = {slot = uid} }` |
| `("szanse", kraina, wsad)` | `{ ok, kraina, szczescie, koszt, szanse = {common, rare, epic, legendary, unique}, gwarancja? }` — szanse w procentach, z gwarancją |
| `("wykuj", kraina, slot, wsad)` | `{ ok, przedmiot = {uid, id, nazwa, slot, kraina, rzadkosc, statystyki, ikona, poziom, …}, nowy, rybki, tokeny, koszt, szczescie, gwarancja? }`; tylko przy kowalu (≤ 16 st od punktu E kuźni) |
| `("zaloz", uid)` | `{ ok, zalozone, przedmiot }` — egzemplarz wchodzi do walki |
| `("zdejmij", uid \| slot)` | `{ ok, zalozone }` |

`wsad = { [idSkładnika] = ile }` (najwyżej 4 rodzaje, stos ≤ 4, razem 4–16). Szczęście liczy okno lokalnie:
składnik z krainy niższej niż token liczy `mnoznikNizszejKrainy` (0,5) swojej wartości; tabela szans liniowo między
wierszami. `statystyki` egzemplarza mają klucze statystyk kowala: `bron`, `pancerz`, `tarcza` (ułamek bloku),
`Strength`, `Constitution`, `Intelligence`, `Dexterity`, `Luck`.

**Do podpięcia u Pawła:** okno kuźni — `stan` / `szanse` / `wykuj` jak wyżej; okno ekwipunku — lista
`egzemplarze` z `stan` (z polem `zalozony`) i przy zakładaniu / zdejmowaniu egzemplarza wywołanie `("zaloz", uid)`
/ `("zdejmij", uid)` — dziś EQ zmienia tylko stan klienta, a do walki wchodzi to, co serwer ma w `zalozone`.

## Haczyki testowe (Studio, `Workspace/Kuznia/Sygnaly/SterowanieSerwera`)
`"zgodnosc"` · `"stan", gracz` · `"daj_skladniki", gracz, wsad` · `"daj_tokeny", gracz, kraina, n` ·
`"wykuj_ziarno", gracz, ziarno, kraina, slot, wsad` · `"lup", gracz, gatunek, wynik` · `"zaloz"` / `"zdejmij", gracz, uid` ·
`"mod", gracz`.

## Polecenia
```
python -B swiat/kuznia/dane.py                 # DaneKuzni.luau z ustawień
python -B swiat/kuznia/testy/test_kuzni.py     # testy bez Studio
python -B swiat/kuznia/zbuduj.py [--sucho | --skrypty | --usun]
python -B swiat/kuznia/testy/proba_play.py     # próba w Play (sama włącza i wyłącza Play, bez zapisu postępu)
```

## Dalej (plan z notatki danych)
4. Enchanter (serwer, zaklęcie w `Modyfikatory` → `bron.zaklecie`). 5. Scenki (`Kuznia/Scenka`, kowal `kucie`,
mag z różdżką). 6. Wygaszenie sklepów (E zbrojmistrza, sklep maga → enchanter, `sklep_proba --usun`,
`lup.wlaczony = false` u kowala, dawne przedmioty → egzemplarze Common). Ulepszanie (D-187) jako druga czynność kuźni.
