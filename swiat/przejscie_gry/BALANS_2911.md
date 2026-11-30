# Balans 29.11 — bronie puli, zestawy zbroi (D-173), potwory: stan gry i warianty A / B

> **DO PRZELICZENIA PO ZMIANACH Z 30.11.2026.** Sesja główna 30.11: trening (stanowiska AFK, sklep trenera, mini-gry) wypadł z gry — statystyki idą z przedmiotów, drzewka i petów. Liczby niżej opisują stan sprzed tej zmiany; nie stroić ich, balans będzie przeliczony po wszystkich zmianach.

> **PROPOZYCJA, NIE KANON.** Liczone offline (port silnika walki, dane czytane z plików gry 29.11), bez Studio.
> Żadne pliki gry nie zostały zmienione — warianty to zmiany na kopii danych w symulatorze. Wdrożenie dopiero po
> wyborze Karola (D-165–D-173 mają jeden podpis — czekają na Pawła). Autor: agent Karola, 29.11.2026.

## Dla Karola (krótko)

- **Dziś sprzęt prawie nic nie zmienia.** Wizyta u zbrojmistrza podnosi szansę ze Strażnikiem o 2–3 pp, cały sklep razem o ok. 12 pp, a gra ze sklepem i bez niego trwa tyle samo (80 min). Bronie puli mają Broń +1…+3 przy broni bohatera 12–48, więc Mag kupuje Kostur Ucznia dopiero ok. 21. poziomu, a Wojownik broni puli w ogóle nie ma.
- **Długość jest w celu** (typowy gracz: 80 min), **Strażnicy Bagna i Dżungli są za łatwi** (typowy gracz bije Topiel i Węża za pierwszym razem w 83–84%, cel 55–70%), a **seria jednego gatunku to 18–19 walk** (cel ≤ 10–12).
- **Serii nie skrócą same liczby, chyba że skrócą też grę.** Skraca ją mieszana zagroda: mniej więcej co trzecie odrodzenie to gatunek sąsiedniej zagrody. Seria spada z 18 do 8–9 walk, czas gry się nie zmienia (trzeba zmienić kod odradzania).
- **Proponuję A:**
  - bronie puli: Broń +3…+12 (ok. +25% broni bohatera) za 50–590 Rybek;
  - 8 zestawów wspólnych dla wszystkich klas (D-173) za 115–720 Rybek komplet, w miejsce dzisiejszej zbroi leśnej;
  - Bagno i Dżungla liczone tymi samymi wzorami;
  - Strażnicy biją mocniej (cios ×1,15 / ×1,3 / ×1,35);
  - Strażnik słabnie po porażce gracza („litość”: −10% za porażkę);
  - mieszane zagrody.
- **Wynik A:** 79 min; Strażnik za pierwszym razem 56 / 69 / 64%; nikt nie utyka (gracz bez sklepu najwyżej 8%, dziś 16%); seria 8 walk; sklep daje przy Strażniku +22 pp.
- **B** (sprzęt ×4–7, do tego mocniejsze zwykłe potwory Bagna i Dżungli) daje sklepowi +36 pp, a broń skraca walki o 7–10%. Gracz, który nic nie kupuje, utyka jednak u Topieli i Węża w 16–24% przypadków (niecierpliwy w 37–46%).
- **Co wybrać:** zalecam **A teraz, przed betą**. B dopiero wtedy, gdy beta pokaże, że gracze sami chodzą do zbrojmistrza. Oba warianty wymagają rzeczy, których nie ma: modeli 3D 40 części zestawów, 4 mieczy Wojownika i zmiany w kowalu („przedmiot dla każdej klasy”). To kosztuje więcej niż same liczby.
- **Krytycznie:** cel „każdy zakup wyraźnie przyspiesza grę” nie zadziała dla pojedynczych części zbroi. W lesie jest 40 części na 23 minuty gry, więc typowa wizyta daje +2 pp. Odczuwalne są broń i cały komplet, dlatego proponuję przycisk „kup komplet” i w oknie sklepu „szansa ze Strażnikiem 41% → 58%”.

## 1. Co nowego w symulatorze (`symulacja_przejscia.py`, `balans_2911.py`)

| Część | Jak liczone |
|---|---|
| Sklep zbrojmistrza jak w grze | zakupy idą przez kowala (`LogikaKowala.kup`): wszystkie przedmioty klasy z danych kowala — 72 z `sklep_przedmioty.json` + 10 broni puli z `bronie_klas_sklep.json` (D-167); kupione da się ulepszać. Gracz kupuje, gdy go stać i ma poziom; zakupy i ulepszenia razem, najpierw to, co daje najwięcej na Rybkę; zakłada w każdym slocie to, co mu naprawdę pomaga. Do dziś symulator brał stary katalog (`sklep_liczby.json`) bez broni puli i bez ulepszeń kupionych rzeczy |
| Ile daje punkt (założenie o graczu) | `WARTOSC_PUNKTU`: zmierzone portem silnika (poziom 5 / 12 / 20, potwory fizyczne i magiczne, +5 punktów, 1000 walk) — np. Broń +1 ≈ 0,7–0,9 pp szansy wygranej, Pancerz przedmiotu ≈ 0,2 pp |
| Propozycje przedmiotów (tylko kopia danych) | `zastosuj_zmiany`: `przedmioty` (usuń / zmień / dodaj; „klasa: *” = przedmiot dla każdej klasy, D-173), `komplety` (premia za komplet — w grze jej nie ma) |
| Mieszane zagrody (propozycja) | `domieszka`: każde odrodzenie w zwykłej zagrodzie z szansą X to gatunek sąsiedniej zagrody tej krainy (na poziomach tej zagrody) |
| Litość Strażnika (propozycja) | `litosc`: po każdej przegranej ze Strażnikiem −10% jego życia i ciosu dla tego gracza, najwyżej −40%, do wygranej |
| Nowy sposób gry | „Typowy, idzie dalej, gdy wygrywa łatwo”: do następnej zagrody wchodzi do 2 poziomów wcześniej, gdy w 24 próbnych walkach z jej najsłabszym potworem wygrywa ≥ 75% (silniejszy sprzęt = wcześniej dalej) |
| Nowe miary | efekt każdej wizyty z zakupem (szansa ze Strażnikiem krainy przed / po i czas walki w zagrodzie, 120 walk na wspólnych ziarnach), nagrody w 1. godzinie i najdłuższa przerwa bez nagrody, minuty oglądania walk, pierwszy zakup, Rybki największe i na końcu |

