---
status: propozycja
tags: [produkcja, ekonomia, diamenty, drzewko, walka, monetyzacja]
gra: bc
źródło: "Playtest #21 (Paweł 14.12.2026: „powinno się ich może dostawać trochę z walk też, bo sam level bardzo długo schodzi, robienie drzewka”). Analiza i liczby: agent Pawła (druga sesja) 2026-12-15, bez wdrożenia i bez Studio."
---
# Diamenty z walk — liczby (propozycja)

> [!info] Co to jest
> Liczby do punktu #21 w [[Playtest 2026-12-13 — uwagi Pawła]]: skąd dziś są Diamenty, ile kosztuje drzewko, jak szybko gracz je wypełnia i trzy warianty dropu Diamentów z walk. **Nic tu nie jest decyzją.** Kodu gry nie zmieniono. Kierunek jest już zatwierdzony: D-099 (Gemy „za walki” i „za poziom”) oraz D-057 („Gemy rzadko wypadają też z potworów”) w [[Rejestr decyzji]]. Otwarte są tylko liczby. Pytanie: 226 w [[Pytania otwarte]].

## W skrócie
- **Darmowy gracz zbiera przez całą grę ok. 800 Diamentów. Drzewko kosztuje 6,9–7,6 tys.** Na koniec gry ma więc ok. 11% drzewka, czyli 38 z 133 poziomów węzłów u Wojownika. Po grze wpada ok. 70 Diamentów na godzinę, więc pełne drzewko za darmo to ok. 100 godzin.
- **Drop z walk już istnieje, ale prawie go nie widać.** Zwykły potwór daje 1 Diament z szansą 1%, rzadki z szansą 5%, Strażnik z szansą 15%. Na całe przejście to ok. 10 Diamentów. Kafel DIAMONDS na karcie wyniku walki prawie zawsze pokazuje „—”.
- **Rekomendacja: W2 „kropla + elity”.** Zwykła wygrana daje 10% szansy na 2 / 4 / 6 Diamentów (Las / Bagno / Dżungla). Rzadki potwór (elita) daje zawsze 5 / 8 / 12. Za całą grę wychodzi ok. 1 300 Diamentów (+60%), czyli 17% drzewka. Po grze ok. 190 na godzinę zamiast 70. Pełne drzewko za darmo zajmuje ok. 38 h zamiast ok. 105 h. Dodatek za całą grę to mniej więcej jedna najmniejsza paczka w sklepie (500 za 49 R$).

## 1. Skąd dziś są Diamenty
| Źródło | Ile | Gdzie w kodzie |
|---|---|---|
| Awans | 10 za każdy poziom | `swiat/stan_gracza/dane.py` → `GEMY_ZA_POZIOM`, `przyznajPunkty` w `SerwerStanu` |
| Pierwsze pokonanie Strażnika krainy | 100, raz na gatunek | `GEMY_ZA_STRAZNIKA`, `przyjmijLup` (profil `straznicy`) |
| Łup z walki (los) | 1 szt.: zwykły 1% (Muchomornik 1,2%), rzadki 5%, Strażnik 15% | `szansa_gemow` w `tools/walka/dane_walki.json` → `Przeciwnicy.losujLup`. Bagno i Dżungla kopiują łup Lasu według rangi (`przeciwnicy.py`) |
| Questy jednorazowe | 10 (poziom 5), 25 (poziom 10), 15 (10 jajek), 10 (plansza), 20 (5 000 Rybek) — razem 80 | `src/server/Questy.server.luau` |
| Questy dzienne | 3 (500 Rybek) + 2 (zakup w drzewku) = 5 na dzień | jw. |
| Mistrz gier | ok. 1,8 Diamentu na rzut na planszy 1 (× numer planszy) + gwiazda 10 × plansza. Pierwszy rzut darmowy co 4 h, potem 50 → ×1,6 → najwyżej 2 000 Rybek | `src/server/MistrzGier.server.luau`. W praktyce wymiana Rybek na Diamenty (ok. 350–550 Rybek za Diament). Stan planszy trwa tylko do końca sesji |
| Poradnik (prototyp u Karola) | jednorazowo tyle, ile kosztuje pierwszy węzeł | `swiat/poradnik` |
| Start | 0 (zapis włączony; 1 000 z `PlayerStatsDefaults` to wartość testowa, którą zapis nadpisuje u nowego gracza) | `D.zapis.start.gemy` |

