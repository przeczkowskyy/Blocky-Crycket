# Stan gry w liczbach — 10.12.2026 (spis przed dużym balansem)

*Status: **propozycja** (spis z kodu, nie decyzja). Liczby wzięte z plików kodu i danych gry. Notatki z `B&C/` są tylko w rozdziałach 10 i 11. Źródło podaję jako `ścieżka:wiersz`. Gdzie stoi „wyliczenie”, to rachunek z podanych wzorów, a nie odczyt z gry ani symulacja. Część plików ma lokalne, niewypchnięte zmiany (`JajkoKorowe.server.luau`, `OknoPetow.server.luau`, `SerwerPetow.server.luau`, `JajkoKoroweClient.client.luau` według `git status` z 10.12), więc wiersze w tych plikach mogą się przesunąć.*

## 0. W skrócie

- **Gra dziś trwa ok. 65–80 minut** na trzy krainy (Las, Bagno, Dżungla); czwartej krainy nie ma, Pustynia to „COMING SOON”. Wynik symulacji z 29.11, czyli sprzed usunięcia treningu 30.11, i sam plik każe go przeliczyć: `swiat/przejscie_gry/BALANS_2911.md:3,47,80-83`.
- **Skąd tak krótko (wyliczenie, rozdz. 1.9):** do 23. poziomu potrzeba 14 761 XP. Doświadczenie za potwora rośnie liniowo z poziomem, a próg poziomu rośnie jak L^1,6. Wychodzi ok. 145 zwykłych walk przy ok. 30 s na cykl walki.
- **Główne dźwignie czasu:**
  - krzywa XP: A = 11,71, B = 1,6;
  - XP potworów (pary [14, 6] i podobne) oraz mnożnik Dżungli ×1,25;
  - poziomy zagród;
  - zagroda: 7 potworów naraz, odrodzenie co 2 s;
  - siła Strażników;
  - 10 punktów statystyk za poziom rozdawanych automatycznie;
  - liczba krain.
- **Atrapy i rzeczy bez działania:**
  - cały sklep Robux (`produkt = 0`, brak ProcessReceipt);
  - poziomy 2–5 umiejętności w drzewku;
  - 6 węzłów petów oznaczonych „soon”;
  - oceny F–SSS po stronie serwera w repo;
  - 9 z 11 zaklęć enchantera;
  - mikstury (nie istnieją).
- **Największe luki:**
  - drzewko kosztuje 6 010–6 670 Diamentów, a do końca Dżungli gracz dostaje ok. 600;
  - przedmioty dodają mało wobec broni z poziomu (8 + 4·L);
  - symulator nie zna kuźni, ocen, setów, drzewka, questów ani mistrza gry.

---

## 1. Progresja gracza

### 1.1 Krzywa doświadczenia

Wzór: `xp_do_nastepnego(L) = max(1, round(A · L^B))`, A = 11,71, B = 1,6. Źródła:
- `tools/walka/tempo.py:55-57` (wzór) i `tools/walka/tempo.py:338` (A);
- `swiat/stan_gracza/dane.py:193`;
- `swiat/stan_gracza/zrodla/DaneStanu.luau:16` (`krzywa = { a = 11.71, b = 1.6 }`).

Pętla awansu jest w `swiat/stan_gracza/logika_stanu.py:14-35`. Poziom maksymalny 999: `swiat/stan_gracza/dane.py:215`.

| Poz. | XP do nast. | Suma | Poz. | XP do nast. | Suma | Poz. | XP do nast. | Suma |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 12 | 12 | 11 | 543 | 2 575 | 21 | 1 528 | 13 115 |
| 2 | 35 | 47 | 12 | 624 | 3 199 | 22 | 1 646 | 14 761 |
| 3 | 68 | 115 | 13 | 709 | 3 908 | 23 | 1 767 | 16 528 |
| 4 | 108 | 223 | 14 | 799 | 4 707 | 24 | 1 892 | 18 420 |
| 5 | 154 | 377 | 15 | 892 | 5 599 | 25 | 2 020 | 20 440 |
| 6 | 206 | 583 | 16 | 989 | 6 588 | 26 | 2 150 | 22 590 |
| 7 | 263 | 846 | 17 | 1 090 | 7 678 | 27 | 2 284 | 24 874 |
| 8 | 326 | 1 172 | 18 | 1 194 | 8 872 | 28 | 2 421 | 27 295 |
| 9 | 394 | 1 566 | 19 | 1 302 | 10 174 | 29 | 2 561 | 29 856 |
| 10 | 466 | 2 032 | 20 | 1 413 | 11 587 | 30 | 2 704 | 32 560 |

(Tabela policzona ze wzoru wyżej.)

### 1.2 Punkty statystyk

| Co | Wartość | Źródło |
|---|---|---|
| Pula wzorcowa | 30 + 10·(L−1) | `tools/walka/wzorcowe.py:13-14,32-33` |
| Do rozdania ręcznie za poziom | **0** | `swiat/stan_gracza/dane.py:64` |
| Samo za poziom (D-165, 27.11) | **10** | `swiat/stan_gracza/dane.py:65` |
| Podział automatyczny | według rozkładu klasy, metodą największych reszt | `tools/walka/wzorcowe.py:45-58` |

Rozkład klasy (str / con / int / dex / luck / armor), według `tools/walka/wzorcowe.py:18-22`:

| Klasa | str | con | int | dex | luck | armor |
|---|---|---|---|---|---|---|
| Wojownik | 0,26 | 0,30 | 0,12 | 0,08 | 0,10 | 0,14 |
| Zwiadowca | 0,27 | 0,27 | 0,10 | 0,14 | 0,13 | 0,09 |
| Mag | 0,24 | 0,22 | 0,24 | 0,10 | 0,10 | 0,10 |

### 1.3 Sprzęt „z poziomu” i sloty umiejętności

| Co | Wzór / wartość | Źródło |
|---|---|---|
| Broń bohatera | 8 + 4·L | `tools/walka/wzorcowe.py:61-62` |
| Pancerz z przedmiotów bohatera | 3 + 1,5·L | `tools/walka/wzorcowe.py:65-66` |
| Blok tarczy | 0,2828 | `tools/walka/wzorcowe.py:15` |
| Użycie w opisie bohatera | broń i pancerz z poziomu, przedmioty dodawane na wierzch | `swiat/stan_gracza/logika_stanu.py:118-119,462-500` |
| Sloty umiejętności | 1 / 2 / 3 od poziomu 1 / 5 / 10 | `tools/walka/wzorcowe.py:36-42` |