Testy: `test_symulacji.py` — **28 testów, wszystkie zielone** (było 20; nowe: sklep kowala i bronie puli, przedmioty wspólne i usuwanie, premia za komplet, mieszane zagrody, litość, wejście „gdy wygrywa łatwo”, pomiar efektu zakupów, warianty A / B).
Przeliczenie: `python -B swiat/przejscie_gry/balans_2911.py` (40 graczy na klasę, ok. 10 min) → `balans_2911.json` + tabele na ekran.

## 2. Cele i wynik — stan / A / B w jednej tabeli

Typowy gracz = walki + 10 min treningu AFK na godzinę + kowal + pety + sklep trenera + **sklep zbrojmistrza** (od dziś symulator liczy go jak w grze). 40 graczy na klasę i sposób gry, średnio z trzech klas (mediany).

| Miara | Cel | Stan 29.11 | Stan + same mieszane zagrody | **A** | B |
|---|---|---|---|---|---|
| Trzy biomy (min; las / Bagno / Dżungla) | 60–90 | 79,8 (24 / 27 / 29) | 80,3 | **78,6** (24 / 26 / 29) | 77,6 (23 / 26 / 28) |
| Strażnik za 1. razem: Gaj / Topiel / Wąż (%) | 55–70 | 61 / **83 / 84** | 68 / 88 / 89 | **56 / 69 / 64** | 59 / 62 / 62 |
| Utknęło (5+ przegranych, najgorszy Strażnik): typowy / bez sklepu / tylko walki / niecierpliwy (%) | nikt | 0 / 0 / 16 / 39 | 0 / 0 / 13 / 29 | **0 / 1 / 8 / 19** | 0 / 2 / 24 / 46 |
| Seria jednego gatunku (mediana / 90% graczy) | ≤ 10–12 | **18,3 / 19,3** | 9,2 / 12,4 | **8 / 11,4** | 8,5 / 11,7 |
| Minuta AFK oszczędza (min walki) | ≤ 1 | 0,48 | 0,44 | **0,41** | 0,55 |
| Ile daje sklep przy Strażniku (pp: typowy − bez sklepu) | wyraźnie | +12 | — | **+22** | +36 |
| Czas gry bez sklepu → ze sklepem (min) | krócej | 79,7 → 79,8 | — | 81,9 → 78,6 | 84,8 → 77,6 |
| Wizyta z zakupem: szansa ze Strażnikiem (mediana, pp) | — | 1,7–3,3 | — | 1,7 | 1,7–2,5 |
| Wizyta z bronią: szansa (pp) / czas walki w zagrodzie | — | 0–5 / −1…−4% | — | 4–5 / −4…−6% | 5–8 / −7…−10% |
| Wizyt „odczuwalnych” (≥ +5 pp albo walka ≥ 8% krótsza) | — | 27–37% | — | 33–35% | 37–48% |
| Minut oglądania walk | — | 18–22 | — | 18–20 | 17–19 |
| Kupionych przedmiotów: Wojownik / Zwiadowca / Mag (w tym w lesie) | — | 12 (6) / 14 (7) / **7 (4)** | — | 22 (10) / 20 (11) / 16 (11) | 25 (11) / 24 (11) / 17 (10) |
| Pierwszy zakup (minuta gry) | wcześnie | 7 | 7 | **1,4** | 1,4 |
| Nagród w 1. godzinie / najdłuższa przerwa bez nagrody (min) | dużo / krótko | 46–54 / 7,5–8,6 | 45–54 / 7,8–8,3 | 55–60 / 6,4–8 | 56–64 / 6,1–8,2 |
| Rybki: stracone / zarobione / zostaje na końcu | bez nadmiaru i głodu | 276 / 21 522 / 3 129 (15%) | 243 / 21 679 / 3 314 | 228 / 21 907 / **2 771 (13%)** | 215 / 21 954 / 2 771 |
| Wydane: przedmioty / kowal / jajka | — | 3 750 / 7 220 / 7 200 | — | 5 890 / 5 970 / 7 200 | 7 280 / 4 620 / 7 200 |
| Typowy, który idzie dalej, gdy wygrywa łatwo: min; Strażnik za 1. razem | — | 77,3; 60 / 78 / 81 | 77,5 | 75,3; 57 / 60 / 55 | 73,1; 59 / 55 / 56 |

„Nagroda” = awans, zakup, nowy przedmiot z łupu, nowy pet, nowa zagroda (bez Strażników). Najwięcej Rybek naraz: ok. 3,6–4 tys. we wszystkich wariantach — nie ma ani głodu, ani nadmiaru. Największy wydatek to jajka (1/3 wszystkich Rybek).

### Co wynika ze stanu dziś

