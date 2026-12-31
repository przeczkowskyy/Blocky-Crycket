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

**Znaki i krok petów (Karol 17.12.2026, po własnym przejściu):** „Wywal tą strzałkę. Wystarczy żółty wykrzyknik” — nad
celem w świecie zamiast żółtej strzałki z podpisem (BLACKSMITH, WIZARD…) stoi sam żółty „!” jak nad królem bramy
(`teksty.znak`), a w kroku „krol” nic (król bramy ma własny „!”, `znak_bez`). Slime: „dodaj temu slimowi po prostu żółtą
migającą obwódkę zamiast takiej strzałki” — Highlight na lokalnym widoku potwora `LasPasGra/Widoki/<id>` (`znak_obrys`,
`ui.obrys_*`). Strzałka przy krawędzi ekranu, gdy cel jest poza kadrem, zostaje. Krok zagrody: „Tutorial przy
zwierzakach dalej zbugowany. Po prostu pokaż, jak się zakłada, i tyle. Zrób w oknie UI petów ruch muszką” — plansza
3 kart usunięta; bez przeniesienia (`swiat: False`); strzałka na PETS, a w oknie petów kursor (rysunek
`assets/processed/Poradnik/KursorPoradnika.png`, numer z `assets/manifest.json`) chwyta peta z plecaka i przeciąga go na
wolne miejsce EQUIPPED, z podpisem DRAG A PET HERE (`pokaz` w `dane.py`). Od 22.12.2026 (uwaga Karola: „ten potworek nie powinien być auto założony”) pet z jajka
kupionego w poradniku czeka w plecaku (stan gracza przy blokadzie poradnika sam go nie zakłada), a pokaz trwa, aż gracz go
założy, najwyżej `maks_s` (45 s) przy otwartym oknie. Kto go nie założy, dostaje go po kroku od serwera (haczyk
`potem: zaloz_peta`). Gdy pet już idzie za graczem (dawny zapis), wystarczą dwie pętle pokazu (zdarzenie klienta nadal
nazywa się „plansza”). Pasek GOAL
(`swiat/wskazowki_gry`) zniknął z gry tego samego dnia.

**Obowiązkowy (D-282, Karol 15.12.2026):** „Poradnik jest obowiązowy, nie da się go pominąć. Gracz swoje pierwsze
przedmioty, misje i pety właśnie na nim zdobywa.” Przycisku SKIP TUTORIAL i okna potwierdzenia nie ma, a serwer nie
przyjmuje pominięcia od klienta (zdarzenie `pomin` jest pomijane).

**Nic za darmo (D-292, Karol 16.12.2026):** „W poradniku jednak nic nie powinno być za darmo”. Bonu nie ma — każdy
wydatek kroku idzie po pełnej cenie z Rybek, które król daje raz na profil po pierwszej rozmowie (`rybki.na_start`:
wykucie 100 + ulepszenie 3 × 15 + zaklęcie 150 + sakwa 120 + jajko leśne 300 + rzut mistrza 0 = **715**; wyskok
„+715 FISH”; `test_4a2` pilnuje zgodności z cenami w ustawieniach kuźni, biżuterii i petów). Do końca poradnika
**blokada w stanie gracza** (`SterowanieSerwera "poradnik"`, `{ wolno = { { zrodlo, cel, maks? } } }` przy każdym
wejściu w krok, `nil` na końcu): wolno wydać Rybki tylko na akcję bieżącego kroku (sakwa najwyżej cena jednej sakwy),
sprzedaż przedmiotów, biżuterii i petów zablokowana, bez kary za przegraną. Odmowę widać w czerwonym dymku na dole ekranu, bo u góry zasłaniał tytuł otwartego okna („Finish the tutorial
first!” / „You can sell after the tutorial!” — atrybut gracza `PoradnikOdmowa`). Koło ocen: po 3 pudłach krok
ulepszenia i tak idzie dalej (`rybki.proby_ulepszenia`). Napisy FREE / „IT'S FREE” usunięte.

