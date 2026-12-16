---
status: propozycja
tags: [gra, przedmioty, zestawy, rzadkość, las, dżungla]
źródło: "odpowiedź Karola z 16.12.2026 (D-285): „w lesie też jest jeden set legendarny, epicki itd. Ilości setów legendarnych, epickich przez krainy się nie zmieniają. Możesz mieć legendarny przedmiot z lasu, ale nie będzie tak mocny jak legendarny z następnej krainy”; nazwy, motywy i liczby — agent"
---
# Sety epickie i legendarne Lasu oraz epickie Dżungli (propozycja)

> [!info] W skrócie
> - Karol 16.12 ([[Rejestr decyzji]] D-285): **każda kraina ma tyle samo setów epickich i legendarnych** — po jednym na klasę. Legenda z Lasu jest słabsza niż legenda z Bagna.
> - Brakowało **8 setów**: w Lesie 3 epickie i 3 legendarne (zbroja z 5 części i broń klasy), w Dżungli 2 epickie zbroje (Wojownik i Zwiadowca; bronie „Jaguar” i „Słońce” już są, Mag ma zbroję `dzungla_kaplan_slonca`).
> - Ikony gotowe (4 arkusze, 8 kredytów Higgsfield, `assets/refs/przedmioty_las/`). **Pilot 3D:** legenda Wojownika z Lasu — Strażnik Gaju (zbroja i miecz). Reszta serii po akceptacji pilota.
> - Zmienia wcześniejszą zasadę z [[Sety epickie, legendarne i Unique — Bagno i Dżungla (propozycja)]] („Las ma tylko zwykłe sety”, Paweł 2.12) — ta zasada nie była zapisaną decyzją, D-285 Karola ją zastępuje.

## Osiem setów
Nazwy w grze po angielsku (gra jest po angielsku), w danych po polsku. Motywy z potworów i miejsc Lasu (Forest Slime, Shroomling, Thorn Wolf, Forest Troll, Grove Guardian, King Acorn).

| Kraina | Klasa | Rzadkość | Poziom | Set (PL / EN) | Broń (PL / EN) | Motyw |
|---|---|---|---|---|---|---|
| Las | Wojownik | epicki | 8 | Zbroja Leśnego Trolla / Forest Troll Armor | Kamienny Tasak Trolla / Troll Stone Cleaver | czaszka trolla z kłami, kamienne płyty na futrze; fioletowy akcent |
| Las | Zwiadowca | epicki | 8 | Strój Cierniowego Wilka / Thorn Wolf Garb | Cierniowy Łuk / Thornbow | kaptur z wilczym łbem, ciernie, futro; fioletowy akcent |
| Las | Mag | epicki | 8 | Szaty Leśnego Szlamu / Slime Sorcerer Robes | Kostur Szlamu / Slime Staff | galaretowy kapelusz z bąbelkami, kula szlamu z buźką |
| Las | Wojownik | legendarny | 10 | **Pancerz Strażnika Gaju / Grove Guardian Plate** (pilot) | Ostrze Serca Gaju / Heartwood Blade | złote drewno, poroże z liśćmi, szmaragdowe serce i runy |
| Las | Zwiadowca | legendarny | 10 | Strój Świetlistego Jelenia / Spirit Stag Garb | Łuk Świetlistego Jelenia / Spirit Stag Bow | biało-miętowy płaszcz z liści, złote poroże, łuk z poroża |
| Las | Mag | legendarny | 10 | Insygnia Złotego Żołędzia / Golden Acorn Regalia | Berło Złotego Żołędzia / Golden Acorn Scepter | kapelusz-żołądź, zielona szata ze złotymi liśćmi dębu |
| Dżungla | Wojownik | epicki | 28 | Strażnik Słońca / Sun Guardian | (jest) Ostrze Słońca | złoto, jadeit, pióra ary (projekt z notatki o Bagnie i Dżungli) |
| Dżungla | Zwiadowca | epicki | 28 | Złoty Jaguar / Golden Jaguar | (jest) Łuk Jaguara | jadeitowy kaptur jaguara, złoty pektorał |

Identyfikatory: `las_epik_troll`, `las_epik_wilk`, `las_epik_szlam`, `las_legenda_straznik`, `las_legenda_jelen`, `las_legenda_zoladz`, `dzungla_straznik_slonca`, `dzungla_zloty_jaguar`. Przedrostek `las_` trzyma sety Lasu poza automatycznym katalogiem `zbroje_gladkie_sklep.py` (ten bierze tylko `bagno_` i `dzungla_`), dopóki kuźnia nie dostanie stopnia Lasu.