- **Sprzęt jest za słaby, żeby go poczuć.** Broń bohatera to 4 × poziom + 8, punkty statystyk 30 + 10 × (poziom − 1). Broń puli Lv 10 dodaje Broń +3 (6% broni bohatera), a zbroja Bagna i Dżungli +4…+9 punktów przy 150–250 punktach z poziomu. Pancerz przedmiotu jest wart ok. 0,2 pp za punkt i nic nie daje przeciw potworom magicznym, więc „Pancerz +12” na klacie wygląda na dużo, a daje 2–3 pp.
- **Mag kupuje 7 rzeczy na całą grę.** Ma tylko 4 sloty (bez rękawic i butów), a broń puli przegrywa z jego startowym kosturem ulepszonym u kowala.
- **Strażnicy Topieli i Węża są za łatwi dla typowego gracza** (83–84%), a za trudni dla gracza, który nie korzysta ze sklepu ani z treningu (utknęło: tylko walki 16%, niecierpliwy 39%). Różnica między graczem, który używa wszystkiego, a takim, który nie używa niczego, jest za duża na jeden poziom trudności — stąd litość.
- **Mieszane zagrody działają w każdym wariancie:** seria spada z 18 do 9 walk przy tym samym czasie gry. Strażnicy wychodzą przy nich odrobinę łatwiejsi, dlatego w A i B stroiłem ich razem z mieszanymi zagrodami.

## 3. Pełne tabele (40 graczy na klasę; generowane: `python -B swiat/przejscie_gry/balans_2911.py`)

#### Stan gry 29.11 (pliki gry)

| Sposób gry | Koniec (min) | Las / Bagno / Dżungla | Strażnik za 1. razem (%) | Utknęło (%) | Seria (med / p90) | Rybki stracone / zarobione | Zostaje na końcu |
|---|---:|---|---|---|---|---|---:|
| Tylko walki | 64,8 | 16,5 / 23,4 / 24,7 | 34 / 21 / 30 | 2 / 14 / 16 | 19,7 / 22,4 | 6 428 / 20 839 | 14 557 |
| Walki + AFK 10 min/h | 73,8 | 20,9 / 25,8 / 26,7 | 48 / 44 / 66 | 0 / 5 / 0 | 19,5 / 20,7 | 3 438 / 20 662 | 17 448 |
| Walki + AFK + kowal + pety (bez sklepu) | 79,7 | 23,3 / 27,6 / 28,8 | 53 / 62 / 78 | 0 / 0 / 0 | 18,8 / 20,4 | 539 / 21 509 | 6 558 |
| **Typowy: wszystko + sklep zbrojmistrza** | 79,8 | 23,9 / 26,6 / 28,8 | 61 / 83 / 84 | 0 / 0 / 0 | 18,3 / 19,3 | 276 / 21 522 | 3 129 |
| Typowy, idzie dalej, gdy wygrywa łatwo | 77,3 | 23,9 / 26,1 / 26,8 | 60 / 78 / 81 | 0 / 0 / 0 | 23,3 / 30 | 257 / 20 743 | 3 702 |
| Gracz AFK 20 min/h | 97,2 | 27,8 / 31,7 / 37,1 | 81 / 87 / 95 | 0 / 0 / 0 | 18 / 19 | 146 / 21 672 | 2 910 |
| AFK i przeskakiwanie | 47,4 | 18,6 / 9,9 / 18 | 0 / 4 / 8 | 82 / 74 / 52 | 4,5 / 8,4 | 2 798 / 7 164 | 3 335 |
| Niecierpliwy (bez treningu) | 39,6 | 9,8 / 13,7 / 15,8 | 18 / 16 / 17 | 9 / 39 / 25 | 20,8 / 23,7 | 7 906 / 17 077 | 9 281 |

Minuta AFK oszczędza 0,5 min walki.

| Klasa | Kupionych (w lesie) | Ulepszeń | Wydane: przedmioty / kowal / jajka | Wizyta z zakupem: szansa ze Strażnikiem (pp) / czas walki (%) | Wizyta z bronią | Wizyt odczuwalnych | Minut oglądania walk | Pierwszy zakup (min) | Nagród w 1. godzinie / najdłuższa przerwa (min) |
|---|---|---:|---|---|---|---:|---:|---:|---|
| wojownik | 12 (6) | 25 | 3 775 / 7 125 / 7 200 | 3,3 / -1,6 | 5 / -4 | 37% | 21,8 | 7,5 | 49,5 / 8,6 |
| zwiadowca | 14 (7) | 24 | 3 740 / 7 325 / 7 200 | 2,5 / -2,6 | 0,8 / -2,7 | 31% | 19,7 | 7 | 54 / 7,5 |
| mag | 7 (4) | 14 | 3 725 / 7 198 / 7 200 | 1,7 / -0,8 | 0 / -1,4 | 27% | 18,3 | 7 | 46 / 8,6 |

#### Stan gry + same mieszane zagrody

| Sposób gry | Koniec (min) | Las / Bagno / Dżungla | Strażnik za 1. razem (%) | Utknęło (%) | Seria (med / p90) | Rybki stracone / zarobione | Zostaje na końcu |
|---|---:|---|---|---|---|---|---:|
| Tylko walki | 64 | 17,2 / 21,7 / 24,2 | 32 / 23 / 38 | 1 / 13 / 8 | 9,2 / 13 | 6 225 / 20 724 | 14 625 |
| Walki + AFK 10 min/h | 73,7 | 20,8 / 25,5 / 26,9 | 48 / 48 / 55 | 0 / 1 / 0 | 8,7 / 11,7 | 3 583 / 21 046 | 17 514 |
| Walki + AFK + kowal + pety (bez sklepu) | 80,1 | 23,7 / 27,1 / 28,8 | 62 / 68 / 83 | 0 / 0 / 0 | 8,8 / 11,8 | 691 / 21 539 | 6 406 |
| **Typowy: wszystko + sklep zbrojmistrza** | 80,3 | 23,7 / 26,7 / 29 | 68 / 88 / 89 | 0 / 0 / 0 | 9,2 / 12,4 | 243 / 21 679 | 3 314 |
| Typowy, idzie dalej, gdy wygrywa łatwo | 77,5 | 24,2 / 25,6 / 26,7 | 53 / 77 / 92 | 0 / 0 / 0 | 8 / 11,1 | 257 / 20 615 | 3 734 |
| Gracz AFK 20 min/h | 97,3 | 28 / 31,6 / 33,6 | 73 / 85 / 96 | 0 / 0 / 0 | 8,2 / 11 | 157 / 21 664 | 3 040 |
| AFK i przeskakiwanie | 46,6 | 18,9 / 9,7 / 17 | 0 / 1 / 11 | 89 / 76 / 35 | 4,8 / 7,7 | 2 687 / 7 089 | 3 254 |
| Niecierpliwy (bez treningu) | 39,6 | 10,2 / 13,7 / 15,4 | 24 / 11 / 25 | 11 / 29 / 19 | 10,3 / 14 | 7 628 / 17 150 | 9 629 |

