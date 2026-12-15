---
status: propozycja
tags: [produkcja, ekonomia, kuznia, bizuteria, ekwipunek, sprzedaz]
gra: bc
źródło: "Playtest #23 (Paweł 14.12.2026: „zrobienie możliwości sprzedawania przedmiotów tym menu kołowym, na razie jest coming soon”). Analiza i liczby: agent Pawła (druga sesja) 2026-12-15, bez wdrożenia i bez Studio."
---
# Sprzedaż przedmiotów — cennik (propozycja)

> [!info] Co to jest
> Projekt sprzedaży przedmiotów za Rybki z menu kołowego w EQ (#23 w [[Playtest 2026-12-13 — uwagi Pawła]], pomysł D-197 w [[Rejestr decyzji]]). **Nic tu nie jest decyzją** — ceny trzeba pokazać Pawłowi przed wdrożeniem. Kodu gry nie zmieniono.

## W skrócie
- **Sprzedaż jest potrzebna z powodu miejsca w plecaku, a nie dla Rybek.** Kuźnia mieści najwyżej 80 egzemplarzy, a gracz w modelu wykuwa ok. 140 przedmiotów na przejście. Plecak zapełnia się mniej więcej w jednej czwartej Dżungli i od tej chwili kuźnia odmawia z napisem „Your bag is full — sell some items first”. Sprzedać dziś nie da się wcale.
- **Rybek jest w grze za dużo:** gracz kończy grę z ok. 90 tys. niewydanych (model niżej, a [[Balans v5 — gra na ok. 8 godzin (propozycja)]] daje 116–132 tys.). Dlatego ceny mają być niskie.
- **Rekomendacja: wariant B.** Sprzedaż oddaje średnio ok. 24% Rybek wydanych na wykucie, a przez całą grę dokłada ok. 7% tego, co gracz zarabia w walkach. Kuć tylko po to, żeby sprzedawać, nigdy się nie opłaca.

## 1. Skąd gracz ma przedmioty i czyj to egzemplarz
| Źródło | Co trafia do EQ | Właściciel (serwer i profil) | Usuwanie lub rozbiórka dziś |
|---|---|---|---|
| **Kuźnia** — wykucie ze składników, tokenu krainy i Rybek | egzemplarz `{uid, id, rzadkosc, kraina, statystyki, oceny, zaklecie?}` | `swiat/kuznia` — `SerwerKuzni`, pakiet `kuznia` w profilu (`DanePakietu`), limit `egzemplarzeMaks` = 80 | **brak.** Dawne zniszczenie przy nieudanym ulepszeniu zniknęło po D-247. Klient ma już `Stan.usunWykuty(uid)` |
| **Biżuteria** — sakwy u maga (120 / 300 / 550 Rybek) i darmowa sakwa za Strażnika | egzemplarz `{uid, id, kraina, oceny, plus}`, **jeden na każdą z 33 sztuk** | `swiat/bizuteria` — `SerwerBizuterii`, pakiet `bizuteria`, limit 40 | duplikat łączy się sam (+1, najwyżej +5); po +5 gracz dostaje zwrot 50% ceny sakwy w Rybkach (`laczenie.zwrotPoMaks`). Klient ma `Stan.usunBizuterie(uid)` |
| **Kowal** — dawny łup z walk (10 / 30 / 50% wygranych: zwykły, rzadki, Strażnik) i broń startowa | jeden wpis na id `{poziom, zapas}`; łup to 7 leśnych przedmiotów Lv 1 klasy, każda kolejna sztuka zwiększa licznik `zapas` | `swiat/kowal_proba` — `SerwerKowala`, pakiet `kowal` | **rozbiórka zapasu → 3 materiały** (`rozbierz`). D-197 ją znosi. Łup jest dalej włączony (`lup.wlaczony = true`), a D-214 krok 6 zakłada jego wyłączenie |
| **Łup z walk** | składniki kuźni (1–3, 2–4 lub 3–6 sztuk), tokeny, Rybki, Gemy, darmowa sakwa za Strażnika, przedmiot kowala | składniki są w profilu kuźni, a przedmiot kowala w profilu kowala | — |
| Broń startowa (`podstawowe` kowala: Kamień na Kijku, Proca z Gałęzi, Różdżka z Patyka) | przedmiot kowala | kowal | — |

- **Pieniądze dopisuje tylko stan gracza.** Rybki spoza walki przechodzą przez `Sygnaly/Pety("przychod")`, a źródło musi być na liście `PAKIETY_PRZYCHODOW` (dziś tylko `PetyProba`). Gotowy wzór sprzedaży jednym wywołaniem to `Pety("sprzedaj")` (D-161): kopie i Rybki zmieniają się w jednym kroku, bez przerwy między nimi.
- **Składniki** też leżą w EQ (zakładka torby) i dziś menu SELL otwiera się także na nich. Proponuję ich nie sprzedawać, bo to one ograniczają kucie (szczegóły w punkcie 4).
- Wszystkie trzy serwery to prototypy, które działają tylko w Studio (`IsStudio` → `Destroy`).

## 2. Ekonomia — liczby
**Zarobek z walk.** Model `swiat/przejscie_gry/dlugosc_z_plikow.py` (pliki gry z 15.12, koło do S) policzony na 6 przejściach, po 2 na klasę. Sam podstawowy łup, bez premii drzewka, petów i setów (z nimi do +45%). Skrypt pomocniczy był poza repo.

| Kraina | Czas w krainie | Walki | Rybki z walk | Rybek na walkę | Rybek na minutę (z miastem) | Rybek na minutę samej walki | Wykuć |
|---|---:|---:|---:|---:|---:|---:|---:|
| Las | 57 min | 95 | 5,3 tys. | 57 | ok. 100 | 170 | 16,5 |
| Bagno | 110 min | 213 | 34,7 tys. | 157 | ok. 310 | 505 | 42,5 |
| Dżungla | 159 min | 341 | 119,6 tys. | 350 | ok. 750 | 1 245 | 80,5 |
| **Razem** | 5,4 h | ok. 650 | **ok. 160 tys.** | | | | **ok. 140** |

Wydatki w modelu: kuźnia ok. 48,6 tys., koło ocen ok. 8,1 tys. (ok. 230 rolek), jajka 11 tys. **Zostaje ok. 90 tys.** Rzadkości wykuć: Common 70%, Rare 18%, Epic 12%, Legendary 0,1%.

**Ile kosztuje przedmiot (dziś w plikach):**
| | Las | Bagno | Dżungla |
|---|---:|---:|---:|
| Wykucie (Rybki) + 1 token + 4–16 składników (model: 8, czyli ok. 4 wygrane) | 100 | 250 | 450 |
| Wykucie jako liczba walk (same Rybki) | ok. 1,8 | ok. 1,6 | ok. 1,3 |
| Rolka koła ocen | 15 | 40 | 75 |
| Ocena od F do S jednej statystyki (krok po kroku: koszt rolki ÷ szansa, razem ok. 8,8 rolki) | ok. 130 | ok. 350 | ok. 660 |
| Od F do SSS jednej statystyki (ok. 21,6 rolki) | ok. 325 | ok. 865 | ok. 1 620 |
| Zaklęcie u maga | 150 | 400 | 700 |
| Sakwa biżuterii | 120 | 300 | 550 |

Propozycja z pytania 208 (100 / 500 / 1 200 za wykucie) czeka. Cennik niżej jest ułamkiem kosztu wykucia, więc sam przesunie się razem z tymi cenami.

## 3. Cennik — wzór i trzy warianty
**Wzór (przedmiot z kuźni):** `cena = koszt wykucia[kraina] × udział[rzadkość] × mnożnik ocen (+ 10% ceny zaklęcia, jeśli broń je ma)`, zaokrąglona w dół, najmniej 1.
- **Mnożnik ocen** to średnia z ocen wszystkich statystyk egzemplarza: F ×1, D ×1,05, C ×1,1, B ×1,15, A ×1,25, S ×1,4, SS ×1,6, SSS ×1,8. Przy wykuciu wychodzi średnio ×1,12.
- **Biżuteria:** ten sam wzór, tylko w miejscu kosztu wykucia stoi cena sakwy krainy egzemplarza, a dochodzi mnożnik plusa `× (1 + 0,1 × plus)`.
- **Kowal** (leśne przedmioty Lv 1, w tym zapasy): jak Common z Lasu z oceną F.

**Udział w koszcie wykucia według rzadkości:**
| Wariant | Common | Rare | Epic | Legendary | Unique | Średni zwrot z wykucia | Przy najlepszym wsadzie (szczęście 192) | Sprzedaż przez całą grę |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A — skąpy (jak pety, D-161) | 8% | 15% | 30% | 80% | 150% | ok. 13% | ok. 32% | ok. 6,5 tys. (4% walk) |
| **B — zrównoważony (rekomendacja)** | **15%** | **25%** | **50%** | **120%** | **200%** | **ok. 24%** | **ok. 51%** | **ok. 11,5 tys. (7% walk)** |
| C — hojny | 25% | 40% | 75% | 200% | 300% | ok. 38% | ok. 80% | ok. 18,5 tys. (12% walk) |

**Ceny przy ocenie F (B; w nawiasach A / C):**
| Kraina | Common | Rare | Epic | Legendary | Unique |
|---|---:|---:|---:|---:|---:|
| Las (wykucie 100) | **15** (8 / 25) | **25** (15 / 40) | **50** (30 / 75) | **120** (80 / 200) | **200** (150 / 300) |
| Bagno (250) | **37** (20 / 62) | **62** (37 / 100) | **125** (75 / 187) | **300** (200 / 500) | **500** (375 / 750) |
| Dżungla (450) | **67** (36 / 112) | **112** (67 / 180) | **225** (135 / 337) | **540** (360 / 900) | **900** (675 / 1 350) |
| Biżuteria Las / Bagno / Dżungla (sakwa 120 / 300 / 550) | 18 / 45 / 82 | 30 / 75 / 137 | 60 / 150 / 275 | 144 / 360 / 660 | 240 / 600 / 1 100 |

Z ocenami cena rośnie najwyżej ×1,8 (wszystkie statystyki SSS). Przykład: Legendary z Dżungli SSS to 972 w wariancie B.

**Sprawdzenie dwóch warunków Pawła:**
1. **Wykucie i sprzedaż zawsze tracą Rybki.** W B wraca średnio 24% Rybek z wykucia, a nawet przy najlepszym wsadzie (16 składników Strażnika) 51%. Do tego przepadają składniki i token. Legendary sprzedaje się drożej, niż kosztowało jej wykucie (120%), ale wypada w 0,1–8% wykuć, więc średnia zostaje daleko pod kosztem. W C przy najlepszym wsadzie zwrot dochodzi do 80% — zapas jest mały.
2. **Koło ocen się nie zwraca.** Podniesienie jednej statystyki o stopień dodaje do ceny najwyżej kilka procent, czyli kilka do kilkudziesięciu Rybek. Rolki na ten stopień kosztują 17–625 Rybek. Przykład (Legendary z Dżungli): A → S daje +34 do ceny przy koszcie ok. 214 Rybek, SS → SSS daje +45 przy ok. 625.
3. **Sprzedaż a walka w tym samym czasie.** Porównanie „na sekundę” nie ma tu sensu: sprzedaż zamienia na Rybki przedmioty, które gracz już zdobył (5 przedmiotów w 15 s to więcej niż 15 s walki). Znaczenie mają dwie rzeczy. Po pierwsze, przez całą grę sprzedaż daje tylko ułamek zarobku z walk: w B ok. 7% w każdej krainie (Las ok. 0,4 tys., Bagno ok. 2,5 tys., Dżungla ok. 8,6 tys.). Po drugie, żaden przedmiot nie jest wart wielu walk. Zwykły przedmiot w B to 0,2–0,3 walki, Epic 0,65–1 walki, a Legendary z Dżungli 1,5–2,8 walki.
4. **Kowal:** ok. 70 zapasów na przejście po 15 Rybek to ok. 1 tys. Rybek, czyli niecały 1% zarobku.

## 4. Projekt wdrożenia (bez kodu)
1. **Właściciel = serwer, który ma egzemplarz w profilu.** Akcja `sprzedaj` trafia do każdego z nich:
   - `Kuznia("sprzedaj", uid, potwierdzam?)` w `SerwerKuzni`;
   - `Bizuteria("sprzedaj", uid, potwierdzam?)` w `SerwerBizuterii`;
   - opcjonalnie `KowalProba/Zdalne/Kuznia("sprzedaj", id, potwierdzam?)`: najpierw sprzedaje zapas, a bez zapasu sam przedmiot.

   Klient wybiera serwer po rodzaju definicji (wykuty, biżuteria, kowal). Na składnikach SELL się nie pokazuje (zamiast tego podpis „FORGE”).
2. **Cenę liczy tylko serwer** z egzemplarza w profilu: nowa funkcja `L.cenaSprzedazy(D, e)` w `LogikaKuzni` i `LogikaBizuterii`, z lustrem w Pythonie. Liczby idą do `ustawienia.json` w nowym bloku `sprzedaz`: udziały rzadkości, mnożniki ocen, udział zaklęcia, plus biżuterii, `potwierdzOd = "epic"`. Klient nigdy nie wysyła ceny. `widokEgzemplarza` i `stan` dostają pole `cena`, więc menu pokazuje „SELL 37” (przez `Liczby.skrot`) zamiast „SOON”.
3. **Walidacja i blokady.** Każde żądanie przechodzi przez obecny limit zapytań i sprawdzenie, czy `uid` jest napisem. Serwer odmawia, gdy:
   - egzemplarza nie ma w profilu → `nie_masz`;
   - **egzemplarz jest założony** (`zalozone[slot] == uid`, u kowala przymierzalnia lub `L.zalozone`) → `zalozony`;
   - to **broń startowa** (`podstawowe` kowala) → `startowa`;
   - to **ostatnia broń klasy:** kuźnia czyta pakiet `kowal` przez `DanePakietu("czytaj")` i odmawia, gdy po sprzedaży gracz nie miałby żadnej broni swojej klasy → `ostatnia_bron`;
   - inna akcja tego gracza jeszcze trwa (`st.zajety`, tak jak przy wykuciu i ulepszaniu) → `zajety`.
4. **Potwierdzenie Epic i wyżej (D-197) również po stronie serwera.** Bez `potwierdzam == true` serwer odmawia powodem `potwierdz` i odsyła `cena`. Klient wtedy pokazuje w menu „SELL 540? TAP AGAIN” i drugim dotknięciem wysyła żądanie z potwierdzeniem. Dzięki temu błąd w oknie nie sprzeda legendy. Proponuję pytać też o biżuterię z plusem ≥ 1, broń z zaklęciem i przedmiot z oceną S lub wyższą (Paweł: „żeby nie zeskrapować sobie jakiegoś itema broken”).
5. **Rybki i usunięcie przedmiotu w jednym kroku.** Proponowana nowa komenda stanu gracza, na wzór `Pety("sprzedaj")`, np. `DanePakietu("zapisz_z_przychodem", gracz, pakiet, nowaTabela, { ile, zrodlo, cel = "sprzedaz_przedmiotu" })`: zapis pakietu i dopisanie Rybek w jednym wywołaniu, bez przerwy między nimi. Do `PAKIETY_PRZYCHODOW` w `swiat/stan_gracza/dane.py` dochodzą `Kuznia` i `Bizuteria` (oraz `KowalProba`). Wersja bez zmian w stanie gracza: najpierw zapis bez egzemplarza, potem `Pety("przychod")`, a gdy przychód się nie uda — przywrócenie starej tabeli i odmowa `nieczynna`.
6. **Usunięcie z profilu:** nowa lista bez egzemplarza budowana ręcznie (`luau_mini` nie zna `table.remove`). Licznik `nastepny` się nie cofa, więc uid nie wraca. `odkryte` zostaje, więc Index pamięta przedmiot. U kowala `zapas − 1`, a bez zapasu usunięcie wpisu.
7. **Klient** (`EquipmentPanelClient`, plik Pawła; menu kołowe zmienia teraz inna sesja, więc to trzeba z nią uzgodnić). Po `ok`: `Stan.usunWykuty(uid)` albo `Stan.usunBizuterie(uid)` (u kowala ponowne pobranie oferty). Do tego krótki napis „+37” z ikoną Rybki i dźwięk monet. Licznik Rybek odświeży się sam z atrybutu `Gold`. Sprzedaje się z EQ w dowolnym miejscu, bez podchodzenia do kowala (D-197).
8. **Testy i ślad:**
   - `test_kuzni.py` i `test_bizuterii.py`: średni zwrot mniejszy niż koszt wykucia lub sakwy dla każdego wiersza tabeli szczęścia, ceny skrajne, blokady, lustro Python ↔ Luau;
   - próba w Play: sprzedaż Common, Epic bez i z potwierdzeniem, odmowy dla założonego i startowego przedmiotu, pełny plecak → sprzedaż → wykucie znów działa;
   - atrybuty kontenera `LicznikSprzedazy` i `OstatniaSprzedaz`.

   Questy liczą każdy przyrost `Gold` jako „Earn fish”. Sprzedaż też się tam doliczy, ale to bez znaczenia, bo kucie i sprzedaż tracą Rybki.

## Zdanie agenta (D-114)
**Zgadzam się z poprawką.**
- **Za:** bez sprzedaży kuźnia blokuje się w Dżungli (pełne 80 miejsc). Napis kuźni już obiecuje sprzedaż, a D-197 znosi rozbiórkę.
- **Poprawka 1 — ceny niskie (B, nie C).** Rybki już się nie mają na co rozejść. Sprzedaż ma robić miejsce w plecaku i dawać miłe „+Rybki”, a nie być źródłem dochodu.
- **Poprawka 2 — kolejność:**
  - najpierw kuźnia, bo to ona się blokuje;
  - biżuteria później albo wcale: 33 sztuki nigdy nie zapełnią 40 miejsc, a duplikaty łączą się same, więc sprzedaż biżuterii głównie grozi utratą plusów;
  - kowala lepiej nie obsługiwać sprzedażą zapasów, tylko wyłączyć jego łup (D-214 krok 6, jedna liczba).
- **Poprawka 3 — sprzedaż wielu naraz.** Ponad 60 zbędnych przedmiotów sprzedawanych po jednym z menu kołowego to męczarnia. W następnym kroku przyda się zaznaczanie wielu i „SELL ALL COMMON” (jak sprzedaż petów).
- **Zmienię zdanie, jeśli** playtest pokaże, że gracze nie wykuwają tyle, żeby zapełnić plecak, albo że po wejściu cen z pytania 208 Rybek zaczyna brakować. Wtedy wariant C byłby lepszy.

## Do ustalenia
**Cennik sprzedaży przedmiotów: który wariant wdrożyć?**
- B (rekomendacja): ok. 24% kosztu wykucia; Common z Lasu 15, Legendary z Dżungli 540.
- A: ok. 13% (jak pety); C: ok. 38%, przy najlepszym wsadzie zwrot do 80%.
- Biżuteria w pierwszej wersji: tak czy nie? Łup kowala: wyłączyć zamiast sprzedawać zapasy?

Szczegóły: tabela w rozdziale 3. Wszystkie warianty spełniają oba warunki Pawła (kucie i sprzedaż tracą Rybki; sprzedaż to kilka procent zarobku z walk). Różnią się tym, jak bardzo cieszy sprzedaż i ile Rybek dochodzi do i tak dużej nadwyżki.

## Stan implementacji
Decyzja: [[Rejestr decyzji]] D-277 (Paweł 15.12.2026) — cennik B, kuźnia i biżuteria od razu, MULTI SELL w EQ. Łup kowala bez sprzedaży (pytanie 225 w tej części otwarte).

**Serwery (agent Pawła, druga sesja, 15.12.2026) — tylko pliki w repo, w Studio jeszcze NIE wdrożone:**
- [x] Liczby w `swiat/kuznia/ustawienia.json` → blok `sprzedaz` (udziały 15/25/50/120/200%, mnożniki ocen F ×1 … SSS ×1,8, 10% ceny zaklęcia, potwierdzenie od Epic i od oceny S, 40 sztuk na wywołanie, kwota do 100 tys.). Biżuteria bierze te same liczby (jedno źródło) i dokłada swoje w `swiat/bizuteria/ustawienia.json` → `sprzedaz` (+10% za każdy plus, potwierdzenie od plusa 1).
- [x] Logika: `L.cenaSprzedazy`, `L.potwierdzSprzedaz`, `L.sprzedaz` w `LogikaKuzni.luau` i `LogikaBizuterii.luau` z lustrem w Pythonie (`logika_kuzni.py`, `logika_bizuterii.py`), przypadki wzorcowe w danych.
- [x] Serwery: akcja `sprzedaj` (lista uid, potwierdzenie) w `SerwerKuzni` i `SerwerBizuterii`; pole `cena` (i `potwierdz`) przy każdym egzemplarzu w widokach; blokady: założony, potwierdzenie, ostatnia broń klasy (kuźnia liczy też broń z pakietu kowala), limit sztuk i kwoty, zajętość.
- [x] Rybki: najpierw zapis profilu bez sprzedanych sztuk, potem `Pety("przychod")` stanu gracza; gdy przychód się nie uda, stara tabela wraca. `Kuznia` i `Bizuteria` dopisane do `PAKIETY_PRZYCHODOW` (`swiat/stan_gracza/dane.py`, `DaneStanu.luau`).
- [x] Testy: `test_kuzni.py` i `test_bizuterii.py` — ceny z tabel tej notatki, zwrot mniejszy niż koszt dla każdego wiersza tabeli szczęścia (przy najlepszym wsadzie ok. 51%), koło ocen się nie zwraca, blokady, lustro Python ↔ Luau na losowych listach.
- [x] Klient: `src/client/KuzniaSerwer.luau` przenosi `cena` i `potwierdz` do egzemplarzy okna.
- [ ] Okno EQ z MULTI SELL (sesja główna Pawła) i jego wpięcie w odpowiedzi serwerów.
- [ ] Wdrożenie w Studio: pakiety `kuznia`, `bizuteria` i moduł `DaneStanu` (SerwerStanu w Studio różni się od repozytorium — wdrażać ostrożnie), potem próba w Play.

## Powiązane
- [[Playtest 2026-12-13 — uwagi Pawła]] (#23)
- [[Kuźnia i enchanter — dane i balans (propozycja)]]
- [[Biżuteria — szkatułki, lista i łączenie duplikatów]]
- [[Balans v5 — gra na ok. 8 godzin (propozycja)]]
- [[Okno ekwipunku]]
- [[Rejestr decyzji]] (D-161, D-197, D-214, D-247, D-271)
- [[Pytania otwarte]] (99, 208)
- [[00 Start]]