### 1.4 Stałe walki (silnik v3)

Źródło: `tools/walka/dane_walki.json`, sekcja „stale”; lustro w Luau: `src/server/Walka/Dane.luau:763-788`.

| Stała | Wartość | Stała | Wartość |
|---|---|---|---|
| zycie_baza | 66 | blok_maks | 0,5 |
| zycie_na_poziom | 40 | unik_maks | 0,6 |
| zycie_za_kondycje | 11,5 | krytyk_baza | 0,05 |
| sila_za_punkt | 0,75 | krytyk_limit / krytyk_maks | 0,65 / 0,75 |
| pancerz_za_punkt | 1,4 | moc_maks | 1,8 |
| odpornosc_za_inteligencje | 1,0 | polowa_baza / polowa_na_poziom | 4 / 2 |
| limit_redukcji | 0,75 | rozrzut | 0,9–1,1 |
| czesc_przez_blok | 0,25 | mana_maks | 100 |
| udzial_doswiadczenia_przy_przegranej | 0,2 | mana_za_cios / mana_za_obrazenia | 40 / 1,3 |
| mana_premia_za_aktywna | 0,2 | koszt każdej umiejętności | 100 many |

Wzory z `tools/walka/silnik.py:237-283` i `:446-466` (mana: `:256,433-438,487,569`):

- **Życie** = mn_życia · (66 + 40·L + 11,5·CON) · (1 + mod).
- **Cios** = mn_ciosu · (broń + 0,75·STR).
- **Pancerz** = mn_pancerza · (1,4·armor + pancerz przedmiotów).
- **Odporność magiczna** = mn_odp · INT.
- **Unik** = unik_baza + (limit − baza) · DEX / (DEX + polowa).
- **Krytyk** = 0,05 + 0,6 · LUCK / (LUCK + polowa).
- **Moc** = 1 + 1,8 · INT / (INT + polowa), gdzie polowa = 4 + 2·L.
- **Obrona:** obrażenia = max(surowe · 0,25; surowe − obrona); blok przepuszcza 25%.

Mnożniki klas pochodzą z `tools/walka/dane_walki.json` (klasy).

| Klasa | życie | cios | pancerz | inne |
|---|---|---|---|---|
| Wojownik | 0,95 | 1,071 | 1,6 | odporność 2,2; unik 0–0,2422; krytyk ×2,0; blok 0,05 + tarcza |
| Zwiadowca | 1,152 | 0,934 | 1,2 | unik 0,25–0,5; krytyk ×2,57 |
| Mag | 1,112 | 1,1 | 1,25 | ciosy magiczne; unik 0–0,4194 |

Mnożniki umiejętności (koszt każdej: 100 many):
- ciecie 2,06;
- miazdzacy_cios 1,412;
- uderzenie_z_gory 1,527;
- zatruta_strzala 1,5;
- kula_ognia 1,69;
- lodowy_pocisk 1,356;
- umiejętności potworów 1,0–1,66.

Źródło: `tools/walka/dane_walki.json` (umiejetnosci), opisy w `src/shared/SkilleDane.luau:4-7`.

### 1.5 Bohater wzorcowy (wyliczenie ze wzorów 1.3–1.4, Wojownik)

| Poziom | Życie | Cios |
|---:|---:|---:|
| 1 | 199 | 19,3 |
| 10 | 836 | 76 |
| 16 | 1 261 | 115 |
| 23 | 1 756 | 159 |
| 30 | 2 252 | 204 |

Zwiadowca ma więcej życia i słabszy cios. Mag jest blisko Wojownika.

### 1.6 Start, rasy, szczęście początkującego, kara

| Co | Wartość | Źródło |
|---|---|---|
| Start „TEST” (bez zapisu) | Gems 1000, Gold 0, XPMax 100; Str 20, Con 16, Int 18, Dex 12, Luck 7, Armor 57 | `src/server/PlayerStatsDefaults.server.luau:5-9` |
| Start z włączonym zapisem | gemy 0, zloto 0 | `swiat/stan_gracza/dane.py:322` |
| Rasy | tylko opis cechy („MORE HEALTH & STRENGTH” itd.) i zapis atrybutu Race; **liczb premii ras w kodzie nie znaleziono** | `src/shared/RaceData.luau:23-37`, `swiat/stan_gracza/zrodla/LogikaStanu.luau:357` |
| Szczęście początkującego | statystyki ×(1 + 1,75) = ×2,75 do pierwszej wygranej | `swiat/stan_gracza/dane.py:79` |
| Kara za przegraną | 5% Rybek, najwyżej tyle, ile łup zwykłego potwora na tym poziomie (para [22, 9]) | `swiat/stan_gracza/dane.py:91`, `swiat/stan_gracza/logika_stanu.py:336-350` |
| Gdzie działa kara | LasPotwory, LasPasGra, BagnoPasGra, DzunglaPasGra | `swiat/stan_gracza/dane.py:54` |
| XP przy przegranej | 20% | `tools/walka/silnik.py:384` |
| Diamenty za awans | 10 | `swiat/stan_gracza/dane.py:81` |
| Diamenty za 1. pokonanie Strażnika | 100 (każdego raz) | `swiat/stan_gracza/dane.py:83` |

### 1.7 Ile walk na poziom (wyliczenie)

Założenie: zwykły potwór na poziomie gracza, para XP [14, 6] (w lesie najpierw slime [12, 5]), w Dżungli ×1,25 (`swiat/dzungla_pas_gra/przeciwnicy.py:40`).

| Poziom | XP potwora (śr.) | Walk na poziom |
|---:|---:|---:|
| 1 | 12 | 1 |
| 5 | 38 | 4,1 |
| 10 | 68 | 6,9 |
| 16 | 104 | 9,5 |
| 17 (Dżungla) | 137,5 | 7,9 |
| 22 | 175 | 9,4 |

Suma od 1. do 23. poziomu to **ok. 145 zwykłych walk**, bez rzadkich, Strażników i przegranych. Liczba walk na poziom rośnie tylko jak ~L^0,6, więc gra nie „ciągnie się” z poziomem.

Czas cyklu według założeń symulatora (rozdz. 9) to ok. 25–30 s: dojście 9 s, walka, karta wyniku 3 s. 145 walk × 30 s ≈ 70 min.

---

## 2. Potwory według krain

### 2.1 Łup