Minuta AFK oszczędza 0,4 min walki.

| Klasa | Kupionych (w lesie) | Ulepszeń | Wydane: przedmioty / kowal / jajka | Wizyta z zakupem: szansa ze Strażnikiem (pp) / czas walki (%) | Wizyta z bronią | Wizyt odczuwalnych | Minut oglądania walk | Pierwszy zakup (min) | Nagród w 1. godzinie / najdłuższa przerwa (min) |
|---|---|---:|---|---|---|---:|---:|---:|---|
| wojownik | 12 (6) | 24 | 3 825 / 6 850 / 7 200 | 2,5 / -1,7 | 5 / -4,2 | 35% | 21,8 | 7,6 | 50 / 7,8 |
| zwiadowca | 14 (7) | 23 | 3 810 / 6 850 / 7 200 | 2,5 / -2,5 | 1,7 / -2,6 | 32% | 19,4 | 7 | 53,5 / 7,9 |
| mag | 7 (3) | 14 | 3 562 / 7 332 / 7 200 | 0,8 / -0,6 | 0 / -1,4 | 26% | 18,5 | 7 | 45 / 8,3 |

#### A — sprzęt ×2–4, mocniejsi Strażnicy, litość, mieszane zagrody

| Sposób gry | Koniec (min) | Las / Bagno / Dżungla | Strażnik za 1. razem (%) | Utknęło (%) | Seria (med / p90) | Rybki stracone / zarobione | Zostaje na końcu |
|---|---:|---|---|---|---|---|---:|
| Tylko walki | 66 | 17,3 / 21,9 / 26,2 | 21 / 10 / 4 | 0 / 5 / 8 | 9,2 / 12,8 | 6 930 / 21 369 | 14 546 |
| Walki + AFK 10 min/h | 76,2 | 20,9 / 26,1 / 28,4 | 37 / 24 / 19 | 0 / 0 / 1 | 9 / 12 | 3 940 / 22 179 | 18 312 |
| Walki + AFK + kowal + pety (bez sklepu) | 81,9 | 24 / 27,7 / 30 | 44 / 38 / 40 | 0 / 0 / 1 | 8,3 / 11,7 | 903 / 22 479 | 6 957 |
| **Typowy: wszystko + sklep zbrojmistrza** | 78,6 | 23,5 / 25,9 / 28,6 | 56 / 69 / 64 | 0 / 0 / 0 | 8 / 11,4 | 228 / 21 907 | 2 771 |
| Typowy, idzie dalej, gdy wygrywa łatwo | 75,3 | 23,6 / 24,1 / 27,1 | 57 / 60 / 55 | 0 / 0 / 0 | 7 / 10,4 | 245 / 21 184 | 2 785 |
| Gracz AFK 20 min/h | 94,4 | 27,8 / 30,8 / 33,4 | 67 / 68 / 70 | 0 / 0 / 0 | 8,2 / 11,4 | 142 / 21 923 | 2 684 |
| AFK i przeskakiwanie | 45 | 16,7 / 8,5 / 19,3 | 0 / 1 / 0 | 20 / 42 / 49 | 6,3 / 10,1 | 2 600 / 5 926 | 2 518 |
| Niecierpliwy (bez treningu) | 40,4 | 9,9 / 13,6 / 16,4 | 13 / 4 / 5 | 0 / 8 / 19 | 10,7 / 15 | 7 947 / 17 357 | 9 468 |

Minuta AFK oszczędza 0,4 min walki.

| Klasa | Kupionych (w lesie) | Ulepszeń | Wydane: przedmioty / kowal / jajka | Wizyta z zakupem: szansa ze Strażnikiem (pp) / czas walki (%) | Wizyta z bronią | Wizyt odczuwalnych | Minut oglądania walk | Pierwszy zakup (min) | Nagród w 1. godzinie / najdłuższa przerwa (min) |
|---|---|---:|---|---|---|---:|---:|---:|---|
| wojownik | 22 (10) | 15 | 6 302 / 5 422 / 7 200 | 1,7 / -0,9 | 4,2 / -6,3 | 35% | 20 | 1,4 | 60 / 6,4 |
| zwiadowca | 20 (11) | 17 | 5 698 / 6 122 / 7 200 | 1,7 / -1,2 | 5 / -5,1 | 33% | 19,1 | 1,4 | 60 / 7,1 |
| mag | 16 (11) | 15 | 5 655 / 6 358 / 7 200 | 1,7 / -0,2 | 4,2 / -4,2 | 33% | 17,7 | 1,4 | 55 / 8 |

#### B — sprzęt ×4–7 jako główna nagroda, mocniejsze potwory, litość, mieszane zagrody