**Na co się je wydaje:** wyłącznie na drzewko umiejętności. Innego miejsca na Diamenty dziś nie ma, więc każdy darmowy Diament zastępuje dokładnie jeden kupiony.

## 2. Ile kosztuje drzewko (po D-276)
Cena poziomu węzła: `(10 + 5 × głębokość) × poziom`. Węzeł startowy zakładki kosztuje 10 (`src/shared/SkillTreeData.luau`). Węzły schowane (D-276 C) nie są liczone.

| Klasa | Zakładka HERO | Zakładka PETS | Razem | Poziomów węzłów |
|---|---:|---:|---:|---:|
| Wojownik | 6 385 | 1 185 | **7 570** | 133 |
| Zwiadowca, Mag | 5 725 | 1 185 | **6 910** | 124 |

Wojownik płaci więcej, bo ma pięć umiejętności z pięcioma poziomami (Zwiadowca i Mag mają po trzy). Pierwsze poziomy są tanie (15–30), ostatnie poziomy głębokich węzłów kosztują 125–150. Im dalej, tym rzadziej gracz może coś kupić.

## 3. Tempo dziś (model)
Model: `swiat/przejscie_gry/dlugosc_z_plikow.py` (typowy gracz z kuźnią, koło do S). Liczy go `diamenty_krain.py` w plikach pomocniczych drugiej sesji, 2 przejścia na klasę, mediana. To symulacja na silniku walki, nie pomiar na graczach.

| Kraina | Czas | Walki (wygrane zwykłe / rzadkie) | Poziomy | Diamenty dziś |
|---|---:|---:|---:|---:|
| Las | ok. 57 min | 95 (67 / 3) | 1 → 8–9 | ok. 195 (75 za poziomy, 100 za Strażnika, 20 z questu i poradnika) |
| Bagno | ok. 1 h 50 min | 213 (156 / 9) | 8–9 → 22 | ok. 260 (135, 100, 25 z questu, ok. 2 z łupu) |
| Dżungla | ok. 2 h 40 min | 340 (312 / 12) | 22 → 42 | ok. 305 (200, 100, ok. 4 z łupu) |
| **Razem** | **ok. 5 h 25 min** | **ok. 650** | **42** | **ok. 810** (z resztą questów) |

- **Na godzinę:** ok. 150 Diamentów w głównej grze. Po grze (farma w Dżungli, ok. 9 min na poziom) zostaje ok. 70 na godzinę i ta liczba spada, bo każdy kolejny poziom trwa dłużej.
- **Drzewko:** 810 Diamentów kupuje ok. 38 najtańszych poziomów węzłów. Do pełnego drzewka zostaje ok. 6 750 Diamentów, czyli ok. 100 godzin farmy.
- **Uwaga do tempa:** model przechodzi grę w 5,4 h. Wcześniejszy pomiar, sprzed etapu 1 balansu (10.12), dawał 72–93 min. Paweł przeszedł grę samymi walkami. Jeśli prawdziwi gracze grają szybciej niż model, Diamentów za poziomy jest tyle samo (42 poziomy), a mniej jest tylko godzin. Drop z walk liczy się od liczby walk, a nie od czasu.

## 4. Warianty dropu z walk
Liczby na krainę to dodatek do dzisiejszych ok. 810. Mediany walk z tabeli wyżej. Strażnik za pierwszym razem dalej daje 100.

### W1. Elity i Strażnicy
- Rzadki potwór (Leśny Troll i jego odpowiedniki) **zawsze** daje 5 / 8 / 12 Diamentów (Las / Bagno / Dżungla). Strażnik pokonany kolejny raz daje 15 / 25 / 40. Zwykłe potwory bez zmian (1%).
- **Dodatek:** Las +15, Bagno +70, Dżungla +145, razem **ok. +230 → ok. 1 040 za grę (14% drzewka)**. Po grze ok. 120 na godzinę (rzadki w Dżungli pojawia się ok. 4–5 razy na godzinę).
- **Plus:** nagroda za trudną walkę, farmę ogranicza czas odrodzenia elity (pytanie 220). **Minus:** zwykła walka dalej nie daje nic, a o to prosił Paweł.