Wzór łupu z `tools/walka/silnik.py:364-385`, w Luau `src/server/Walka/Przeciwnicy.luau:99-128`:
- Rybki = para[0] + para[1]·(L−1), razy losowo 0,8–1,2;
- XP to ta sama skala, razy 0,9–1,1;
- tokeny = baza, plus 1 z szansą `szansa_tokenu`;
- gem: 1 z szansą `szansa_gemow`;
- Evolution Shard tylko ze Strażników.

Pary pochodzą z `tools/walka/dane_walki.json:875-1145`.

| Ranga (wzór) | Rybki [a, b] | XP [a, b] | Tokeny | Gem | Shard |
|---|---|---|---|---|---|
| zwykły (wilk) | [22, 9] | [14, 6] | 1 (+1 z szansą 30%) | 1% | — |
| slime | [20, 8] | [12, 5] | jak zwykły | 1% | — |
| shroomling | jak zwykły | jak zwykły | jak zwykły | 1,2% | — |
| rzadki (troll) | [70, 25] | [45, 18] | 3 (+1 z szansą 50%) | 5% | — |
| Strażnik | [150, 50] | [100, 40] | 5 (+1 z szansą 50%) | 15% | 10% |

Bagno: bazy leśne ×1,14 na broń, Str i modyfikator życia. Pary łupu są skopiowane z wilka, trolla i Strażnika. Strażnik Topieli ma modyfikator życia 0,36 (D-111). Źródło: `swiat/bagno_pas_gra/przeciwnicy.py:37,41-95,98,91`.

Dżungla: ×1,19 (`swiat/dzungla_pas_gra/przeciwnicy.py:37`), XP ×1,25 (`:40`).

### 2.2 Zagrody

Zagrody: `swiat/las_pas_gra/zrodla/DanePotworowPasa.luau:37,72,107,142,174`; `swiat/bagno_pas_gra/zrodla/DanePotworowBagna.luau:33,68,103,138,170`; `swiat/dzungla_pas_gra/zrodla/DanePotworowDzungli.luau:34,69,104,139,171`. Reguły (odstęp 12, smycz 10, minimalne odrodzenie 10, skracanie 0,15) są w wierszach `:27` (Las), `:23` (Bagno) i `:24` (Dżungla) tych plików.

| Kraina | Zagroda | Potwór | Poziomy | Naraz / max | Odrodzenie |
|---|---|---|---|---|---|
| Las | s1 | slime | 1–3 | 7 / 8 | 2 s |
| Las | m1 | shroomling | 3–5 | 7 / 8 | 2 s |
| Las | w1 | wilk (stada) | 6–8 | 6 / 7 | 2 s |
| Las | t1 | troll (rzadki) | 8–9 | 1 / 1 | 20 s |
| Las | — | Strażnik Lasu | 10 | 1 / 1 | 30 s |
| Bagno | — | rechotek | 10–12 | 7 / 8 | 2 s |
| Bagno | — | bulgotnik | 12–14 | 7 / 8 | 2 s |
| Bagno | — | kłodokłap | 14–16 | 7 / 8 | 2 s |
| Bagno | — | ropucha z chatką (rzadka) | 16 | 1 / 1 | 20 s |
| Bagno | — | Strażnik Topieli | 16 | 1 / 1 | 30 s |
| Dżungla | — | zwijogon | 17–19 | 7 / 8 | 2 s |
| Dżungla | — | gębokwiat | 19–21 | 7 / 8 | 2 s |
| Dżungla | — | kokosowy siłacz | 21–23 | 7 / 8 | 2 s |
| Dżungla | — | pancernik ruin (rzadki) | 23 | 1 / 1 | 20 s |
| Dżungla | — | Wąż Stu Lian (Strażnik) | 23 | 1 / 1 | 30 s |

### 2.3 Siła i łup (wyliczenie z par `dane_walki.json` i receptur krain)

| Potwór | Poz. | Życie | Cios | Pancerz | Rybki śr. | XP śr. |
|---|---:|---:|---:|---:|---:|---:|
| slime | 1 | 174 | 18 | 9 | 20 | 12 |
| slime | 3 | 303 | 31 | — | 36 | 22 |
| shroomling | 5 | 360 | 48 | — | 58 | 38 |
| wilk | 8 | 361 | 60 | — | 85 | 56 |
| troll | 9 | 919 | 93 | — | 270 | 189 |
| Strażnik Lasu | 10 | 1 608 | 83 | 57 | 600 | 460 |
| rechotek | 10 | 495 | 81 | — | 103 | 68 |
| kłodokłap | 16 | 1 216 | 129 | 141 | 157 | 104 |
| ropucha | 16 | 1 572 | — | — | 445 | 315 |
| Strażnik Topieli | 16 | 2 149 | 142 | — | 900 | 700 |
| zwijogon | 17 | 716 | 134 | — | 166 | 137,5 |
| kokosowy siłacz | 23 | 1 532 | 187 | 158 | 220 | 182,5 |
| pancernik ruin | 23 | 2 749 | 220 | 216 | 620 | 551 |
| Wąż Stu Lian | 23 | 2 424 | 205 | — | 1 250 | 1 225 |

„—” oznacza, że tej liczby nie liczyłem.

### 2.4 Bramy między krainami

| Brama | Warunek | Źródło |
|---|---|---|
| Brama Lasu | klucz od króla, bez opłaty | `swiat/brama_klodka/README.md` |
| Las → Bagno | pokonany Strażnik Lasu (atrybut `PokonalStraznikaLasu`) | `swiat/las_pas_gra/zrodla/DanePasa.luau:35,91`, `swiat/bagno_pas_gra/zrodla/DaneBagna.luau:36,92,99-105` |
| Bagno → Dżungla | pokonany Strażnik Topieli | `swiat/dzungla_pas_gra/zrodla/DaneDzungli.luau:36` |
| Dżungla → Pustynia | „COMING SOON”, **czwartej krainy nie ma** | `swiat/dzungla_pas_gra/zrodla/DaneDzungli.luau:41` |
| Teleport | darmowy; krainy według atrybutów Strażników; portal wymaga klejnotu ze Strażnika Lasu (D-205) | `swiat/teleport_chmury/krainy.json:46,63` |

---

## 3. Przedmioty

### 3.1 Katalogi (`swiat/postacie/*.json`, pola baza / krok / cena)