| Sposób gry | Koniec (min) | Las / Bagno / Dżungla | Strażnik za 1. razem (%) | Utknęło (%) | Seria (med / p90) | Rybki stracone / zarobione | Zostaje na końcu |
|---|---:|---|---|---|---|---|---:|
| Tylko walki | 70,4 | 18 / 23,5 / 27,9 | 14 / 6 / 2 | 0 / 16 / 24 | 9,5 / 13,7 | 8 951 / 20 622 | 11 852 |
| Walki + AFK 10 min/h | 78,3 | 22,4 / 26,8 / 29,4 | 21 / 14 / 17 | 0 / 1 / 2 | 9,5 / 13 | 5 410 / 21 825 | 16 437 |
| Walki + AFK + kowal + pety (bez sklepu) | 84,8 | 25 / 28,3 / 30,3 | 26 / 27 / 23 | 0 / 0 / 2 | 8,7 / 11,7 | 1 349 / 22 616 | 6 947 |
| **Typowy: wszystko + sklep zbrojmistrza** | 77,6 | 23 / 25,6 / 27,9 | 59 / 62 / 62 | 0 / 0 / 0 | 8,5 / 11,7 | 215 / 21 954 | 2 771 |
| Typowy, idzie dalej, gdy wygrywa łatwo | 73,1 | 23 / 23,3 / 26,3 | 59 / 55 / 56 | 0 / 0 / 0 | 7,2 / 10 | 268 / 21 075 | 2 656 |
| Gracz AFK 20 min/h | 91,5 | 27,5 / 30,6 / 32,6 | 68 / 61 / 66 | 0 / 0 / 0 | 8,5 / 11,7 | 173 / 21 990 | 2 667 |
| AFK i przeskakiwanie | 48,4 | 17,2 / 10,1 / 19,6 | 0 / 1 / 1 | 45 / 64 / 61 | 6,8 / 10,4 | 3 142 / 6 847 | 2 775 |
| Niecierpliwy (bez treningu) | 43,6 | 10,4 / 14,6 / 18,1 | 4 / 1 / 1 | 2 / 37 / 46 | 11 / 14,4 | 10 231 / 16 599 | 6 640 |

Minuta AFK oszczędza 0,6 min walki.

| Klasa | Kupionych (w lesie) | Ulepszeń | Wydane: przedmioty / kowal / jajka | Wizyta z zakupem: szansa ze Strażnikiem (pp) / czas walki (%) | Wizyta z bronią | Wizyt odczuwalnych | Minut oglądania walk | Pierwszy zakup (min) | Nagród w 1. godzinie / najdłuższa przerwa (min) |
|---|---|---:|---|---|---|---:|---:|---:|---|
| wojownik | 25 (11) | 12 | 7 955 / 4 158 / 7 200 | 2,5 / -1 | 8,3 / -10 | 48% | 19,1 | 1,4 | 64 / 6,7 |
| zwiadowca | 24 (11) | 13,5 | 7 398 / 4 605 / 7 200 | 1,7 / -1 | 7,1 / -8,9 | 37% | 17,5 | 1,4 | 64 / 6,1 |
| mag | 17 (10) | 12 | 6 475 / 5 100 / 7 200 | 1,7 / 0 | 5 / -6,6 | 39% | 17,1 | 1,4 | 56 / 8,2 |

## 4. Liczby wariantów (do wpisania po wyborze)

Wzory w `balans_2911.py` (`WZORY`, `SWIAT_WARIANTU`) — jedna gałka zmienia całą linię. Bohater bez przedmiotów ma broń 4 × poziom + 8 (Lv 1: 12, Lv 10: 48, Lv 22: 96) i 30 + 10 × (poziom − 1) punktów statystyk.

### 4.1 Bronie puli Lv 1–10 (każda klasa; Wojownik — 4 nowe miecze z notatki puli, Lv 7 = dzisiejszy Liściasty Miecz Gaju)

| Poziom | Dziś Mag: Rybki; +0 | Dziś Zwiadowca: Rybki; +0 | A: Rybki; Broń; druga; waga (Mag) | B: Rybki; Broń; druga; waga (Mag) |
|---:|---|---|---|---|
| 1 | 50; Broń +1 | 35; Broń +1 | 50; +3; +0; 0,83 (1,46) | 55; +5; +1; 0,83 (1,46) |
| 3 | 175; Broń +1, Int +1 | 125; Broń +1, Szcz. +1 | 170; +5; +1; 1 (1,75) | 195; +9; +2; 1 (1,75) |
| 5 | 325; Broń +2, Int +1 | 225; Broń +2, Szcz. +1 | 290; +7; +1; 1,17 (2,04) | 335; +13; +3; 1,17 (2,04) |
| 7 | 500; Broń +2, Int +2 | 350; Broń +2, Szcz. +2 | 410; +9; +2; 1,33 (2,33) | 475; +16; +4; 1,33 (2,33) |
| 10 | 725; Broń +3, Int +3 | 550; Broń +3, Szcz. +2 | 590; +12; +3; 1,58 (2,77) | 685; +22; +6; 1,58 (2,77) |

Ulepszenie u kowala zostaje jak dziś: +1 Broń na poziom ulepszenia (Mag także +1 Int).

„Druga” = Inteligencja Maga, Szczęście Zwiadowcy, Siła Wojownika. Waga ulepszeń: koszt u kowala = 150 / 300 / 450 / 650 / 900 Rybek × waga (dziś stała: 1, Mag 1,75; w wariantach rośnie z poziomem przedmiotu, inaczej tanie ulepszenia broni leśnej wypierają zakup broni Bagna i Dżungli). Stara broń leśna Lv 7 Maga i Zwiadowcy (`kot_mag_las_kostur`, `zwiadowca_las_sztylet` — te same liczby i cena co broń puli Lv 7) znika z oferty.

### 4.2 Zestawy zbroi wspólne dla klas (D-173: 8 zestawów z 40 ikon 28.11, każda klasa może założyć każdy)

Dwie linie: **„Uczeń”** (ikony Maga) daje Kondycję i Inteligencję, **„Włóczęga”** (ikony Zwiadowcy) Siłę i Zręczność; klata ma do tego Pancerz. Zestawy zastępują w ofercie dzisiejszą zbroję leśną klas (13 przedmiotów: `rycerz_las_*`, `zwiadowca_las_*`, `kot_mag_las_*` bez broni i drugiej ręki) — „bez starego obok nowego”. Ulepszenie części: +1 do pierwszej statystyki linii (większe części +1 / +1). Ceny części: hełm 22%, klata 26%, rękawice 18%, pas 16%, buty 18% kompletu.

