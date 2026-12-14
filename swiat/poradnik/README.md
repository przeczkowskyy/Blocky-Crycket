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

krol → slime → kowal → ulepszenie → mag → bizuteria → jajko → zagroda → drzewko → koniec. Każdy krok ma w danych: cel
w świecie, bon na darmowy wydatek (`swiat/stan_gracza`, `SterowanieSerwera "bon"`), dar, nazwane przygotowanie,
warunek końca i radę po kroku. Strzałki w oknach Pawła to reguły w `okna.wskazowki` (pierwsza pasująca wygrywa;
otwarte okno bez reguły → strzałka na X).

## Od zera u Karola

Atrybut kontenera `PoradnikOdNowa = true` (domyślny po pierwszej budowie): każde Play zaczyna poradnik od pierwszego
kroku, a brama jest wtedy zamknięta tylko w pamięci serwera bramy (zapis bramy w profilu zostaje). `false` — postęp
z profilu, poradnik raz. `python -B swiat/poradnik/zbuduj.py --skrypty --od-nowa | --bez-od-nowa`.

## Pliki

| Plik | Co to jest |
|---|---|
| `dane.py` | ustawienia (kroki, etapy, teksty EN, reguły strzałek, wygląd) + położenia ze znaczników miasteczka → `zrodla/DanePoradnika.luau` |
| `logika_poradnika.py` | lustro `zrodla/LogikaPoradnika.luau` (kto dostaje poradnik, profil, przejścia, bony, warunki końca) |
| `zrodla/SerwerPoradnika.server.luau` | serwer: start dla konta, krok w profilu, bony i dar, warunki końca, składniki po slime'ie |
| `zrodla/KlientPoradnika.client.luau` | klient: linijka celu, strzałki w świecie / przy krawędzi / w oknach, król przy celach, plansza petów, wyskoki, pożegnanie |
| `zbuduj.py` | budowa w Studio: `--sucho`, `--skrypty`, `--od-nowa`, `--bez-od-nowa`, `--usun` (bez `--publikacja`) |
| `testy/test_poradnika.py` | testy offline (dane, logika w luau_mini, źródła, styki z innymi pakietami, wydanie) |
| `testy/proba_play.py` | próba w Play: cały poradnik za strzałkami, zrzut każdego kroku (folder poza repo) |

```
python -B swiat/poradnik/dane.py
python -B swiat/poradnik/testy/test_poradnika.py
python -B swiat/poradnik/zbuduj.py [--skrypty]
python -B swiat/poradnik/testy/proba_play.py <folder poza repo> [--do <krok>]
```