| Grupa | Poziomy | Statystyki | Cena (Rybki) |
|---|---|---|---|
| Bronie Lasu | 1–10 | broń 1–3, Int / Luck / Str 1–3; tarcze: blok 0,02–0,035 | 20–725 |
| Bronie Bagna | 11–20 | broń 4–7 (epic L18, legendary L20) | 600–2 300 |
| Bronie Dżungli | 21–30 | broń 7–10 | 1 400–4 000 |
| Zbroje Lasu (zestawy, pula wojownika) | 1–10 | statystyki 1–5, pancerz 1–6 | 40–585 |
| Zbroje gładkie Bagna / Dżungli | common L11 / L21, epic L16 / L26, legendary L20 / L30 | pancerz 4–10 (common Bagna) | z kuźni |
| Zbroje Unique | L30 | pancerz do 22 | 0, nie na sprzedaż |
| Bronie Unique | L30 | broń 12 | **źródła nie znaleziono**: `bronie_unique_sklep.json` nie jest w puli kuźni (`swiat/kuznia/dane.py:83-85`) |

Skala: przedmiot Lv 10 daje broń +3, a broń z poziomu to 48 (rozdz. 1.3). Przedmiot dodaje więc ok. 6% broni.

### 3.2 Kuźnia (D-214), `swiat/kuznia/ustawienia.json`

| Co | Wartość | Wiersz |
|---|---|---|
| Składniki z walki | zwykły 1–3, rzadki 2–4, Strażnik 3–6, przegrana 0 | `:47-53` |
| Szczęście składników | 1 / 4 / 12 (zwykły / rzadki / Strażnik); z niższej krainy ×0,5 | `:54-55` |
| Liczba składników | 15 | `:62-131` |
| Wykucie | 4–16 składników, 4 sloty, stos 16, **1 token na wykucie** | `:46` |
| Koszt wykucia (Rybki) | Las 100 / Bagno 250 / Dżungla 450 | `:137` |
| Koszt zaklęcia (Rybki) | 150 / 400 / 700 | `:137` |
| Pity | 1. wykucie = Rare; Epic gwarantowany po 10 wykuciach bez Epic | `:152` |
| Mnożniki rzadkości | C 1; R 1,25; E 1,5 (+1 dodatkowa stat.); L 2 (+1, ×2); Unique 2 (+1, ×2) | `:156-160` |
| Rzut egzemplarza | ×0,85–1,15, minimum 1; dodatkowa statystyka +2 / 4 / 6 według krainy | `:162,165` |
| Limit egzemplarzy | 80 | `:197` |

Tabela rzadkości (`:140`, wiersze: szczęście → C / R / E / L w %):

| Szczęście | Common | Rare | Epic | Legendary |
|---:|---:|---:|---:|---:|
| 4 | 85 | 12 | 3 | 0,03 |
| 16 | 66 | 22 | 11,5 | 0,5 |
| 48 | 39 | 33 | 26 | 2 |
| 96 | 22 | 33 | 40 | 5 |
| 192 | 10 | 30 | 52 | 8 |

Unique jest włączony od szczęścia 96, z szansą 0,5% zabieraną z Common (`:141`).

Logika kuźni jest w `swiat/kuznia/logika_kuzni.py`:
- `lup_skladnikow`: `:122-133`;
- `szczescie`: `:197-207`;
- `szanse_z_tabeli`: `:210-233`;
- `rzut_statystyk`: `:294-315`;
- `zaloz` (wymaga poziomu gracza ≥ poziomu przedmiotu): `:401-414`.

Pulę kuźni buduje `swiat/kuznia/dane.py:115-234`, katalogi wymienia `:83-85`.

**Stare ulepszanie mnożnikiem** (`:167-177`; logika `logika_kuzni.py:521-540`):
- mnożnik ×2 / 4 / 8 / 16 z szansą 45 / 22 / 11 / 5,5%;
- szansa ×0,8 za każdy poziom, mnożnik łącznie najwyżej 64;
- koszt: 60 / 150 / 300 × (1 / 1,5 / 2 / 3) × (1 + 0,5·n);
- **porażka niszczy przedmiot**.

Serwer w repo obsługuje tylko ten wariant: `swiat/kuznia/zrodla/SerwerKuzni.server.luau:679-829`, wywołanie `ulepsz(uid, mnoznik)`.

### 3.3 Oceny F–SSS (D-245, D-247)

| Miejsce | Co jest |
|---|---|
| Klient | wywołuje `ulepsz(uid, statystyka, ocena)` (`src/client/KuzniaSerwer.luau:252-269`); `kosztRolki = 15` (`src/client/KoloOcen.luau:25`) |
| Serwer w repo | **brak ocen**, tylko mnożnik z ryzykiem utraty (`SerwerKuzni.server.luau:679-829`) |
| `ustawienia.json` | **brak sekcji `oceny`** |
| Liczby | propozycja agenta w pytaniu 185: ×1–×4, szanse 92 → 18%, 15 / 40 / 75 Rybek za rolkę (`B&C/Produkcja/Pytania otwarte.md:1962`) |

### 3.4 Enchanter (zaklęcia)

| Co | Serwer (`swiat/kuznia/ustawienia.json:178-195`) | Klient (`src/shared/KuzniaDane.luau`) |
|---|---|---|
| Rzadkość zaklęcia | 60 / 28 / 10 / 2% | stopnie I–III: 0,6 / 0,3 / 0,1 (`:141-155`) |
| Szansa efektu | 0,15 / 0,25 / 0,35 / 0,5 według rzadkości | — |
| Zaklęcia | tylko na broń; w silniku (`wSilniku`) są **tylko trucizna i podpalenie** | 11 zaklęć z tierami I–III |
| W silniku walki | stałe szanse 0,3 (trucizna) i 0,25 (podpalenie), bez zależności od rzadkości | `tools/walka/dane_walki.json` („zaklecia”) |

### 3.5 Premie setów (D-231)

Źródło: `src/shared/PremieSetow.luau`. Jest tam 44 setów, a status liczb to propozycja.

| Rzadkość setu | Premia łącznie (za cały komplet) |
|---|---|
| Common | 8–12% |
| Epic | 16% |
| Legendary | 25% |
| Unique | 40% |

Premia jest podłączona: serwer kuźni podaje ją jako źródło „sety” w modyfikatorach stanu gracza (`swiat/kuznia/zrodla/SerwerKuzni.server.luau:266-326`).

### 3.6 Kowal Krzesimir (stary kowal), `swiat/kowal_proba/ustawienia.json`