| Zestaw (wymagany poziom) | Części (nazwy z ikon 28.11) | A: komplet (Rybki); punkty statystyk hełm / klata / rękawice / pas / buty; Pancerz klaty | B: to samo |
|---|---|---|---|
| Uczeń 1 (Lv 1) | Szpiczasty Lejek, Szlafrok w Gwiazdki, Rękawice do Zmywania, Sznur od Szlafroka, Kapcie z Pomponem | 115; 2 / 2 / 1 / 1 / 1; +3 | 135; 3 / 3 / 2 / 2 / 2; +3 |
| Uczeń 2 (Lv 3) | Kapelusz z Gazety, Peleryna z Obrusa, Mitenki w Gwiazdki, Szarfa w Gwiazdki, Sandały Pielgrzyma | 325; 3 / 3 / 2 / 2 / 2; +4 | 365; 4 / 5 / 4 / 3 / 4; +5 |
| Uczeń 3 (Lv 5) | Szlafmyca Mędrca, Szata z Zasłony, Rękawiczki Kuglarza, Pas z Fiolkami, Pantofle z Zawijasem | 525; 4 / 5 / 3 / 3 / 3; +5 | 600; 6 / 7 / 5 / 4 / 5; +7 |
| Uczeń 4 (Lv 7) | Turban z Ręcznika, Kamizelka Alchemika, Rękawice Alchemika, Pas Alchemika, Filcowe Buty | 720; 5 / 6 / 4 / 4 / 4; +6 | 835; 8 / 9 / 6 / 6 / 6; +9 |
| Włóczęga 1 (Lv 1) | Kaptur z Worka po Ziemniakach, Kurtka z Kory, Rękawiczki bez Palców, Pasek z Pnącza, Trampki Wiewiórki | 115; 2 / 2 / 1 / 1 / 1; +3 | 135; 3 / 3 / 2 / 2 / 2; +3 |
| Włóczęga 2 (Lv 3) | Czapka Grzybiarza, Kamizelka z Kieszeniami, Rękawice Zbieracza Jagód, Pas Zbieracza z Woreczkami, Łapcie z Łyka | 325; 3 / 3 / 2 / 2 / 2; +4 | 365; 4 / 5 / 4 / 3 / 4; +5 |
| Włóczęga 3 (Lv 5) | Opaska z Łopianu, Kubrak Drwala, Opaski Łucznika, Pas z Szyszkami, Mokasyny z Liści | 525; 4 / 5 / 3 / 3 / 3; +5 | 600; 6 / 7 / 5 / 4 / 5; +7 |
| Włóczęga 4 (Lv 7) | Kaptur Kłusownika, Płaszcz z Mchu, Rękawice z Pajęczyny, Pas Kłusownika, Buty Kłusownika | 720; 5 / 6 / 4 / 4 / 4; +6 | 835; 8 / 9 / 6 / 6 / 6; +9 |

### 4.3 Bagno, Dżungla i druga ręka lasu (dzisiejsze przedmioty klas — te same statystyki, większe liczby; ceny A bez zmian, B +15%)

| Przedmiot | Poziom | Dziś: Rybki; +0 | A: Rybki; +0; ulepszenie | B: Rybki; +0; ulepszenie |
|---|---:|---|---|---|
| Dębowa Tarcza | 5 | 200; Blok +2%, Kond. +1 | 200; Kond. +2, Blok +2%; Blok +1% | 230; Kond. +3, Blok +2%; Blok +1% |
| Pas z Kłami | 10 | 250; Kond. +4 | 250; Kond. +5; Kond. +2 | 290; Kond. +8; Kond. +2 |
| Kolczaste Rękawice Topieli | 11 | 250; Siła +6 | 250; Siła +6; Siła +2 | 290; Siła +9; Siła +2 |
| Łuskowe Buty z Kolcem | 12 | 250; Zręcz. +6 | 250; Zręcz. +6; Zręcz. +2 | 290; Zręcz. +10; Zręcz. +2 |
| Hełm Topielca | 13 | 450; Pancerz +4, Kond. +4 | 450; Kond. +6, Pancerz +6; Kond. +2 | 520; Kond. +11, Pancerz +8; Kond. +3 |
| Tarcza ze Skorupy | 13 | 450; Blok +4%, Kond. +2 | 450; Kond. +5, Blok +4%; Blok +1% | 520; Kond. +7, Blok +4%; Blok +1% |
| Łuskowa Zbroja Topieli | 14 | 800; Pancerz +8 | 800; Kond. +6, Pancerz +12; Kond. +1, Pancerz +6 | 920; Kond. +11, Pancerz +16; Kond. +1, Pancerz +8 |
| Kościany Tasak Topieli | 15 | 850; Broń +4 | 850; Broń +17; Broń +1 | 975; Broń +31; Broń +2 |
| Pas z Jadeitowym Dyskiem | 17 | 400; Kond. +6 | 400; Kond. +8; Kond. +3 | 460; Kond. +12; Kond. +4 |
| Rękawice z Jadeitem | 18 | 400; Siła +9 | 400; Siła +9; Siła +3 | 460; Siła +14; Siła +3 |
| Złote Buty z Jadeitem | 19 | 400; Zręcz. +9 | 400; Zręcz. +9; Zręcz. +3 | 460; Zręcz. +15; Zręcz. +3 |
| Hełm Słońca z Pióropuszem | 20 | 750; Pancerz +6, Kond. +6 | 750; Kond. +9, Pancerz +9; Kond. +3 | 860; Kond. +15, Pancerz +12; Kond. +5 |
| Tarcza Słońca | 20 | 750; Blok +6%, Kond. +3 | 750; Kond. +7, Blok +6%; Blok +1% | 860; Kond. +11, Blok +6%; Blok +1% |
| Złota Zbroja Słońca | 21 | 1250; Pancerz +12 | 1250; Kond. +9, Pancerz +18; Kond. +1, Pancerz +8 | 1440; Kond. +16, Pancerz +24; Kond. +2, Pancerz +10 |
| Zębaty Miecz Słońca | 22 | 1250; Broń +6 | 1250; Broń +24; Broń +1 | 1440; Broń +43; Broń +2 |
| Kostur z Czaszką (Mag) | 15 | 1100; Broń +4, Int +4 | 1100; Broń +17, Int +5; Broń +1, Int +1 | 1265; Broń +31, Int +8; Broń +2, Int +1 |
| Berło Słońca (Mag) | 22 | 1750; Broń +6, Int +6 | 1750; Broń +24, Int +7; Broń +1, Int +1 | 2010; Broń +43, Int +12; Broń +2, Int +1 |
| Łuk Gaju z Kołczanem (Zwiadowca) | 5 | 200; Broń +2, Szcz. +2 | 200; Broń +2, Szcz. +2; Broń +1 | 230; Broń +3, Szcz. +3; Broń +1 |
| Kościany Łuk z Kołczanem (Zwiadowca) | 13 | 450; Broń +4, Szcz. +4 | 450; Broń +4, Szcz. +4; Broń +2 | 520; Broń +6, Szcz. +6; Broń +2 |
| Kieł Topielca (Zwiadowca) | 15 | 850; Broń +4 | 850; Broń +17; Broń +1 | 975; Broń +31; Broń +2 |
| Łuk Słońca z Kołczanem (Zwiadowca) | 20 | 750; Broń +6, Szcz. +6 | 750; Broń +6, Szcz. +6; Broń +3 | 860; Broń +9, Szcz. +9; Broń +3 |
| Jadeitowy Sierp (Zwiadowca) | 22 | 1250; Broń +6 | 1250; Broń +24; Broń +1 | 1440; Broń +43; Broń +2 |