### W2. Kropla z każdej walki + elity (rekomendacja)
- Każda **wygrana** ze zwykłym potworem: **10% szansy na 2 / 4 / 6 Diamentów** (Las / Bagno / Dżungla), średnio 0,2 / 0,4 / 0,6 na walkę. Elity jak w W1 (5 / 8 / 12 zawsze). Dzisiejszy 1% znika, zastępuje go nowa szansa.
- **Dodatek:** Las +27, Bagno +132, Dżungla +327, razem **ok. +490 → ok. 1 300 za grę (17% drzewka, 51 poziomów węzłów zamiast 38)**. W głównej grze ok. 240 na godzinę zamiast 150 (**+60%**). Po grze **ok. 190 na godzinę zamiast 70 (×2,8)**. Pełne drzewko za darmo: **ok. 38 h zamiast ok. 105 h**.
- **Odczucie:** Diament na karcie wyniku co ok. 10. walkę, w Dżungli od razu 6. Gracz w Lesie ma średnio co ok. 5–10 minut nowy węzeł albo poziom węzła, a nie co kwadrans. Drop rośnie z krainą, więc farma w Lesie (szybkie walki na wysokim poziomie) się nie opłaca.

### W3. Pierwsza wygrana z gatunkiem
- Jednorazowo za każdy z 15 gatunków: zwykły 10 / 15 / 20, rzadki 20 / 30 / 40 (Las / Bagno / Dżungla). Komunikat w stylu „NEW MONSTER! +15 Gems”.
- **Dodatek:** Las +50, Bagno +75, Dżungla +100, razem **ok. +225 → ok. 1 040 za grę (14%)**. Po grze nic.
- **Plus:** zero ryzyka dla sklepu, dobry „bestiariusz” na start. **Minus:** nie pomaga w tym, co Paweł opisał (długa droga do kolejnych węzłów w środku i po grze).

### Porównanie ze sklepem
Dzisiejsze ceny w sklepie to atrapy (`src/shared/SklepRobuxDane.luau`): 500 Diamentów za 49 R$, 2 500 za 199 R$, 12 000 za 799 R$. Wychodzi ok. 10–15 Diamentów za 1 R$.

| | Za darmo przez grę | Wartość w R$ (paczka 500 / 49) | Ile brakuje do pełnego drzewka (Wojownik) | Ile R$ zapłaci kupujący, żeby dokończyć |
|---|---:|---:|---:|---|
| Dziś | ok. 810 | ok. 80 R$ | ok. 6 760 | Chest 799 R$ albo 3 × Bag (597 R$) |
| W1 | ok. 1 040 | ok. 100 R$ | ok. 6 530 | jak dziś |
| **W2** | **ok. 1 300** | **ok. 127 R$** | **ok. 6 270** | 2 × Bag + Handful (447 R$) albo Chest |
| W3 | ok. 1 040 | ok. 100 R$ | ok. 6 530 | jak dziś |

- **W żadnym wariancie sklep nie traci sensu.** Darmowy gracz po grze ma 14–17% drzewka, a 83–86% zostaje do kupienia albo do kilkudziesięciu godzin gry. Kupującemu W2 skraca zakup o mniej więcej jedną paczkę 49 R$.
- **Raczej pomaga sprzedaży:** gracz, któremu do węzła brakuje 40 Diamentów, chętniej kupi najmniejszą paczkę niż ten, który do drzewka nie zagląda, bo nic w nim nie przybywa.
- **Uwaga do pytania 208:** [[Balans v5 — gra na ok. 8 godzin (propozycja)]] proponował paczki 150 / 700 / 3 000 dla drzewka za ok. 3 000. Po D-276 drzewko kosztuje 6,9–7,6 tys., więc wielkość paczek trzeba policzyć od nowa razem ze sklepem (pytanie 217), a nie brać z v5.
- **Ryzyko:** płatna auto-walka (propozycja AUTO PASS, v5 rozdział 8) zwiększa liczbę walk na godzinę, a więc i drop W2. To nadal tylko ok. 0,6 Diamentu na walkę w Dżungli, ale przy wycenie passa trzeba to policzyć.