| Co | Wartość | Wiersz |
|---|---|---|
| Łup przedmiotu z wygranej | włączony; szansa zwykły 0,10 / rzadki 0,30 / Strażnik 0,50; ochrona (pity) 10; po sygnale `WynikWalki` | `:41-49` |
| Pula łupu | **tylko przedmioty leśne do poziomu 1** (`start.poziom_maks = 1`) | `:74`, `swiat/kowal_proba/dane.py:217` |
| Ulepszenie | maks. 5 poziomów; Rybki [150, 300, 450, 650, 900]; materiały [1, 2, 3, 4, 6] (skalowane wagą przedmiotu w `logika_kowala.py`) | `:34-39` |
| Rozbiórka | +3 materiały | `:40` |
| Zestaw startowy | według klasy | `swiat/kowal_proba/logika_kowala.py` |

### 3.7 Sklep zbrojmistrza (`swiat/sklep_proba`)

Sprzedaje przedmioty puli za Rybki po cenie z katalogu (rozdz. 3.1). Jest w wydaniu (`tools/publikacja_bc.json`).

---

## 4. Drzewko heksagonalne (`src/shared/SkillTreeData.luau`)

**Koszt** (`:159,224-229`): węzeł startowy zakładki 10 Diamentów. Każdy następny poziom kosztuje (10 + 5·głębokość)·następny_poziom, gdzie głębokość to odległość heksów od korzenia (`:203`). Za 5 poziomów płaci się więc (10 + 5·g)·15.

| Zakładka / gałąź | Węzeł | Efekt na poziom × poziomy | Koszt pełny (Dia.) | Podłączone? | Wiersz |
|---|---|---|---|---|---|
| Player / Stats | Str1, Con1 | +2% × 5 | 225 każdy | tak: % do statystyk, łącznie najwyżej 1,0 (`src/server/SkillTree.server.luau:81-124`, źródło „drzewko”) | `:47-48` |
| Player / Stats | Int1, Dex1, Arm1, Luck1 | +2% × 5 | 300 każdy | tak | `:49-52` |
| Player / Stats | Str2, Con2 | +3% × 5 | 375 każdy | tak | `:53-54` |
| Player / Stats | All | +1% wszystkich × 5 | 450 | tak | `:55` |
| Player / Income | Gold1, Exp1 | +3% × 5 | 225 każdy | tak: premia do łupu, najwyżej 0,5 | `:61-62` |
| Player / Income | Loot | +2% (Rybki i XP) × 5 | 300 | tak | `:63` |
| Player / Income | Gold2, Exp2 | +4% × 5 | 300 każdy | tak | `:64-65` |
| Player / Skills | Slot1 / Slot2 / Slot3 | slot umiejętności | 15 / 25 / 30 | tak (SkillSloty → loadout) | `:74-76` |
| Skills: Wojownik | Slash, Crush (10%×5), Block (2%×5), Stone (10%×5), Cry (5%×5) | poziom 1 odblokowuje umiejętność | 300 / 300 / 300 / 375 / 375 | **poziom 1 tak, poziomy 2–5 to atrapa** (efektu nic nie czyta) | `:78-82` |
| Skills: Wojownik | Colossus, Render, Rhythm (pasywki) | 1 poziom | 25 / 25 / 30 | tak (slot) | `:83-85` |
| Skills: Zwiadowca | Dive, Poison, Focus (10%×5); Agility, Eye, Rush, Flurry (pasywki) | jak wyżej | 300 / 300 / 375; 20 / 25 / 25 / 25 | poziom 1 tak, poziomy 2–5 atrapa | `:87-93` |
| Skills: Mag | Fireball, Ice, Barrier (10%×5); Flow, Venom, Focused, Missile | jak wyżej | 300 / 300 / 375; 20 / 25 / 25 / 25 | poziom 1 tak, poziomy 2–5 atrapa | `:95-101` |
| Pets / Eggs | Fast | −1 kliknięcie × 3 | 90 | tak (`ST_EggSpeed`, `src/client/JajkoKoroweClient.client.luau:659`) | `:115` |
| Pets / Eggs | Double / Triple | 2 / 3 jajka naraz | 15 / 20 | tak (`ST_EggMulti`, `src/server/JajkoKorowe.server.luau:100`) | `:116-117` |
| Pets / Eggs | Lucky, Auto | — | (300 / 20) | **„soon”, nie da się kupić** | `:118-119` |
| Pets / Capacity | Bag1 / Bag2 | +10 / +20 miejsc × 5 | 225 / 300 | tak (`ST_PetStorage`, `JajkoKorowe.server.luau:245`, `src/server/OknoPetow.server.luau:116`) | `:125,127` |
| Pets / Capacity | Slot, House | — | (45 / 60) | **„soon”** | `:126,128` |
| Pets / Income | Fish1, Cheap | — | (225 / 300) | **„soon”** | `:134-135` |

Uwagi:
- Pusty loadout daje domyślne umiejętności według poziomu. Ścieżka: `SkillSloty` → `SkillLoadoutSilnik` → `swiat/stan_gracza/zrodla/SerwerStanu.server.luau:1056-1084`.
- Okno ekwipunku tylko wyświetla wartości ST_: `src/client/EquipmentPanelClient.client.luau:231-269`.
- Maksima premii: Str 25% + 5% (All), Con tak samo; pozostałe statystyki 10% + 5%; Rybki 45% (Gold1 + Gold2 + Loot); XP 45%.

**Suma kosztu drzewka (wyliczenie):**

| Część | Diamenty |
|---|---:|
| Player: korzeń | 10 |
| Player: wspólne | 4 270 |
| Skills Wojownika | 1 730 |
| Skills Zwiadowcy / Maga | 1 070 |
| Pets: korzeń + węzły nie-„soon” | 660 |
| **Całe drzewko, Wojownik** | **ok. 6 670** |
| **Całe drzewko, Zwiadowca / Mag** | **ok. 6 010** |

**Diamenty do końca Dżungli (ok. 23. poziom), wyliczenie:**

