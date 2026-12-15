---
status: propozycja
---
# Poradnik v2 — dla wszystkich nowych graczy (wydanie od 15.12.2026, D-280)

Projekt i przebieg: `B&C/Gra/Poradnik v2 — przebieg Karola z 14.12 (propozycja).md`. Kontener `Workspace/Poradnik`
(atrybut `Wygenerowane`). **Na liście wydania** (`tools/publikacja_bc.json`, pakiet `poradnik`): w grze dostaje go każdy
nowy gracz. Kto nie dostaje: gracz z zapisem poradnika `koniec` albo `pominiety` (profil, pakiet `poradnik`) oraz gracz
z postępem bez wpisu poradnika — poziom > 1 albo choć jedna wygrana (`weteran` w `dane.py`). Ponowne wejście w trakcie
wraca do kroku z profilu (przeniesienie do celu kroku); dary poradnika (składniki po slime'ie, Diamenty na węzeł
drzewka) są zapisane w profilu (`dary`), więc nie powtarzają się. W próbach gry ze znacznikiem próby (`ZapisProbaDo`)
poradnik się nie włącza, chyba że kontener ma `PoradnikWProbie = true` (ustawia to tylko `testy/proba_play.py`;
w wydaniu ten atrybut jest zakazany).

**SKIP TUTORIAL** — biała pigułka pod linijką celu; okno potwierdzenia w stylu Candy („SKIP TUTORIAL?”, „You keep
everything you have now.”, KEEP GOING / SKIP). Po SKIP: profil `{ koniec, pominiety }`, gracz zostaje ze wszystkim,
co ma, bon wygasa, wskazówki celu gry wracają; poradnik już nie wraca.

**Kuźnia (plik Pawła, w porozumieniu, D-280):** wydawalny sygnał serwera `Workspace/Kuznia/Sygnaly/Poradnik`
(BindableFunction, tylko serwer): `"stan"` → `{ egzemplarzy, bronWReku, bronDoZaklecia, skladniki, tokeny }`,
`"dar"` → dołożenie składnika pierwszej krainy do `ile_skladnika` i token — tylko gracz z `PoradnikTrwa = true`, raz na
sesję serwera. Dla wszystkich graczy: pierwsze wykucie bez broni w ręku idzie w slot broni (zakładka WEAPONS),
a wykuta broń zakłada się sama (`zalozonoSamo` w odpowiedzi; klient okna kuźni przenosi ją do slotu EQ).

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
- **pierwsza broń** (haczyk `potem: pierwsza_bron`): po pierwszym wykuciu broń klasy w ręku — od 15.12 robi to sama
  kuźnia (slot broni i samo założenie, dla wszystkich); poradnik pokazuje wyskok „WEAPON EQUIPPED!”. Łup kowala z walk
  wstrzymany na czas poradnika (`swiat/kowal_proba` → `lup.wstrzymanie_atrybut`).

Walka gołymi łapami (start bez przedmiotów, zestaw kowala pusty): symulacja silnika walki, 800 walk na klasę i poziom
slime'a, 1. poziom gracza, D-272 (broń 9 z poziomu): ze szczęściem początkującego slime 1. poziomu 99,9–100%,
2. poziomu 99,1–99,4%, 3. poziomu 88,9% (Wojownik) – 94,5% (Zwiadowca); bez szczęścia (od drugiej walki) slime
1. poziomu 52–77%, 2. poziomu 7–28%, 3. poziomu 0–6%. Poradnik prowadzi do slime'a o najniższym poziomie i zaraz potem
do kuźni.

## Od zera u Karola (tylko Studio)

Atrybut kontenera `PoradnikOdNowa = true` (domyślny po pierwszej budowie) i konto z atrybutu `OdNowaDlaGracza`
(ustawia `zbuduj.py` w Studio przez `StudioService:GetUserId()` — numeru nie ma w repozytorium): każde Play tego konta
zaczyna poradnik od pierwszego kroku, a brama jest wtedy zamknięta tylko w pamięci serwera bramy. Poza Studio nic to
nie znaczy, a budowa do wydania (`--publikacja`) zdejmuje atrybut konta. `python -B swiat/poradnik/zbuduj.py
--skrypty --od-nowa | --bez-od-nowa`.

Haczyki prób (w wydaniu wycięte i usunięte): `Sygnaly/SterowanieProby` (serwer: `stan`, `zdarzenie`, `krok`, `start`,
`ponownie` — jak ponowne wejście, `pomin`) i `Sygnaly/SterowanieProbyKlienta` (klient: `stan`, `pomin`, `plansza`, …).

## Pliki

| Plik | Co to jest |
|---|---|
| `dane.py` | ustawienia (kroki, etapy, teksty EN, reguły strzałek, wygląd) + położenia ze znaczników miasteczka → `zrodla/DanePoradnika.luau` |
| `logika_poradnika.py` | lustro `zrodla/LogikaPoradnika.luau` (kto dostaje poradnik, profil, przejścia, bony, warunki końca) |
| `zrodla/SerwerPoradnika.server.luau` | serwer: start dla konta, krok w profilu, bony i dar, warunki końca, składniki po slime'ie, pierwsza broń, przeniesienie do celu |
| `zrodla/KlientPoradnika.client.luau` | klient: linijka celu, strzałki w świecie / przy krawędzi / w oknach, król przy celach, plansza petów, wyskoki, zasłona przejścia, pożegnanie |
| `zbuduj.py` | budowa w Studio: `--sucho`, `--skrypty`, `--od-nowa`, `--bez-od-nowa`, `--usun`, `--publikacja` |
| `testy/test_poradnika.py` | testy offline (dane, logika w luau_mini, źródła, styki z innymi pakietami, wydanie) |
| `testy/proba_play.py` | próba w Play: cały poradnik za strzałkami, zrzut każdego kroku (folder poza repo); `--do <krok> --ponownie --pomin` — ponowne wejście w połowie i SKIP TUTORIAL |
| `testy/proba_telefon.py` | próba na telefonie (Device Simulator, domyślnie Galaxy A06 poziomo): kroki ustawiane haczykiem, okna otwierane zdarzeniami gry, zrzut i geometria każdego kroku (wszystko na ekranie, nic z poradnika nie zasłania wskazanego przycisku, napisy nie ucięte). Bez klikania — kliknięcia z narzędzi Studio nie trafiają w symulowany ekran |

```
python -B swiat/poradnik/dane.py
python -B swiat/poradnik/testy/test_poradnika.py
python -B swiat/poradnik/zbuduj.py [--skrypty]
python -B swiat/poradnik/testy/proba_play.py <folder poza repo> [--do <krok>] [--ponownie] [--pomin]
python -B swiat/poradnik/testy/proba_telefon.py <folder poza repo> [--urzadzenie samsung_galaxy_a06]
```