Zbroja Bagna i Dżungli Zwiadowcy i Maga — tak samo jak Wojownika (te same wzory: hełm, klata, pas, rękawice, buty według slotu i poziomu); pełna lista w `balans_2911.json` → `przedmioty`. Waga ulepszeń jak w 4.1 (rośnie z poziomem, najwyżej 3).

### 4.4 Potwory (mnożnik „ciosu” = Broń i Siła potwora, baza i przyrost na poziom; życie = dodatek do modyfikatora)

| Potwór | Dziś | A | B |
|---|---|---|---|
| Strażnik Gaju | życie +0,53 | cios ×1,15 | życie +0,63 (+0,1), cios ×1,25 |
| Strażnik Topieli | życie +0,36 | cios ×1,3 | życie +0,61 (+0,25), cios ×1,1 × 1,25 |
| Wąż Stu Lian | życie +0,105 | życie +0,405 (+0,3), cios ×1,35 | życie +0,455 (+0,35), cios ×1,15 × 1,3 |
| Zwykłe i rzadkie potwory Bagna / Dżungli | — | bez zmian | cios ×1,1 / ×1,15 |
| Litość Strażnika (nowy kod) | brak | −10% życia i ciosu za przegraną, najwyżej −40% | to samo |
| Mieszane zagrody (nowy kod) | brak | ok. 1/3 odrodzeń: gatunek sąsiedniej zagrody | to samo |

Życie Strażników samo prawie nie działa (Wąż +0,6 życia: typowy gracz dalej wygrywa w ok. 70–85%) — działa cios. Strażników stroiłem na stanach bohatera z pierwszej próby (60 graczy, 40 walk na stan): A 62 / 61 / 63%, B 59 / 57 / 63%.

## 5. Gdzie wpisać liczby (po wyborze Karola)

| Co | Plik (łańcuch do gry) | Pola / stałe | Czyje |
|---|---|---|---|
| Bronie puli Maga i Zwiadowcy | `swiat/postacie/bronie_klas_sklep.py` → `bronie_klas_sklep.json` → `swiat/kowal_proba/dane.py` → `zrodla/DaneKowala.luau` (Studio: kowal) | `LICZBY` (poziom, cena, baza, krok), `WAGA` | Karol (D-167) |
| Miecze puli Wojownika | to samo + modele i ikony 4 nowych mieczy (dziś ich nie ma) | nowe wpisy w `LICZBY` | Karol |
| Zbroja i broń stopni (las / Bagno / Dżungla) | `swiat/postacie/sklep_ceny.py` → `sklep_liczby.json` → `sklep_katalog.py` → `sklep_przedmioty.json` → kowal | `statystyki_stopnia()`, ceny, `waga` | Karol |
| Zestawy wspólne (D-173) | nowy generator (jak `bronie_klas_sklep.py`) + **zmiana w kowalu**: `LogikaKowala.luau` / `logika_kowala.py` sprawdzają `P.klasa == klasa` (kupno, zakładanie, strój) — przedmiot dla każdej klasy to nowe pole (np. `klasy`); modele 3D zestawów nie istnieją (są tylko ikony) | — | Karol; ikony w oknie ekwipunku (`Shared.Items`) i okno sklepu — **Paweł** |
| Strażnik Gaju | `tools/walka/dane_walki.json` (`straznik_lasu`: `bron`, `statystyki.sila`, `modyfikatory.zycie`) | | Karol |
| Strażnik Topieli, Wąż Stu Lian, (B) zwykłe potwory | `swiat/bagno_pas_gra/przeciwnicy.py`, `swiat/dzungla_pas_gra/przeciwnicy.py` (`PRZEPISY[…]["modyfikatory"]["zycie"]`; cios: nowa stała obok `K_BIOMU` / `MNOZNIK_DOSWIADCZENIA`) | | Karol |
| Litość Strażnika | serwer walki w zagrodach (`swiat/las_pas_gra/zrodla/SerwerPasa.server.luau` / `swiat/las_potwory`) — modyfikator Strażnika po przegranych gracza | nowe liczby: 0,1 i 0,4 | Karol |
| Mieszane zagrody | `swiat/*_pas_gra/zrodla/DanePotworow*.luau` (pole zagrody) + odradzanie w `swiat/las_potwory/zrodla/SerwerPotworow.server.luau` (gatunek losowany przy odrodzeniu; klient już bierze szablon po gatunku potwora) | udział 0,35 | Karol |
| Napisy statystyk w podpowiedzi, okno sklepu i ekwipunku | pliki Pawła (okno sklepu, okno ekwipunku, `Shared.Items`) — liczby same się nie przepiszą, jeśli okno ich nie czyta z danych kowala | | **Paweł** |

