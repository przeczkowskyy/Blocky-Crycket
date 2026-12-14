---
status: propozycja
---
# Poradnik v2 — prototyp tylko u Karola (14.12.2026)

Projekt i przebieg: `B&C/Gra/Poradnik v2 — przebieg Karola z 14.12 (propozycja).md`. Kontener `Workspace/Poradnik`
(atrybut `Wygenerowane`). **Działa tylko w Studio, tylko dla konta z atrybutu kontenera `TylkoDlaGracza`** (numer
ustawia `zbuduj.py` w Studio przez `StudioService:GetUserId()` — nie ma go w repozytorium) i **nie wchodzi do wydania**
(`tools/publikacja_bc.json` → `poza_wydaniem`). W próbach gry ze znacznikiem próby (`ZapisProbaDo`) się nie włącza,
chyba że kontener ma `PoradnikWProbie = true` (ustawia to tylko `testy/proba_play.py`).

## Kroki (jedna mechanika: `dane.py` → `etapy`)

krol → slime → kowal → ulepszenie → mag → bizuteria → jajko → zagroda → drzewko → karczmarz → mistrz → koniec. Każdy
krok ma w danych: cel w świecie, bon na darmowy wydatek (`swiat/stan_gracza`, `SterowanieSerwera "bon"`), dar, nazwane
przygotowanie, warunek końca (atrybut gracza, atrybut kontenera, walka, pakiet profilu, klient), radę po kroku
i haczyk „potem”. Strzałki w oknach Pawła to reguły w `okna.wskazowki` (pierwsza pasująca wygrywa; otwarte okno bez
reguły → strzałka na X albo LEAVE).

Druga runda (14.12.2026, po próbie Karola):
- **karczmarz** — tablica questów Pawła (`OknoQuestow`): strzałka na CLAIM (gdy daily „STUDENT” po drzewku jest gotowy)
  albo TRACK; koniec, gdy zmieni się lista śledzonych albo odebranych w pakiecie profilu `questy`;
- **mistrz** — mistrz gier (`MistrzGier3D`): strzałka na ROLL, bon na rzut (źródło `MistrzGier`); koniec = ruch pionka
  (`MistrzPole`, bez liczenia nil → 1 przy pierwszym otwarciu planszy);
- **przeniesienie zamiast chodzenia** (`D.skok`): po kroku klient czeka na spokój (bez scenek, okien, wyskoków), ściemnia
  ekran, serwer stawia postać na stoisku następnego celu przodem do niego (`RequestStreamAroundAsync`, `PivotTo`), kamera
  staje za plecami. Krok „krol”: tylko gdy król jest dalej niż 25 st; po wygranej ze slime'em — z powrotem do kowala;
- **pierwsza broń** (haczyk `potem: pierwsza_bron`): po pierwszym wykuciu broń klasy w ręku — u Wojownika okno kuźni
  losuje broń albo tarczę, więc po tarczy król dokuwa broń (`wykuj_ziarno`, tylko Studio); broń zakładana haczykiem
  kuźni `zaloz`. Łup kowala z walk wstrzymany na czas poradnika (`swiat/kowal_proba` → `lup.wstrzymanie_atrybut`).

Walka gołymi łapami (start bez przedmiotów, zestaw kowala pusty): symulacja silnika walki, 800 walk na klasę i poziom
slime'a, 1. poziom gracza, D-272 (broń 9 z poziomu): ze szczęściem początkującego slime 1. poziomu 99,9–100%,
2. poziomu 99,1–99,4%, 3. poziomu 88,9% (Wojownik) – 94,5% (Zwiadowca); bez szczęścia (od drugiej walki) slime
1. poziomu 52–77%, 2. poziomu 7–28%, 3. poziomu 0–6%. Poradnik prowadzi do slime'a o najniższym poziomie i zaraz potem
do kuźni.

## Od zera u Karola

Atrybut kontenera `PoradnikOdNowa = true` (domyślny po pierwszej budowie): każde Play zaczyna poradnik od pierwszego
kroku, a brama jest wtedy zamknięta tylko w pamięci serwera bramy (zapis bramy w profilu zostaje). `false` — postęp
z profilu, poradnik raz. `python -B swiat/poradnik/zbuduj.py --skrypty --od-nowa | --bez-od-nowa`.

## Pliki

| Plik | Co to jest |
|---|---|
| `dane.py` | ustawienia (kroki, etapy, teksty EN, reguły strzałek, wygląd) + położenia ze znaczników miasteczka → `zrodla/DanePoradnika.luau` |
| `logika_poradnika.py` | lustro `zrodla/LogikaPoradnika.luau` (kto dostaje poradnik, profil, przejścia, bony, warunki końca) |
| `zrodla/SerwerPoradnika.server.luau` | serwer: start dla konta, krok w profilu, bony i dar, warunki końca, składniki po slime'ie, pierwsza broń, przeniesienie do celu |
| `zrodla/KlientPoradnika.client.luau` | klient: linijka celu, strzałki w świecie / przy krawędzi / w oknach, król przy celach, plansza petów, wyskoki, zasłona przejścia, pożegnanie |
| `zbuduj.py` | budowa w Studio: `--sucho`, `--skrypty`, `--od-nowa`, `--bez-od-nowa`, `--usun` (bez `--publikacja`) |
| `testy/test_poradnika.py` | testy offline (dane, logika w luau_mini, źródła, styki z innymi pakietami, wydanie) |
| `testy/proba_play.py` | próba w Play: cały poradnik za strzałkami, zrzut każdego kroku (folder poza repo) |

```
python -B swiat/poradnik/dane.py
python -B swiat/poradnik/testy/test_poradnika.py
python -B swiat/poradnik/zbuduj.py [--skrypty]
python -B swiat/poradnik/testy/proba_play.py <folder poza repo> [--do <krok>]
```