**Po poradniku od zera (D-330, Karol 23.12.2026):** „Po skończeniu tutorialu gracz powinen startować z 0 rybek i 0
diamentów i z zerowymi questami do odchaczenia”. Koniec ostatniego kroku woła `SterowanieSerwera "po_poradniku"` stanu
gracza: Rybki → 0, Diamenty → 0 (także łup ze slime'a, Diamenty za poziom i nagroda z rzutu u mistrza gier).
- Zostają Diamenty kupione za Robuxy w trakcie poradnika: pole `r` pakietu `sklep_robux` (paczki, STARTER PACK, VIP).
- Tylko poradniki zaczęte od tej wersji (flaga `od_zera` w darach profilu). Bez zerowania: poradnik w toku ze starszej
  wersji i „od nowa” w Studio, bo tam gra prawdziwy zapis konta. W próbie ze znacznikiem zerowanie działa.
- Questy: gdy gracz ma `PoradnikTrwa`, postęp się nie liczy i nagród się nie odbiera (`src/server/Questy`); przypiąć cel
  wolno. Kod promocyjny w trakcie poradnika jest odrzucany i zostaje niezużyty (`src/server/Opcje`).
- Wynik widać w atrybucie kontenera `OstatnieZerowanie`; sprawdza to punkt P13b próby Play.

**Start przed królem (Karol 30.12.2026, krótsza droga do pierwszej walki):** poradnik przenosi gracza ok. 16 st przed króla
(`skok.krol_przed`), czyli poza zasięg scenki bramy (11 st). Gracz widzi króla i sam robi do niego kilka kroków, więc zasada
D-292 zostaje. Od 16.12 do 30.12 była tylko zmiana kierunku patrzenia (`skok.krol_obrot`) i ok. 55 st marszu. „!” nad królem,
linijka celu „TALK TO THE KING”. ~~Plansza petów idzie sama (D-292)~~ — od 17.12.2026 zamiast planszy kursor w oknie
petów (wyżej). **Król przy portalu** (D-292, `KrolPortalu.client.luau`,
osobny skrypt w kontenerze — zostaje po końcu poradnika): gracz z Forest Gem (`GemLasu`) i zamkniętym portalem widzi
króla przy gnieździe z „!” i dymkiem „Put the Forest Gem here!”; po włożeniu gemu król się żegna i znika.

**Ciche zabezpieczenie (uwaga agenta w D-282):** serwer liczy czas w grze w bieżącym kroku (`sek` w profilu, zapis co
30 s — ponowne wejście nie zeruje licznika). Krok, który przez `samo.limit_s` (330 s; walka ze slime'em 450 s) się nie
kończy, kończy serwer: najpierw dar kroku, potem zwykłe zdarzenie końca kroku. Dary: **kowal** — broń klasy w ręku
(kuźnia, `Sygnaly/Poradnik "bron"`: broń już w ręku → nic; wykuta broń w plecaku → zakłada; inaczej wykucie broni
pierwszej krainy ze składników daru, za Rybki ze startu), **biżuteria** — sztuka jak z sakwy (`Bizuteria/Sygnaly/Dar`,
losowa „common”, kraina las), **jajko** — pet z jajka kroku (`PetyProba/Sygnaly/SterowanieSerwera "kup"`, pełna cena
z Rybek ze startu). Pozostałe kroki przechodzą dalej bez daru (ulepszenie, zaklęcie i rzut to losowania bez gwarancji; składniki
po slime'ie i Diamenty drzewka daje samo wejście w następny krok). Dary biżuterii i jajka raz na profil (`dary`),
broń — kuźnia nic nie robi przy broni w ręku. Pomiar lejka: profil `samo` (kroki zakończone same), atrybut gracza
`PoradnikSamo` (ostatni taki krok), liczniki kontenera `Samoczynnych` i `OstatnieSamo` („krok:wynik”). Gracz nie widzi
przycisku ani napisu — dostaje po prostu następny krok.

~~Plansza petów przy otwartym oknie (D-282)~~ — plansza usunięta 17.12.2026.

**Kuźnia (plik Pawła, w porozumieniu, D-280):** wydawalny sygnał serwera `Workspace/Kuznia/Sygnaly/Poradnik`
(BindableFunction, tylko serwer): `"stan"` → `{ egzemplarzy, bronWReku, bronDoZaklecia, skladniki, tokeny }`,
`"dar"` → dołożenie składnika pierwszej krainy do `ile_skladnika` i token — tylko gracz z `PoradnikTrwa = true`, raz na
sesję serwera; `"bron"` (D-282) → broń klasy w ręku dla cichego zabezpieczenia (wyżej). Dla wszystkich graczy: pierwsze wykucie bez broni w ręku idzie w slot broni (zakładka WEAPONS),
a wykuta broń zakłada się sama (`zalozonoSamo` w odpowiedzi; klient okna kuźni przenosi ją do slotu EQ).

## Kroki (jedna mechanika: `dane.py` → `etapy`)

krol → slime → kowal → ulepszenie → mag → bizuteria → jajko → zagroda → drzewko → karczmarz → mistrz → koniec. Każdy
krok ma w danych: cel w świecie, jedyny dozwolony wydatek (`wydatek`; blokada `swiat/stan_gracza`, `SterowanieSerwera
"poradnik"`), dar, nazwane
przygotowanie, warunek końca (atrybut gracza, atrybut kontenera, walka, pakiet profilu, klient), radę po kroku
i haczyk „potem”. Strzałki w oknach Pawła to reguły w `okna.wskazowki` (pierwsza pasująca wygrywa; otwarte okno bez
reguły → strzałka na X albo LEAVE).

**Strzałki przyklejone do celu (Karol 20.12.2026, uwaga testerów „strzałki nad przyciskami nie nadążają za graczem”):**
położenie strzałek, „!” w świecie, strzałki przy krawędzi i kursora pokazu rysuje `BindToRenderStep` (priorytet Last,
po kamerze, tuż przed obrazem) z `AbsolutePosition` celu w tej samej klatce — wcześniej Heartbeat, klatkę za kamerą
i przeciąganym oknem; przycisk schowany między odświeżeniami gasi strzałkę od razu. Wybór celu (`odswiez`) ma własną
pętlę co `czasy.odswiez_s` i dodatkowo zaraz po kliknięciu, dotknięciu albo klawiszu — wyskoki nagrody i rady (3–4 s)
oraz przejście z zasłoną czekają w osobnej pętli i nie zatrzymują strzałek. Bujanie to przesunięcie względem celu.

Krok **drzewko** (D-297, Karol 17.12.2026): dar króla = `TUTORIAL_COST` (35 Diamentów) — gracz kupuje SKILL SLOT I
(15), potem pierwszą umiejętność swojej klasy (20, `SkillTreeData.FIRST_CLASS_SKILL`); warunek końca
`atrybut_gracza_wezly` (oba węzły w `SkillTree`), strzałki z warunkiem `wezel_nie_kupiony` i szukaniem po id węzła
(„klasa” = węzeł klasy gracza). W trakcie poradnika serwer drzewka (`src/server/SkillTree.server.luau`) sprzedaje tylko
te dwa węzły. Gracz ukończony / weteran / „pominiety” bez SKILL SLOT I dostaje je raz za darmo przy wejściu (haczyk
`ServerStorage/SkillTreeSerwer` → `start_umiejetnosci`; zastrzeżenie agenta w D-297).

Druga runda (14.12.2026, po próbie Karola):
- **karczmarz** — tablica questów Pawła (`OknoQuestow`): strzałka na TRACK (karta GOALS); od D-330 w poradniku nie ma
  czego odebrać; koniec, gdy zmieni się lista śledzonych albo odebranych w pakiecie profilu `questy`;
- **mistrz** — mistrz gier (`MistrzGier3D`): strzałka na ROLL, dozwolony wydatek na rzut (źródło `MistrzGier`; pierwszy
  rzut i tak darmowy z zasad mistrza); koniec = ruch pionka
  (`MistrzPole`, bez liczenia nil → 1 przy pierwszym otwarciu planszy);
- **przeniesienie zamiast chodzenia** (`D.skok`): po kroku klient czeka na spokój (bez scenek, okien, wyskoków), ściemnia
  ekran, serwer stawia postać na stoisku następnego celu przodem do niego (`RequestStreamAroundAsync`, `PivotTo`), kamera
  staje za plecami. Krok „krol”: tylko obrót przodem do króla, gdy jest dalej niż 25 st (D-292); po wygranej ze slime'em
  — z powrotem do kowala;
- **pierwsza broń** (haczyk `potem: pierwsza_bron`): po pierwszym wykuciu broń klasy w ręku — od 15.12 robi to sama
  kuźnia (slot broni i samo założenie, dla wszystkich); poradnik pokazuje wyskok „WEAPON EQUIPPED!”. Łup kowala z walk
  wstrzymany na czas poradnika (`swiat/kowal_proba` → `lup.wstrzymanie_atrybut`).

Walka gołymi łapami (start bez przedmiotów, zestaw kowala pusty): symulacja silnika walki, 800 walk na klasę i poziom
slime'a, 1. poziom gracza, D-272 (broń 9 z poziomu): ze szczęściem początkującego slime 1. poziomu 99,9–100%,
2. poziomu 99,1–99,4%, 3. poziomu 88,9% (Wojownik) – 94,5% (Zwiadowca); bez szczęścia (od drugiej walki) slime
1. poziomu 52–77%, 2. poziomu 7–28%, 3. poziomu 0–6%. Poradnik prowadzi do slime'a o najniższym poziomie i zaraz potem
do kuźni. Od 22.12.2026 premia nie obejmuje życia (`swiat/stan_gracza`, `SZCZESCIE_STATYSTYK`): ze szczęściem slime
1. / 2. / 3. poziomu 100 / 95–98 / 80–85%.

## Od zera u Karola (tylko Studio)

Atrybut kontenera `PoradnikOdNowa = true` (domyślny po pierwszej budowie) i konto z atrybutu `OdNowaDlaGracza`
(ustawia `zbuduj.py` w Studio przez `StudioService:GetUserId()` — numeru nie ma w repozytorium): każde Play tego konta
zaczyna poradnik od pierwszego kroku, a brama jest wtedy zamknięta tylko w pamięci serwera bramy. Poza Studio nic to
nie znaczy, a budowa do wydania (`--publikacja`) zdejmuje atrybut konta. `python -B swiat/poradnik/zbuduj.py
--skrypty --od-nowa | --bez-od-nowa`. Od 22.12.2026 wyłączone (Paweł: scena z królem nie ma się powtarzać); próba, że
scena gra raz: `tools/studio/proba_zapisu_krola.py`.

Haczyki prób (w wydaniu wycięte i usunięte): `Sygnaly/SterowanieProby` (serwer: `stan`, `zdarzenie`, `krok`, `start`,
`ponownie` — jak ponowne wejście, `pomin` — profil „pominiety” jak po SKIP z wersji 1365, `czas` — czas w bieżącym
kroku do próby zabezpieczenia) i `Sygnaly/SterowanieProbyKlienta` (klient: `stan`, `plansza`).

## Pliki

| Plik | Co to jest |
|---|---|
| `dane.py` | ustawienia (kroki, etapy, teksty EN, reguły strzałek, wygląd) + położenia ze znaczników miasteczka → `zrodla/DanePoradnika.luau` |
| `logika_poradnika.py` | lustro `zrodla/LogikaPoradnika.luau` (kto dostaje poradnik, profil, przejścia, wydatki kroków, warunki końca) |
| `zrodla/SerwerPoradnika.server.luau` | serwer: start dla konta, krok w profilu, blokada wydatków i Rybki na start, dar, warunki końca, składniki po slime'ie, pierwsza broń, przeniesienie do celu |
| `zrodla/KrolPortalu.client.luau` | klient: król przy gnieździe portalu po pierwszym bossie (D-292) |
| `zrodla/KlientPoradnika.client.luau` | klient: linijka celu, żółty „!” nad celem / obwódka slime'a / strzałka przy krawędzi, strzałki w oknach, kursor w oknie petów, król przy celach, wyskoki, zasłona przejścia, pożegnanie |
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
