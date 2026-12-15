---
status: propozycja
---
# Poradnik v2 — obowiązkowy dla wszystkich nowych graczy (wydanie od 15.12.2026, D-280; D-282)

Projekt i przebieg: `B&C/Gra/Poradnik v2 — przebieg Karola z 14.12 (propozycja).md`. Kontener `Workspace/Poradnik`
(atrybut `Wygenerowane`). **Na liście wydania** (`tools/publikacja_bc.json`, pakiet `poradnik`): w grze dostaje go każdy
nowy gracz. Kto nie dostaje: gracz z zapisem poradnika `koniec` albo `pominiety` (profil, pakiet `poradnik`; „pominiety”
mają tylko gracze, którzy w wersji 1365 nacisnęli SKIP — poradnik im nie wraca) oraz gracz z postępem bez wpisu
poradnika — poziom > 1 albo choć jedna wygrana (`weteran` w `dane.py`). Ponowne wejście w trakcie
wraca do kroku z profilu (przeniesienie do celu kroku); dary poradnika (składniki po slime'ie, Diamenty na węzeł
drzewka) są zapisane w profilu (`dary`), więc nie powtarzają się. W próbach gry ze znacznikiem próby (`ZapisProbaDo`)
poradnik się nie włącza, chyba że kontener ma `PoradnikWProbie = true` (ustawia to tylko `testy/proba_play.py`;
w wydaniu ten atrybut jest zakazany).

**Obowiązkowy (D-282, Karol 15.12.2026):** „Poradnik jest obowiązowy, nie da się go pominąć. Gracz swoje pierwsze
przedmioty, misje i pety właśnie na nim zdobywa.” Przycisku SKIP TUTORIAL i okna potwierdzenia nie ma, a serwer nie
przyjmuje pominięcia od klienta (zdarzenie `pomin` jest pomijane).

**Ciche zabezpieczenie (uwaga agenta w D-282):** serwer liczy czas w grze w bieżącym kroku (`sek` w profilu, zapis co
30 s — ponowne wejście nie zeruje licznika). Krok, który przez `samo.limit_s` (330 s; walka ze slime'em 450 s) się nie
kończy, kończy serwer: najpierw dar kroku, potem zwykłe zdarzenie końca kroku. Dary: **kowal** — broń klasy w ręku
(kuźnia, `Sygnaly/Poradnik "bron"`: broń już w ręku → nic; wykuta broń w plecaku → zakłada; inaczej wykucie broni
pierwszej krainy ze składników daru, za darmo z bonem kroku), **biżuteria** — sztuka jak z sakwy (`Bizuteria/Sygnaly/Dar`,
losowa „common”, kraina las), **jajko** — pet z jajka kroku (`PetyProba/Sygnaly/SterowanieSerwera "kup"`, za darmo
z bonem). Pozostałe kroki przechodzą dalej bez daru (ulepszenie, zaklęcie i rzut to losowania bez gwarancji; składniki
po slime'ie i Diamenty drzewka daje samo wejście w następny krok). Dary biżuterii i jajka raz na profil (`dary`),
broń — kuźnia nic nie robi przy broni w ręku. Pomiar lejka: profil `samo` (kroki zakończone same), atrybut gracza
`PoradnikSamo` (ostatni taki krok), liczniki kontenera `Samoczynnych` i `OstatnieSamo` („krok:wynik”). Gracz nie widzi
przycisku ani napisu — dostaje po prostu następny krok.

**Plansza petów przy otwartym oknie** (D-282, telefon): liczona obok panelu okna (pod, nad, z prawej, z lewej) w skali do
0,62 skali ekranu; gdy obok nie mieści się co najmniej 0,75 tej wielkości (mały telefon), stoi u góry ekranu na pasie
tytułu okna — nie zasłania przycisków okna petów (wcześniej w prawym dolnym rogu zasłaniała kartę peta i UNEQUIP).

**Kuźnia (plik Pawła, w porozumieniu, D-280):** wydawalny sygnał serwera `Workspace/Kuznia/Sygnaly/Poradnik`
(BindableFunction, tylko serwer): `"stan"` → `{ egzemplarzy, bronWReku, bronDoZaklecia, skladniki, tokeny }`,
`"dar"` → dołożenie składnika pierwszej krainy do `ile_skladnika` i token — tylko gracz z `PoradnikTrwa = true`, raz na
sesję serwera; `"bron"` (D-282) → broń klasy w ręku dla cichego zabezpieczenia (wyżej). Dla wszystkich graczy: pierwsze wykucie bez broni w ręku idzie w slot broni (zakładka WEAPONS),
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
`ponownie` — jak ponowne wejście, `pomin` — profil „pominiety” jak po SKIP z wersji 1365, `czas` — czas w bieżącym
kroku do próby zabezpieczenia) i `Sygnaly/SterowanieProbyKlienta` (klient: `stan`, `plansza`).

## Pliki

| Plik | Co to jest |
|---|---|
| `dane.py` | ustawienia (kroki, etapy, teksty EN, reguły strzałek, wygląd) + położenia ze znaczników miasteczka → `zrodla/DanePoradnika.luau` |
| `logika_poradnika.py` | lustro `zrodla/LogikaPoradnika.luau` (kto dostaje poradnik, profil, przejścia, bony, warunki końca) |
| `zrodla/SerwerPoradnika.server.luau` | serwer: start dla konta, krok w profilu, bony i dar, warunki końca, składniki po slime'ie, pierwsza broń, przeniesienie do celu |
| `zrodla/KlientPoradnika.client.luau` | klient: linijka celu, strzałki w świecie / przy krawędzi / w oknach, król przy celach, plansza petów, wyskoki, zasłona przejścia, pożegnanie |
| `zbuduj.py` | budowa w Studio: `--sucho`, `--skrypty`, `--od-nowa`, `--bez-od-nowa`, `--usun`, `--publikacja` |
| `testy/test_poradnika.py` | testy offline (dane, logika w luau_mini, źródła, styki z innymi pakietami, wydanie) |
| `testy/proba_play.py` | próba w Play: cały poradnik za strzałkami, zrzut każdego kroku (folder poza repo); `--do <krok> --ponownie` — ponowne wejście w połowie; `--samo` — ciche zabezpieczenie (kowal, biżuteria, jajko: czas kroku przez haczyk `czas`), ponowne wejście po nim i profil „pominiety” z 1365 |
| `testy/proba_telefon.py` | próba na telefonie (Device Simulator, domyślnie Galaxy A06 poziomo): kroki ustawiane haczykiem, okna otwierane zdarzeniami gry, zrzut i geometria każdego kroku (wszystko na ekranie, nic z poradnika nie zasłania wskazanego przycisku, napisy nie ucięte, plansza petów nie zasłania przycisków otwartego okna — D-282). Bez klikania — kliknięcia z narzędzi Studio nie trafiają w symulowany ekran |

```
python -B swiat/poradnik/dane.py
python -B swiat/poradnik/testy/test_poradnika.py
python -B swiat/poradnik/zbuduj.py [--skrypty]
python -B swiat/poradnik/testy/proba_play.py <folder poza repo> [--do <krok>] [--ponownie] [--samo]
python -B swiat/poradnik/testy/proba_telefon.py <folder poza repo> [--urzadzenie samsung_galaxy_a06|iphone_14] [--tylko zagroda]
```