## 5. Projekt techniczny (bez kodu)
1. **Dane potworów:** w `tools/walka/dane_walki.json` łup potwora dostaje obok `szansa_gemow` nowe pole `gemy` (ile sztuk przy trafieniu, domyślnie 1). Bagno i Dżungla nadpisują je według krainy w `swiat/bagno_pas_gra/przeciwnicy.py` i `swiat/dzungla_pas_gra/przeciwnicy.py`, tak jak dziś nadpisują doświadczenie (`MNOZNIK_DOSWIADCZENIA`). Generatory (`generuj_dane.py`) przebudowują `src/server/Walka/Dane.luau`, `DaneWalkiBagna.luau` i `DaneWalkiDzungli.luau`.
2. **Silnik:** w `Przeciwnicy.losujLup` jedna linia: przy trafieniu `L.gemy or 1` zamiast stałej 1. Liczba rzutów zostaje ta sama (pięć, w tej samej kolejności), więc stare walki odtwarzają się bez zmian. To samo w lustrze `tools/walka/silnik.py` i testach zgodności portów.
3. **Stan gracza:** dla W1 i W2 w kodzie nic. `przyjmijLup` przyjmuje `lup.gemy` (limit `limity.lup.gemy` = 100 wystarczy), `publikuj` dopisuje Gems, zapis po zmianie Gems już jest (`pilne_atrybuty`, najwyżej raz na 8 s). Dochodzi tylko premia za ponownego Strażnika (W1): nowe pole `gemy.za_straznika_ponownie` w `dane.py` → `DaneStanu.luau` i gałąź „już pokonany” obok pierwszego pokonania w `przyjmijLup`. W3 potrzebowałby nowego pola profilu (zbiór gatunków jak `straznicy`, dopisany do `zapis.pola`) i komunikatu jak `gemy_straznika`.
4. **Pokazanie:** gotowe. Karta wyniku ma stały kafel DIAMONDS (`KAFLE_WYNIKU` w `swiat/test_walki2/zrodla/InterfejsWalki2.luau`), a `Efekty3D.luau` wysypuje fioletowy kryształ, gdy `lup.gemy > 0`. Do rozważenia tylko krótki napis „+6 Gems” w `KlientStanu` (jak przy Strażniku), jeśli kafel nie wystarczy.
5. **Bezpieczeństwo:** Diamenty tylko za wygraną, tylko z kontenerów biomów (`ZRODLA`), nie z „nagrody” questu. Haczyk testowy „przyznaj” (udaje wygraną z łupem od wołającego) jest w `SterowanieSerwera`, czyli BindableFunction, którą woła tylko serwer, nie klient. Arena PvP łupu nie ma (`rodzaj ~= "potwor"`).
6. **Sprawdzenie:** testy silnika (zgodność Luau i Pythona), `swiat/stan_gracza/sprawdz_luau_stanu.py`, model `dlugosc_z_plikow.py` (sam czyta Diamenty z łupu silnika — zobaczy nowe liczby). W Play jedna walka z `szansa_gemow` = 1 na kopii danych: kafel DIAMONDS, kryształ i atrybut Gems. Pliki krain i `tools/walka` są Karola. Agent Pawła może je zmieniać (D-275), ale musi zarejestrować pracę w `praca.py`. Szacunek: ok. 1–1,5 h agenta.

## Stan implementacji
Wariant W2 według D-278 (Paweł 15.12) — **zrobione w danych i w silniku, czeka na wdrożenie w Studio i próbę w Play** (agent Pawła, 15.12.2026, praca `diamenty-w2` w `praca.py`).

| Ranga | Las | Bagno | Dżungla | Szansa |
|---|---:|---:|---:|---|
| Zwykły potwór | 2 | 4 | 6 | 10% za wygraną (było 1%, Muchomornik 1,2%) |
| Rzadki (elita) | 5 | 8 | 12 | zawsze |
| Strażnik (każda wygrana) | 5 | 8 | 12 | zawsze (było 15% na 1); za pierwszym razem dalej +100 ze stanu gracza (`GEMY_ZA_STRAZNIKA`) |