| Źródło | Ile | Źródło w kodzie |
|---|---:|---|
| Awanse 1 → 23 (22 × 10) | 220 | `swiat/stan_gracza/dane.py:81` |
| 3 Strażnicy × 100 | 300 | `swiat/stan_gracza/dane.py:83` |
| Osiągnięcia (poz. 5: 10, poz. 10: 25, 10 jajek: 15, plansza: 10, 5 000 Rybek: 20) | do 80 | `src/server/Questy.server.luau:55-69` |
| Dzienne (500 Rybek: 3, zakup w drzewku: 2) | 5 / dzień | `src/server/Questy.server.luau:55-69,116` |
| Drop z potworów (ok. 145 walk × 1%, do tego rzadcy 5%, Strażnicy 15%) | ok. 2–5 | `tools/walka/dane_walki.json:875-1145` |
| Mistrz gry: pola diamentów (1 + pole//8)·plansza, gwiazda 10·plansza | kilka do kilkunastu (1 darmowy rzut na 4 h) | `src/server/MistrzGier.server.luau:41,82-99` |
| **Razem** | **ok. 600** | |

Do końca Dżungli to ok. 9–10% kosztu drzewka. Wyniku z symulacji nie znaleziono: symulator nie liczy wydatków na drzewko.

---

## 5. Pety (`swiat/pety_proba/ustawienia.json`, dane `swiat/pety_proba/zrodla/DanePetow.luau:30-200`)

| Co | Wartość | Źródło |
|---|---|---|
| Cena jajka (stała w krainie) | Las 300 / Bagno 750 / Dżungla 1 350 Rybek | `ustawienia.json:91-120` |
| Szanse z jajka | 50 / 25 / 15 / 8 / 2% (C / R / E / L / M) | `tools/walka/progresja.py:76` |
| Petów | 15; premia **tylko od aktywnego peta**, np. Acorny +2% Rybek, legendy +15–20% statystyk i +5–6% łupu | `DanePetow.luau:30-200` |
| Zagroda | 5 miejsc za 0, bez ulepszeń; same wybiera najrzadsze pety | `ustawienia.json:121-147` |
| Zagroda, Rybki/s na peta | 0,015 / 0,025 / 0,04 / 0,065 / 0,1 × mnożnik jajka 1 / 2,5 / 4,5; naliczanie co 5 s | `ustawienia.json:121-147` |
| Sprzedaż peta | 0,06 / 0,12 / 0,25 / 0,45 / 0,8 ceny jajka | `ustawienia.json:179` |
| Sprzedaż, Las | 18 / 36 / 75 / 135 / 240 | wyliczenie |
| Sprzedaż, Bagno | 45 / 90 / 187 / 337 / 600 | wyliczenie |
| Sprzedaż, Dżungla | 81 / 162 / 337 / 607 / 1 080 | wyliczenie |
| Magazyn | 50 + Pet Bag z drzewka (do +150) | `src/server/JajkoKorowe.server.luau:202`, `src/server/OknoPetow.server.luau:116`, `src/shared/SkillTreeData.luau:150` |
| Ewolucja petów | osobna gra, **poza wydaniem** | `tools/publikacja_bc.json` (`poza_wydaniem`) |

Pięć legend w zagrodzie z Dżungli daje 5 × 0,1 × 4,5 = 2,25 Rybki/s, czyli ok. 8 100 na godzinę (wyliczenie, maksimum teoretyczne).

---

## 6. Waluty: źródła i ujścia

| Waluta | Źródła | Ujścia |
|---|---|---|
| **Rybki** (atrybut Gold, D-146) | łup z walk (rozdz. 2.1); zagroda petów (rozdz. 5); sprzedaż petów; questy dzienne (200 / 300 / 150) i osiągnięcie 25 wygranych (500); mistrz gry (pola ryb, skarb, gwiazda); premie łupu: drzewko do +45%, pet, sety | jajka (300 / 750 / 1 350); wykucie (100 / 250 / 450); zaklęcie (150 / 400 / 700); stare ulepszenie mnożnikiem w kuźni; ulepszenie u kowala (150–900); sklep zbrojmistrza (20–4 000); płatne rzuty mistrza gry (50·1,6^n, najwyżej 2 000); kara za przegraną (5%); rolki ocen (tylko klient: 15) |
| **Diamenty** (atrybut Gems) | awans 10; Strażnik 100 (raz); drop 1% / 5% / 15%; questy i osiągnięcia; mistrz gry | drzewko (rozdz. 4). **Innego ujścia nie znaleziono.** Sklep Robux sprzedaje Diamenty tylko na atrapie |
| **Tokeny krain** | każda wygrana: 1 / 3 / 5 (+1 z szansą) | 1 token na wykucie (`swiat/kuznia/ustawienia.json:46`); D-235 każe zastąpić tokeny składnikami, ale tokeny dalej wypadają |
| **Składniki kuźni** (15 rodzajów) | 1–3 / 2–4 / 3–6 z wygranej | wykucie: 4–16 sztuk |
| **Materiały kowala** | rozbiórka (+3) | ulepszenie u kowala (1–6) |
| **Evolution Shard** | Strażnik 10% | ewolucja petów jest poza wydaniem, więc **w wydaniu nie ma na co ich wydać** |

Rybki w 80 minutach (symulacja z 29.11): zarobione ok. 21,5 tys., z czego jajka 7 200, kowal 7 220, przedmioty 3 750 (`swiat/przejscie_gry/BALANS_2911.md:61-62`).

---

## 7. Sklep Robux i boostery (`src/shared/SklepRobuxDane.luau`)

| Oferta | Cena (R$) | Co obiecuje | Wiersz |
|---|---:|---|---|
| STARTER PACK | 99 | miecz, **mikstury**, 500 Diamentów | `:20-21` |
| MEGA PACK | 399 | legendarne jajko, 5 tys. Diamentów, Rybki | `:22-23` |
| VIP (game pass) | 299 | tag, prezent dzienny, +10% Rybek | `:29` |
| 2X GOLD | 149 | ×2 Rybki z walk | `:31` |
| 2X LUCK | 149 | lepsze jajka i łup | `:32` |
| PET STORAGE | 99 | +30 miejsc na pety | `:33` |
| Diamenty S / M / L | 49 / 199 / 799 | 500 / 2,5 tys. / 12 tys. | `:39-41` |

- Wszystkie oferty mają `produkt = 0`, czyli są atrapami (`:2,5`).
- W kodzie B&C nie ma obsługi `ProcessReceipt`; klient sam niczego nie sprzedaje (`src/client/SklepRobuxClient.client.luau:10,84`).
- Żaden booster nie działa.

---

## 8. Questy, mistrz gry, mikstury, inne nagrody

### 8.1 Questy (`src/server/Questy.server.luau:55-69`, reset dzienny według daty UTC `:116`)

| Rodzaj | Zadanie | Nagroda |
|---|---|---|
| dzienny | 5 wygranych | 200 Rybek |
| dzienny | 3 jajka | 300 Rybek |
| dzienny | 5 rzutów kośćmi | 150 Rybek |
| dzienny | zarobić 500 Rybek | 3 Diamenty |
| dzienny | 1 zakup w drzewku | 2 Diamenty |
| osiągnięcie | poziom 5 / poziom 10 | 10 / 25 Diamentów |
| osiągnięcie | 25 wygranych | 500 Rybek |
| osiągnięcie | 10 jajek | 15 Diamentów |
| osiągnięcie | 1 plansza mistrza gry | 10 Diamentów |
| osiągnięcie | zarobić 5 000 Rybek | 20 Diamentów |

### 8.2 Mistrz gry (`src/server/MistrzGier.server.luau`)

- Plansza: 37 pól, pętla 36, bok 9 (`:33-34`).
- Darmowy rzut co 4 h (`:41`). Płatne rzuty kosztują 50·1,6^n Rybek, najwyżej 2 000 (`:42,109-111`).
- Nagrody (`:82-99`) liczą mnożnik mn = 1,5^(plansza−1):

| Pole | Nagroda |
|---|---|
| Ryby | (10 + 6·pole)·mn |
| Skarb | (100 + 5·pole)·mn |
| Diamenty | (1 + pole//8)·plansza |
| Przedmiot | z haka łupu kowala, czyli tylko przedmioty leśne Lv 1 (`:184-194`) |
| Gwiazda | 300·mn Rybek + 10·plansza Diamentów |

Nagrody idą przez `przyznaj`, które udaje wygraną walkę (`:195-206`).

### 8.3 Mikstury i inne nagrody

- **Mikstur w grze nie ma** („Mikstur w oknie nie ma”, `src/client/EquipmentPanelClient.client.luau:49`), a STARTER PACK je obiecuje.
- Inne nagrody:
  - zestaw startowy klasy u kowala;
  - szczęście początkującego (rozdz. 1.6);
  - 100 Diamentów za Strażnika;
  - klucz od króla (bramy, rozdz. 2.4).

---

## 9. Symulator (`swiat/przejscie_gry/symulacja_przejscia.py`)

| Część | Treść | Wiersz |
|---|---|---|
| WARIANTY | „przed_zmiana” (stan z 18.11: zagroda 3/4, odrodzenie 15 s, rzadki 150 s, Strażnik 120 s); „po_zmianie” = pliki gry | `:80-95` |
| CZAS | bieg 16 studów/s; karta wyniku 3 s; dojście 9 / 15 / 6 s (zwykły / rzadki / Strażnik); pominięcie 1,5 s; miasto 40 s nie częściej niż co 300 s; jajko 25 s; limit 720 min; „utknął” po 5 przegranych ze Strażnikiem; 1 gracz na serwerze | `:97-111` |
| STYLE | cale, zwykly, ostrozny, niecierpliwy, pcha, zwykly_sila (tempo oglądania 1 / 2 / 4, pomijanie znanych, margines poziomu, zapas przed Strażnikiem, farma po Strażniku, jajka na biom 1–5) | `:117-138` |
| TRYBY | walki_cale, walki, wszystko (pety i kowal), ze_sklepem, typowy_sila, ostrozny, niecierpliwy; trening wyłączony (`TRENING_W_GRZE = False`) | `:142,147-163` |
| PROPOZYCJE | warianty pul statystyk: gra / rozdane / piec / d140 | `:165-167,216-224` |

**Ostatni wynik**, z 29.11, czyli **przed** usunięciem treningu 30.11. Plik ma dopisek „DO PRZELICZENIA” (`swiat/przejscie_gry/BALANS_2911.md:3,78-87`).

| Tryb | Czas | Las / Bagno / Dżungla |
|---|---:|---|
| Typowy gracz | 79,8 min | 24 / 27 / 29 |
| Tylko walki | 64,8 min | — |
| Niecierpliwy | 39,6 min | — |

Z tego 18–22 min to oglądanie walk (`:57`).

**Czego symulator nie modeluje:**
- kuźni (składniki, wykucie, rzadkości, Unique);
- enchantera;
- ocen F–SSS;
- premii setów (są tylko jako propozycja);
- wydawania Diamentów na drzewko;
- questów;
- mistrza gry;
- szczęścia początkującego;
- sprzedaży petów;
- sklepu Robux.

Modeluje: walki silnikiem v3, starego kowala, sklep zbrojmistrza, pety i zagrodę, karę i gemy.

---

## 10. Decyzje i pytania dotyczące balansu

Źródło decyzji: `B&C/Produkcja/Rejestr decyzji.md`, numer wiersza w nawiasie.

| Decyzja | Status | Treść w skrócie |
|---|---|---|
| D-076 (345) | ✅ | 15 min na biom. **Korekta Karola: ok. 10 h przed ostatnim biomem** (wiersz 348) |
| D-097 (456) | ✅ | 5 punktów do rozdania za poziom, Złoto tylko na przedmioty (zastąpione przez D-165) |
| D-098 (460) | ✅ | przegrana: trochę Złota w dół, doświadczenie zostaje |
| D-099 (464) | ✅ | Gemy bez płacenia: walki, poziom, kopalnia, Rebirth (kopalni i Rebirth nie ma w kodzie) |
| D-105 (489) | ✅ | jajko ma stałą cenę w biomie |
| D-107 (497) | ✅ | walka bez przestojów, więcej potworów, szybsze odradzanie |
| D-111 (513) | ✅ | Topiel i Wąż: życie −15% |
| D-140 (653) | ✅ | za poziom Diamenty na drzewko **zamiast** punktów statystyk |
| D-153 (731) | 💡 | zagroda 2 → 4 → 6 → 8 miejsc |
| D-165 (839) | ✅ | 10 punktów samo za poziom, +25% XP w Dżungli |
| D-185 (1017) | 🗃️ nieaktualna | balans v4 |
| D-187 (1033) | ✅ | komponenty z potworów i pasek XP przedmiotu (paska nie ma w kodzie) |
| D-192 (1074) | ✅ | Training Center wypada |
| D-197 (1117) | 💡 | sprzedaż przedmiotów za Rybki |
| D-198 (1125) | 💡 | recepty ze składników i tokenów, przedmioty z recept ok. 1,5× lepsze |
| D-200 (1142) | 💡 | **ok. godzina na krainę**; starsze potwory rosną z postępem; balans po wdrożeniu zmian |
| D-203 (1168) | 💡 | magazyn petów, **usuwanie zamiast sprzedaży** |
| D-209 (1216) | 💡 | 10 Diamentów na start |
| D-210 (1224) | 💡 | pierwsza wersja: **cztery krainy po ok. godzinie** |
| D-214 (1255) | ✅ | kuźnia i enchanter zamiast sklepów |
| D-226 (1365) | ✅ | ulepszanie z ryzykiem utraty (w części zastąpione przez D-247) |
| D-230 (1399) | ✅ | zbroje gładkie tylko z kuźni; legendy i Unique tylko przy rzucie ich rzadkości |
| D-231 (1407) | ✅ | premia setu za komplet |
| D-232 (1416) | ✅ | drzewko: umiejętności klas, sloty działają w walce |
| D-235 (1442) | ✅ | składniki zamiast tokenów krain |
| D-245 (1529) | ✅ | ulepszanie ocen statystyk bez zmiany rzadkości |
| D-247 (1548) | ✅ | oceny F–SSS, Rybki za rolkę, bez utraty przedmiotu |
| D-252 (1599) | ✅ | duże liczby ze skrótem K / M / B / T |
| D-255 (1625) | ✅ | okno ekwipunku Candy Sky (UI, liczby bez zmian) |

Otwarte pytania z `B&C/Produkcja/Pytania otwarte.md` (wiersz w nawiasie):
- 127 (1316): ulepszenia zagrody;
- 144 (1497): węzły „soon”, zamknięte jako nieaktualne;
- 146 (1519): szczegóły kuźni;
- 163 (1714): przeniesione do 177;
- 174 (1827): tokeny;
- 177 (1864): ulepszanie i ryzyko;
- 182 (1929): skala statystyk przedmiotów;
- **185 (1962): liczby ocen F–SSS**;
- **190 (2034): progi skrótów liczb**;
- **202 (2162): czy punkty za poziom zejdą do 0**.

---

## 11. Sprzeczności i luki

1. **Cel długości gry.** Dziś gra trwa ok. 80 min na trzy krainy (rozdz. 9). Zapisane cele się rozjeżdżają:
   - D-200 i D-210 (propozycje): ok. 1 h na krainę, czyli 3–4 h;
   - D-076 ✅ z korektą Karola: ok. 10 h przed ostatnim biomem;
   - dzisiejszy cel: ok. 8 h na 3–4 krainy.

   To 6–7 razy dłużej niż dziś. Ok. 145 walk (rozdz. 1.7) musiałoby urosnąć do ok. 900–1 000 albo każda walka musiałaby trwać dłużej.
2. **Punkty statystyk.** D-140 ✅ mówi „Diamenty zamiast punktów”, a kod daje 10 punktów samo za poziom (D-165, `swiat/stan_gracza/dane.py:64-65`). Sprawa czeka w pytaniu 202.
3. **Klient a serwer kuźni:**
   - komentarz „Unique wyłączone” (`src/shared/KuzniaDane.luau:13`), a na serwerze Unique jest włączony od szczęścia 96 (`swiat/kuznia/ustawienia.json:141`);
   - szanse w oknie „?” (`KuzniaDane.luau:95-121`) nie mają Unique ani mnożnika ×0,5 za składniki z niższej krainy.
4. **Enchanter:** klient pokazuje 11 zaklęć z tierami, a silnik zna 2 (trucizna, podpalenie) i ma stałe szanse 0,3 / 0,25 zamiast szans według rzadkości (`ustawienia.json:178-195`).
5. **Oceny F–SSS (D-247 ✅).** Klient woła `ulepsz(uid, statystyka, ocena)`, a serwer w repo zna tylko mnożnik, który **niszczy przedmiot przy porażce**. Liczb ocen w ustawieniach brak, a rejestr mówi „nie wypchnięte” (`B&C/Produkcja/Rejestr decyzji.md:1557`).
6. **D-235 (składniki zamiast tokenów).** Tokeny dalej wypadają z każdej wygranej, a kuźnia wymaga 1 tokenu na wykucie (`swiat/kuznia/ustawienia.json:46`).
7. **Mistrz gry:**
   - płaci przez `przyznaj`, które liczy się jako wygrana walka (`src/server/MistrzGier.server.luau:195-206`), więc może nabijać questy „wygrane” i łup kowala;
   - pole przedmiotu daje tylko leśne Lv 1.
8. **Pety:**
   - D-203 (propozycja) mówi „bez sprzedaży”, a sprzedaż działa (`swiat/pety_proba/ustawienia.json:179`);
   - D-153 (2 → 4 → 6 → 8) i pytanie 127 kontra 5 miejsc za 0 w kodzie.
9. **Drzewko a Diamenty:** pełne drzewko kosztuje 6 010–6 670, a do końca Dżungli gracz ma ok. 600. Do tego:
   - poziomy 2–5 umiejętności to atrapa;
   - 6 węzłów petów jest „soon”;
   - D-209 (10 Diamentów na start) nie jest w kodzie: start z zapisem daje 0.
10. **Sklep Robux:**
    - wszystkie oferty to atrapy (`produkt = 0`), brak ProcessReceipt;
    - STARTER PACK obiecuje mikstury, których nie ma;
    - „2X LUCK” obiecuje lepsze jajka, a szanse jajek są stałe.
11. **Start TEST:** 1000 Diamentów i ręczne statystyki (`src/server/PlayerStatsDefaults.server.luau:5-9`) działają, gdy zapis jest wyłączony. Przy włączonym zapisie startuje się od 0.
12. **Bronie Unique (L30, broń 12)** nie mają żadnego źródła w grze.
13. **Dwa systemy ulepszania obok siebie:**
    - stary kowal (5 poziomów, materiały z rozbiórki, łup tylko Lv 1);
    - stare ulepszanie mnożnikiem w kuźni;
    - planowane oceny.

    Które okno otwiera klawisz E u kowala w wydaniu: nie ustaliłem.
14. **Przedmioty prawie nic nie dają:**
    - broń z poziomu 8 + 4·L (48 na L10, 100 na L23) przytłacza broń przedmiotu (+1…+12);
    - pancerz z poziomu 3 + 1,5·L też.

    Kuźnia, oceny i sety zmieniają więc mało, dopóki ten wzór zostaje (`BALANS_2911.md:69` mówi to samo).
15. **Symulator** nie zna kuźni, ocen, setów, drzewka, questów ani mistrza gry, a jego ostatni wynik jest sprzed 30.11. Na nim nie da się dziś stroić 8 godzin.
16. **Brakuje czwartej krainy:** Pustynia to „COMING SOON” (`swiat/dzungla_pas_gra/zrodla/DaneDzungli.luau:41`), a D-210 zakłada cztery.
17. **Evolution Shard** wypada ze Strażników (10%), ale ewolucja jest poza wydaniem, więc waluta nie ma ujścia.
18. **Rasy** mają opisy cech („MORE HEALTH & STRENGTH”), a liczb premii w kodzie nie znaleziono.