Poziom Dżungli 28 jak epickie bronie „Jaguar” i „Słońce” (D-285: poziom zbroi jak setu broni). Obecny generator katalogu daje epickim zbrojom Dżungli 26 (początek krainy + 5), jeśli nie znajdzie broni o tej samej nazwie setu — przy serii nazwać set tak jak set broni albo wpisać poziom.

## Statystyki (reguła katalogów)
- Zbroja: statystyki części stopnia Lasu (`sklep_przedmioty.json`) × 1,15 dla epickiej i × 1,25 dla legendy, cena × 1,5 i × 2,3 (zaokrąglona do 50) — jak w Bagnie i Dżungli (`zbroje_gladkie_sklep.py`). Zaokrąglenie od połowy w górę, żeby legenda Lasu nie miała tych samych liczb co zwykły set (2 × 1,25 = 2,5 → 3).
- Broń: wyżej niż najlepsza broń Lasu tej klasy (Rare „Giermek”, Lv 10: DMG 15, STR 2, 650) i niżej niż legenda Bagna (Lv 20: DMG 35, STR 5, 1900). Wojownik: epicka Lv 8 — DMG 15, STR 2, cena 600; legenda Lv 10 — DMG 20, STR 3, cena 850 (przyrost na poziom jak w Bagnie: DMG 5, STR 1). Zwiadowca i Mag tą samą proporcją przy serii.

**Pilot — Strażnik Gaju (legenda, Lv 10):**

| Część | PL / EN | Statystyki | Cena |
|---|---|---|---|
| hełm | Hełm Strażnika Gaju / Grove Guardian Helm | ARM 3, CON 3 | 450 |
| klata | Pancerz Strażnika Gaju / Grove Guardian Plate | ARM 5 | 800 |
| rękawice | Rękawice Strażnika Gaju / Grove Guardian Gauntlets | STR 4 | 250 |
| pas | Pas Strażnika Gaju / Grove Guardian Belt | CON 3 | 250 |
| buty | Buty Strażnika Gaju / Grove Guardian Boots | DEX 4 | 250 |
| broń | Ostrze Serca Gaju / Heartwood Blade | DMG 20, STR 3 | 850 |

## Ikony
Cztery arkusze w stylu Glossy Ink, ikony pod model kota (twarz odsłonięta, miejsce na uszy, rękawice na łapę, buty do kolana). Opis promptów, seedy i które rzędy brać: `assets/refs/przedmioty_las/CZYTAJ.md`. Koszt: 8 kredytów (4 × 2).

## Pilot 3D (16.12.2026)
- Metoda gładka ze skilla `modele-z-ikon`: zbroja `swiat/postacie/zbroje_gladkie_las_legendy.py`, miecz `swiat/postacie/bronie_gladkie_las_legendy.py` (nie zmienia modułów legend Bagna i Dżungli, tylko dopisuje się do ich list).
- Świeci zieleń szmaragdu `5CFFA8`: runa na czole, serce na piersi, szmaragdy na kłykciach, żołądź przy pasie, szmaragdy jelca i głowicy; efekty legendy: puls i aura (zbroja), smuga, aura i krytyk (miecz).
- Plansza i wyniki kontroli: raport w panelu. Katalog pilota w osobnych plikach (`swiat/postacie/zbroje_gladkie_las_sklep.json`, `swiat/postacie/bronie_las_legendy_sklep.json`), w puli kuźni Lasu jako Legendary (od 16.12, po zmianach D-285).
- W Studio (bez publikacji): zbroja w `ReplicatedStorage/ZbrojeKota`, miecz w `ReplicatedStorage/BronieKlas`, ikony w `Shared.IkonyPrzedmiotow`. Do zrobienia przy serii: kafelki zestawów w oknie Index (`ZbrojeGladkieIndeks`).
- **Zbroja w wersji 2 (16.12):** przebudowana po ocenie, że odstaje od legend Bagna i Dżungli — złoty hełm z grzebieniem, płytową szyją i dużymi liśćmi, żebra kory i mech na klacie, mankiety z mchu i szmaragdy na rękawicach, pas ze splecionych korzeni z dużym żołędziem, buty z żebrami i liśćmi. Plansza przed/po: `swiat/postacie/wynik/zbroje_gladkie/las_legenda_straznik_przed_po.jpg`. Miecz bez zmian.

## Do decyzji
- Akceptacja pilota (wygląd, nazwy, liczby) — potem reszta serii: 2 legendy i 3 sety epickie Lasu, 2 epickie zbroje Dżungli.