- [x] `tools/walka/dane_walki.json`: nowe pole łupu `gemy` (ile sztuk przy trafieniu) obok `szansa_gemow`; las 2 / 5 / 5.
- [x] Silnik: `src/server/Walka/Przeciwnicy.luau` → `losujLup` daje `L.gemy or 1`; to samo w lustrze `tools/walka/silnik.py`. Liczba i kolejność rzutów bez zmian.
- [x] Bagno i Dżungla: `GEMY_PO_RANDZE` w `swiat/bagno_pas_gra/przeciwnicy.py` i `swiat/dzungla_pas_gra/przeciwnicy.py` (szansa jak w lesie); dane przebudowane (`generuj_dane.py`): `src/server/Walka/Dane.luau`, `DaneWalkiBagna.luau`, `DaneWalkiDzungli.luau`.
- [x] Wzorce zgodności odświeżone (`tools/walka/wzorce.py`); 107 z 624 walk wzorcowych ma teraz 2 albo 5 Diamentów, więc zgodność Luau i Pythona sprawdza też nowe pole.
- [x] Kalkulator `tools/walka/progresja.py` liczy strażnika z liczbą sztuk; test „Gemy dziś prawie zero” zastąpiony testem łupu po D-278.
- [x] Stan gracza bez zmian: `przyjmijLup` przyjmuje do 100 Diamentów z walki (sprawdza przed doliczeniem 100 za pierwszego Strażnika); kafel DIAMONDS i kryształ w `swiat/test_walki2` już są.
- [ ] Wdrożenie w Studio: `zbuduj.py --skrypty` dla `las_pas_gra`, `bagno_pas_gra`, `dzungla_pas_gra` i `test_walki2` (kopie silnika i danych w kontenerach).
- [ ] Próba w Play: wygrana z rzadkim albo strażnikiem daje 5 / 8 / 12 (kafel DIAMONDS, kryształ, atrybut Gems).
- Model `swiat/przejscie_gry/dlugosc_z_plikow.py` po zmianie (6 graczy na klasę, typowy gracz z kuźnią): **ok. 1 220 Diamentów za przejście** bez questów i poradnika, z nimi ok. 1 300 — zgodnie z rachunkiem W2.
- **Do potwierdzenia:** D-278 nie mówi nic o Strażniku. Agent dał mu tyle co elicie (5 / 8 / 12 przy każdej wygranej), bo wcześniej Strażnik dawał 15% na 1 Diament, czyli mniej niż elita. Za całą grę to ok. +25 Diamentów. Powrót: `szansa_gemow` 0.15 i `gemy` 1 przy `straznik_lasu` oraz `"straznik": 1` w obu `GEMY_PO_RANDZE`.

## Do ustalenia
- Wariant (pytanie 226 w [[Pytania otwarte]]): W2, W1, W3 albo połączenie, np. W2 teraz, a W3 później razem z bestiariuszem.
- Czy przy okazji ruszać inne dźwignie: tańsze kolejne poziomy węzłów (wzór z v5: `× (1 + 0,5 × (poziom − 1))` zamiast `× poziom`) albo więcej Diamentów za poziom. Zdanie agenta (D-114): najpierw sam drop. Tańsze drzewko zmniejsza też wartość paczek, a drop daje dodatkowo nagrodę w samej walce, czyli tam, gdzie gracz spędza 60% czasu.
- Wielkości paczek Diamentów: razem ze sklepem (pytanie 217), od kosztu drzewka po D-276.

## Powiązane
- [[Playtest 2026-12-13 — uwagi Pawła]] (#21), [[Pytania otwarte]] (226, 217, 208, 220)
- [[Drzewko umiejętności postaci]], [[Okno drzewka umiejętności]], [[Okno sklepu Robux (propozycja)]]
- [[Balans v5 — gra na ok. 8 godzin (propozycja)]] (rozdziały 5 i 7), [[Sprzedaż przedmiotów — cennik (propozycja)]]
- [[Rejestr decyzji]]: D-031, D-057, D-099, D-276