## 6. Krytycznie (D-114): czy cele są dobre dla gry, która ma zarabiać i mieć szansę na viral

1. **„Każdy zakup wyraźnie przyspiesza grę” — cel źle postawiony.** W tej grze dalej idzie się poziomem (doświadczenie nie zależy od sprzętu), więc sprzęt może tylko zmniejszyć liczbę przegranych i skrócić walki. Nawet w B gra ze sklepem jest krótsza o 7 min z 85, a pojedyncza część zbroi daje +1–2 pp (40 części na 23 minuty lasu). Lepszy cel to **„każdy zakup widać”**. Do tego trzy rzeczy:
   - broń i cały komplet jako główne skoki siły (B: walka krótsza o 7–10%);
   - przycisk „kup komplet”;
   - w oknie sklepu przewidywana szansa ze Strażnikiem przed zakupem i po nim (serwer ma silnik walki, 60 walk liczy w ułamek sekundy).

   Ostatnie jest najtańszym sposobem, żeby zakup „poczuć” — i dobrym materiałem na klip („41% → 58%, idę na Węża”).
2. **60–90 min na trzy biomy to dobra długość testu bety, ale zła miara sukcesu.** Typowy gracz kończy całą treść w 1,5–3 sesjach. Gra będzie zarabiać i rosnąć dzięki powodom do powrotu (kolekcja petów, rzadkie odmiany potworów, kolejny biom, codzienne nagrody), a nie dzięki długości trzech biomów. Nie wydłużałbym gry grindem (BALANS_2711: krzywa doświadczenia ×1,5 = seria 35 walk). W becie mierzyć: ilu graczy dochodzi do Węża, po ilu minutach odpada reszta i czy gracze wracają następnego dnia.
3. **Pierwsza godzina ma dużo nagród (ok. 50–60, przerwa najwyżej 6–9 min), ale są płaskie.** Awans to +10 punktów rozdanych samo (niewidoczne), zakup daje dziś +2 pp, pierwszy zakup przychodzi w 7. minucie. W A i B pierwszy zakup wypada w 1.–2. minucie (część zestawu za 25 Rybek), a zakupów w godzinie jest prawie dwa razy więcej. Dalej jednak brakuje „wow”, czyli widocznego skoku siły: liczb ciosów, efektu założenia, wygranej ze Strażnikiem zaraz po zakupie.
4. **Strażnik 55–70% za pierwszym razem — dobry cel, ale tylko razem z litością.** Bez niej każdy wariant, w którym sprzęt ma znaczenie, zatrzymuje gracza, który nie chodzi do sklepu (A bez litości, wcześniejsze liczenie na 20 graczach na klasę: z graczy „tylko walki” utyka 57–80%). Litość (−10% za porażkę, najwyżej −40%) to mały kod i mniej frustracji w pierwszej sesji — tam, gdzie gra traci najwięcej graczy.
5. **Seria ≤ 10–12 — dobry cel, ale to sprawa treści, nie liczb.** Więcej doświadczenia skraca serię tylko razem z całą grą. Mieszane zagrody robią to bez skracania gry. Stałe „co trzecie odrodzenie to inny gatunek” (zamiast losowania) dałoby jeszcze krótsze serie.
6. **Silnik uczy złych wyborów.** Inteligencja jest dla Maga najsłabszą statystyką (ok. 0,35 pp za punkt — daje moc umiejętności, z malejącym zyskiem), a dla Wojownika najmocniejszą (0,9 pp — odporność na magię, mnożnik 2,2). Mag, który ubiera się „pod klasę”, wybiera gorzej. To pytanie o silnik dla Pawła i Karola, nie o ceny — do dopisania w pytaniach otwartych (nie mam prawa edytować sejfu).
7. **D-173 kosztuje więcej, niż się wydaje.** Zestawy wspólne to 40 modeli części (są tylko ikony), zmiana w kowalu (dziś przedmiot ma jedną klasę) i w oknach Pawła. Do czasu modeli A da się wdrażać po kawałku: najpierw bronie puli (modele są), Strażnicy, litość i mieszane zagrody. Zbroja leśna klas dostałaby wtedy tymczasowo liczby ze wzoru A — tego wariantu nie liczyłem.

## 7. Czego symulator nie widzi

- **Wyglądu i odczucia**: liczb ciosów na ekranie, efektów zakupu, modeli. Zestawy zbroi nie mają modeli 3D (tylko ikony) — w grze nie da się ich dziś założyć.
- **Prawdziwego wyboru gracza**: gracz w symulacji kupuje „najwięcej na Rybkę” i zakłada to, co realnie pomaga (wagi `WARTOSC_PUNKTU`); prawdziwy gracz ubiera się „pod klasę” (Mag → Inteligencja, która w silniku jest dla Maga najsłabsza) albo pod wygląd.
- **Pakietów „kup komplet”**, rabatów, sprzedaży przedmiotów, łupu innego niż przedmioty startowe (rzadkie D-142 / D-155 nie istnieją w danych), drzewka (nie działa w walce), Robuksów.
- **Kilku graczy na serwerze** (liczony 1 gracz), wyrzucenia po 20 min bez ruchu, sprzedaży petów i drugiego slotu peta.
- **Podpowiedzi celu** (czy gracz w ogóle znajdzie zbrojmistrza) — dlatego „Tylko walki” i „Niecierpliwy” w ogóle nie kupują; to skrajności, nie typowy gracz.
- Strażnicy strojeni na typowym graczu; tabela „sam bohater na poziomie Strażnika” z BALANS_2711 nie jest przeliczana.
