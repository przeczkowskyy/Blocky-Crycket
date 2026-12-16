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
| Las | Wojownik | epicki | 8 | **Zbroja Leśnego Trolla / Forest Troll Armor** (3D 16.12) | Kamienny Tasak Trolla / Troll Stone Cleaver | czaszka trolla z kłami, kamienne płyty na futrze; fioletowy akcent |
| Las | Zwiadowca | epicki | 8 | **Strój Cierniowego Wilka / Thorn Wolf Garb** (3D 16.12) | Cierniowy Łuk / Thornbow | kaptur z wilczym łbem, ciernie, futro; fioletowy akcent |
| Las | Mag | epicki | 8 | **Szaty Leśnego Szlamu / Slime Sorcerer Robes** (3D 16.12) | Kostur Szlamu / Slime Staff | galaretowy kapelusz z bąbelkami, kula szlamu z buźką |
| Las | Wojownik | legendarny | 10 | **Pancerz Strażnika Gaju / Grove Guardian Plate** (pilot) | Ostrze Serca Gaju / Heartwood Blade | złote drewno, poroże z liśćmi, szmaragdowe serce i runy |
| Las | Zwiadowca | legendarny | 10 | **Strój Świetlistego Jelenia / Spirit Stag Garb** (3D 16.12) | Łuk Świetlistego Jelenia / Spirit Stag Bow | biało-miętowy płaszcz z liści, złote poroże, łuk z poroża |
| Las | Mag | legendarny | 10 | **Insygnia Złotego Żołędzia / Golden Acorn Regalia** (3D 16.12; część tułowia: Szata Złotego Żołędzia) | Berło Złotego Żołędzia / Golden Acorn Scepter | kapelusz-żołądź, zielona szata ze złotymi liśćmi dębu |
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

**Legendy Zwiadowcy i Maga (Lv 10, ta sama reguła; broń: Rare Lasu tej klasy + DMG 5 i +1 cecha, cena × 850/650 do 50):**

| Część | Świetlisty Jeleń (Zwiadowca) | Statystyki | Cena | Złoty Żołądź (Mag) | Statystyki | Cena |
|---|---|---|---|---|---|---|
| hełm | Kaptur Świetlistego Jelenia / Spirit Stag Hood | ARM 3, DEX 4 | 450 | Hełm Złotego Żołędzia / Golden Acorn Helm | CON 3, INT 4 | 700 |
| tułów | Strój Świetlistego Jelenia / Spirit Stag Garb | ARM 5 | 800 | Szata Złotego Żołędzia / Golden Acorn Robe | ARM 6, CON 3 | 900 |
| rękawice | Rękawice Świetlistego Jelenia / Spirit Stag Gloves | STR 4 | 250 | Rękawice Złotego Żołędzia / Golden Acorn Gloves | INT 4 | 250 |
| pas | Pas Świetlistego Jelenia / Spirit Stag Belt | CON 3 | 250 | Pas Złotego Żołędzia / Golden Acorn Belt | CON 3, STR 3 | 450 |
| buty | Buty Świetlistego Jelenia / Spirit Stag Boots | DEX 4 | 250 | Buty Złotego Żołędzia / Golden Acorn Boots | DEX 4 | 250 |
| broń | Łuk Świetlistego Jelenia / Spirit Stag Bow | DMG 20, LUCK 3 | 700 | Berło Złotego Żołędzia / Golden Acorn Scepter | DMG 20, INT 4 | 950 |

Mag nie ma w stopniu Lasu rękawic i butów — jak w katalogu Bagna i Dżungli liczone jak u klas zbrojnych (rękawice z Inteligencją zamiast Siły).

## Ikony
Cztery arkusze w stylu Glossy Ink, ikony pod model kota (twarz odsłonięta, miejsce na uszy, rękawice na łapę, buty do kolana). Opis promptów, seedy i które rzędy brać: `assets/refs/przedmioty_las/CZYTAJ.md`. Koszt: 8 kredytów (4 × 2).

## Pilot 3D (16.12.2026)
- Metoda gładka ze skilla `modele-z-ikon`: zbroja `swiat/postacie/zbroje_gladkie_las_legendy.py`, miecz `swiat/postacie/bronie_gladkie_las_legendy.py` (nie zmienia modułów legend Bagna i Dżungli, tylko dopisuje się do ich list).
- Świeci zieleń szmaragdu `5CFFA8`: runa na czole, serce na piersi, szmaragdy na kłykciach, żołądź przy pasie, szmaragdy jelca i głowicy; efekty legendy: puls i aura (zbroja), smuga, aura i krytyk (miecz).
- Plansza i wyniki kontroli: raport w panelu. Katalog pilota w osobnych plikach (`swiat/postacie/zbroje_gladkie_las_sklep.json`, `swiat/postacie/bronie_las_legendy_sklep.json`), w puli kuźni Lasu jako Legendary (od 16.12, po zmianach D-285).
- W Studio (bez publikacji): zbroja w `ReplicatedStorage/ZbrojeKota`, miecz w `ReplicatedStorage/BronieKlas`, ikony w `Shared.IkonyPrzedmiotow`. Kafelki w oknie Index i premia za komplet — od 16.12 razem z całą serią Lasu (sekcja „Legendy Lasu w 3D”).
- **Zbroja w wersji 2 (16.12):** przebudowana po ocenie, że odstaje od legend Bagna i Dżungli — złoty hełm z grzebieniem, płytową szyją i dużymi liśćmi, żebra kory i mech na klacie, mankiety z mchu i szmaragdy na rękawicach, pas ze splecionych korzeni z dużym żołędziem, buty z żebrami i liśćmi. Plansza przed/po: `swiat/postacie/wynik/zbroje_gladkie/las_legenda_straznik_przed_po.jpg`. Miecz bez zmian.

## Epickie zbroje Dżungli w 3D (16.12.2026)
Dwa brakujące epickie sety Dżungli — teraz każda klasa ma w Dżungli jeden epicki set (Mag: Kapłan Słońca, był wcześniej). Zbroje gładkie z arkusza `assets/refs/przedmioty_las/dzungla_epickie_wz.jpg` w `swiat/postacie/zbroje_gladkie_dzungla.py`, jak pozostałe epickie (bez efektów i części świecących — efekty mają legendy i Unique).

| Część | Strażnik Słońca / Sun Guardian (Wojownik) | Statystyki | Cena | Złoty Jaguar / Golden Jaguar (Zwiadowca) | Statystyki | Cena |
|---|---|---|---|---|---|---|
| hełm | Hełm Strażnika Słońca / Sun Guardian Helm | ARM 7, CON 7 | 1100 | Kaptur Złotego Jaguara / Golden Jaguar Hood | ARM 7, DEX 10 | 1100 |
| tułów | Kirys Strażnika Słońca / Sun Guardian Cuirass | ARM 14 | 1900 | Kamizelka Złotego Jaguara / Golden Jaguar Vest | ARM 14 | 1900 |
| rękawice | Rękawice Strażnika Słońca / Sun Guardian Gloves | STR 10 | 600 | Rękawice Złotego Jaguara / Golden Jaguar Gloves | STR 10 | 600 |
| pas | Szarfa z Krążkiem Jadeitu / Jade Disc Sash | CON 7 | 600 | Pas z Głową Jaguara / Jaguar Head Belt | CON 7 | 600 |
| buty | Buty Strażnika Słońca / Sun Guardian Boots | DEX 10 | 600 | Buty Złotego Jaguara / Golden Jaguar Boots | DEX 10 | 600 |
| premia za komplet | +10% Strength, +6% Constitution | | | +10% Dexterity, +6% Luck | | |

- Poziom 28 jak bronie setów „Słońce” (Ostrze Słonecznego Kamienia) i „Jaguar” (Łuk Jaguara): generator katalogu bierze teraz poziom także z pola `bron` zestawu, gdy nazwa zbroi różni się od nazwy setu broni (`zbroje_gladkie_sklep.py`). Statystyki i ceny z reguły katalogu (stopień Dżungli × 1,15, cena × 1,5).
- Strażnik Słońca: złoty hełm z osłonami policzków i kocimi uszami, opaska z owalnym jadeitem, wielki wachlarz piór ary (niebieskie, pomarańczowe, czerwone); złoty kirys z tarczą słońca, jadeitowe brzegi naramienników, zielony meander u dołu; złote rękawice z pierścieniami; szarfa z terakoty z węzłem i jadeitowym krążkiem; złote buty z owalnymi jadeitami.
- Złoty Jaguar: jadeitowy kaptur-głowa jaguara w ciemne cętki (pysk z kłami na czole, twarz odsłonięta), złota opaska z ozdobą i piórami; miętowa kamizelka ze złotym pektorałem i wisiorem, złote naramienniki w cętki; oliwkowe rękawice z jadeitowym mankietem z ćwiekami; skórzany pas z ćwiekami i złotą głową jaguara; złote buty w cętki z jadeitowym mankietem.
- Kontrola 7 ras: pokrycie z zapasem, spoczynek czysto. Plansze: `swiat/postacie/wynik/zbroje_gladkie/dzungla_straznik_slonca_plansza.jpg`, `swiat/postacie/wynik/zbroje_gladkie/dzungla_zloty_jaguar_plansza.jpg`.
- W Studio (bez publikacji): 10 modeli i 10 ikon w Roblox (Approved), wzory w `ReplicatedStorage/ZbrojeKota`, ikony w `Shared.IkonyPrzedmiotow`, kafelki w oknie Index (`ZbrojeGladkieIndeks`), premie setów (`PremieSetow`, oba sety dopisane na końcu rotacji drugiej statystyki — premie innych setów bez zmian), pula kuźni Dżungli (`DaneKuzni`, testy 23/23). Próba Play zbroi: oba zestawy na kocie w świecie (5 części, 11 siatek), walka i konsola bez błędów.

## Epickie sety Lasu w 3D (16.12.2026)
Trzy epickie sety Lasu (Lv 8) — każda klasa ma w Lesie jeden epicki set: zbroja z 5 części i broń klasy, z arkusza `assets/refs/przedmioty_las/las_epickie.jpg` metodą pilota (skill `modele-z-ikon`). Zbroje: `swiat/postacie/zbroje_gladkie_las_epickie.py`, bronie: `swiat/postacie/bronie_gladkie_las_epickie.py` (dopisują się do list legend, modułów legend nie zmieniają).

| Część | Leśny Troll (Wojownik) | Cierniowy Wilk (Zwiadowca) | Leśny Szlam (Mag) |
|---|---|---|---|
| hełm | Czaszka Leśnego Trolla / Forest Troll Skull — ARM 2, CON 2 — 300 | Kaptur Cierniowego Wilka / Thorn Wolf Hood — ARM 2, DEX 3 — 300 | Kapelusz Leśnego Szlamu / Slime Sorcerer Hat — CON 2, INT 3 — 450 |
| tułów | Zbroja Leśnego Trolla / Forest Troll Armor — ARM 5 — 500 | Strój Cierniowego Wilka / Thorn Wolf Garb — ARM 5 — 500 | Szaty Leśnego Szlamu / Slime Sorcerer Robes — ARM 6, CON 2 — 600 |
| rękawice | Rękawice Leśnego Trolla / Forest Troll Gloves — STR 3 — 150 | Łapy Cierniowego Wilka / Thorn Wolf Paws — STR 3 — 150 | Rękawice Leśnego Szlamu / Slime Sorcerer Mittens — INT 3 — 150 |
| pas | Pas Leśnego Trolla / Forest Troll Belt — CON 2 — 150 | Pas Cierniowego Wilka / Thorn Wolf Belt — CON 2 — 150 | Szarfa Leśnego Szlamu / Slime Sorcerer Sash — CON 2, STR 2 — 300 |
| buty | Buty Leśnego Trolla / Forest Troll Boots — DEX 3 — 150 | Buty Cierniowego Wilka / Thorn Wolf Boots — DEX 3 — 150 | Buty Leśnego Szlamu / Slime Sorcerer Boots — DEX 3 — 150 |
| broń | Kamienny Tasak Trolla / Troll Stone Cleaver — DMG 15, STR 2 — 600 | Cierniowy Łuk / Thornbow — DMG 15, LUCK 2 — 500 | Kostur Szlamu / Slime Staff — DMG 15, INT 3 — 650 |

- Liczby z reguły katalogu (stopień Lasu × 1,15, cena × 1,5); broń jak Rare klasy w Lesie, cena × 600/650 (do 50). Rękawice i buty Maga liczone jak u klas zbrojnych (w stopniu Lasu Mag ich nie ma) — ta sama poprawka w `sety_las_sklep.py` co przy legendach.
- Efekty skromniejsze niż u legend: mały świecący ametyst `C27BFF` (puls) na hełmie, klacie i pasie, pył przy butach, rękawice bez efektów; bronie — puls i smuga (tasak, łuk), puls i aura (kostur); w grze atrybut `Rzadkosc = epic`.
- Leśny Troll: hełm-czaszka z rogami, kępkami mchu i ametystem w oprawie, futrzane klapy; klata z futra z kamiennymi płytami, rysami i skrzyżowanymi pasami; rękawice z kamiennymi kłykciami; pas z liny z zębem i ametystem; buty z futrzanym mankietem, fioletowym sznurowaniem i kamiennym czubkiem. Tasak z kamiennego ostrza z otworem, fioletowym owinięciem i ametystami w jelcu i głowicy.
- Cierniowy Wilk: kaptur z wilczym łbem (kły, świecące oczy, ciernie), szare futro w kępkach z fioletowym zygzakiem, kolczasty naramiennik; łapy z fioletowymi owijkami i pazurami; pas z kłem i ametystem; futrzane buty z kolcami. Łuk z cierniowej gałęzi z liśćmi i zielonym owinięciem, fioletowa cięciwa (Beamy, napina się w ataku).
- Leśny Szlam: galaretowy kapelusz z krzywym czubkiem, kroplami i bąbelkami; fioletowa szata ze złotymi brzegami, oblana szlamem z przodu i z tyłu; rękawice-łapki z bąbelkami; szarfa z węzłem i miksturą (świecący płyn); buty ze szlamu z fioletowymi zawijasami. Kostur z kulą szlamu z buźką, kroplami i świecącą spiralą.
- Kontrola 7 ras: pokrycie z zapasem (+0,03, Szlam +0,07), spoczynek czysto, w ruchu do 0,23 studa (hełm i przedramię w skoku — jak u wszystkich hełmów). Chwyt w klipach klasy (odstęp od ciała chód / spoczynek / atak): tasak +0,19 / +0,12 / +0,09 (własne pochylenie), łuk +0,07 / +0,05 / +0,02, kostur +0,28 / +0,27 / +0,23.
- Plansze: zbiorcza `swiat/postacie/wynik/zbroje_gladkie/_zbiorcza_las_epickie.jpg`, sety `swiat/postacie/wynik/zbroje_gladkie/las_epik_troll_plansza.jpg` (też `las_epik_wilk_plansza.jpg`, `las_epik_szlam_plansza.jpg`), bronie `swiat/postacie/wynik/bronie_gladkie/las_epik_troll_plansza.jpg` (też `wilk`, `szlam`). Raport w panelu r-20261216-152751-4204.

**Stan implementacji (16.12, w Studio, gra niewydana):**
- [x] 15 modeli zbroi, 3 bronie i 18 ikon w Roblox (Approved); wzory w `ReplicatedStorage/ZbrojeKota` i `ReplicatedStorage/BronieKlas`
- [x] ikony w `Shared.IkonyPrzedmiotow`, statystyki w `IndeksPrzedmioty`, katalogi `zbroje_gladkie_las_sklep.json` i `bronie_las_legendy_sklep.json`
- [x] pula kuźni Lasu (`DaneKuzni`, testy 23/23)
- [x] próba Play: 3 zestawy na kocie w świecie (5 części, 14 / 14 / 17 siatek), walka i konsola bez błędów
- [x] kafelki zestawów w oknie Index (`ZbrojeGladkieIndeks`) i premie za komplet (`PremieSetow`) — razem dla wszystkich setów Lasu (16.12, sekcja „Legendy Lasu w 3D”)

## Legendy Lasu w 3D (16.12.2026)
Po „tak lec” Karola dwie pozostałe legendy Lasu (Lv 10) metodą pilota, z arkuszy `assets/refs/przedmioty_las/las_legendy_a.jpg` i `las_legendy_b.jpg`: zbroje w `swiat/postacie/zbroje_gladkie_las_legendy.py`, bronie w `swiat/postacie/bronie_gladkie_las_legendy.py`. Liczby w tabeli „Legendy Zwiadowcy i Maga” wyżej.
- **Świetlisty Jeleń (Zwiadowca):** kremowy kaptur ze złotym porożem i kocimi uszami; strój z dwuwarstwowym płaszczem miętowych liści z przodu i z tyłu, złota zapinka-liść z kamieniem, pas z klamrą; rękawice kremowe z wysokim brązowym mankietem i złotymi liśćmi; pas z dzwonkiem i piórem; buty z płatkami i złotymi zawijasami. Świeci mięta `8CFFD9`. **Łuk Świetlistego Jelenia:** łęczysko z poroża z czterema odnogami, złote końce i pierścienie, miętowa owijka, cięciwa jako Beamy, trzy krążące duchowe liście (orbita, smuga, aura).
- **Złoty Żołądź (Mag):** hełm-żołądź ze złotą kopułą, wieńcem dębowych liści, rondem i ogonkiem, zielone osłony policzków; zielona szata ze złotymi liśćmi dębu i zapinką-żołędziem; rękawice z zielonym mankietem i złotymi pierścieniami; zielony pas ze złotą szarfą i wiszącym świecącym żołędziem; buty ze złotymi ząbkami i żołędziem na czubku. Świeci złoto `FFC63A`. **Berło Złotego Żołędzia:** drewniany kostur z pędem, świecący złoty żołądź w kielichu i sześć liści dębu, trzy krążące złote iskry (orbita, puls, aura).
- **Strażnik Gaju — rękawice i buty v3** (obietnica dla Karola): drewniana rękawica z kory z rowkami, płytami na kłykciach, grubym pierścieniem mchu, szmaragdami na kłykciach i mankiecie; wysokie buty z kory z żebrami, krawędzią z kory, mchem i 12 zwisającymi liśćmi. Reszta zbroi i miecz bez zmian. Plansza przed/po: `swiat/postacie/wynik/zbroje_gladkie/las_legenda_straznik_rekawice_buty_przed_po.jpg`.
- Kontrola 7 ras: pokrycie z zapasem (Jeleń +0,02, Żołądź +0,03, Strażnik +0,03), spoczynek czysto, w ruchu do 0,23 studa (hełm i przedramię w skoku — jak u wszystkich hełmów). Chwyt w klipach klasy: łuk +0,05 / +0,06 / 0,00 (spoczynek / chód / atak), berło 0,00 / +0,03 / −0,01 (muska małą czapkę głowy).
- Plansze: zbiorcza `swiat/postacie/wynik/zbroje_gladkie/las_legendy_plansza_zbiorcza.jpg`, zbroje `swiat/postacie/wynik/zbroje_gladkie/las_legenda_jelen_plansza.jpg` (też `las_legenda_zoladz_plansza.jpg`, `las_legenda_straznik_plansza.jpg`), bronie `swiat/postacie/wynik/bronie_gladkie/las_legenda_jelen_plansza.jpg` (też `las_legenda_zoladz_plansza.jpg`).

**Cała seria Lasu w oknie Index i z premią za komplet (16.12):** kafelki 6 setów Lasu (3 epickie, 3 legendy) w zakładce FOREST okna Index — `zbroje_gladkie_sklep.py` czyta teraz też katalog Lasu (`zestawy_lasu()`, katalogi zbroi nie są przepisywane). Premie za komplet w `premie_setow.py` (sety Lasu na końcu rotacji drugiej statystyki, premie innych setów bez zmian): epickie +10% głównej i +6% drugiej, legendy +15% i +10% — tak samo jak epickie i legendy innych krain, więc legenda Lasu jest słabsza od legendy Bagna tylko przez niższe statystyki części.

| Set | Premia za komplet |
|---|---|
| Leśny Troll (Wojownik) | +10% Strength, +6% Luck |
| Cierniowy Wilk (Zwiadowca) | +10% Dexterity, +6% Constitution |
| Leśny Szlam (Mag) | +10% Intelligence, +6% Luck |
| Strażnik Gaju (Wojownik) | +15% Strength, +10% Dexterity |
| Świetlisty Jeleń (Zwiadowca) | +15% Dexterity, +10% Strength |
| Złoty Żołądź (Mag) | +15% Intelligence, +10% Dexterity |

**Bronie setów Lasu na kocie:** przymierzalnia (`swiat/stroje_proba/dane.py`) i tabela rodzajów broni walki (`swiat/test_walki2/zbuduj.py`) czytają teraz katalog `bronie_las_legendy_sklep.json` — wcześniej kot w świecie i w walce trzymał broń startową zamiast broni setu Lasu (dotyczyło też pilota i epików), a łuk i miecz grały ruch procy i młota.

**Stan implementacji (16.12, w Studio, gra niewydana):**
- [x] 10 modeli zbroi, 2 bronie i 12 ikon w Roblox (Approved); nowe wersje rękawic i butów Strażnika; wzory w `ReplicatedStorage/ZbrojeKota` i `ReplicatedStorage/BronieKlas`
- [x] ikony w `Shared.IkonyPrzedmiotow`, statystyki w `IndeksPrzedmioty`, katalogi Lasu, pula kuźni Lasu (`DaneKuzni`, testy 23/23)
- [x] kafelki 6 setów Lasu w oknie Index (`ZbrojeGladkieIndeks`) i premie za komplet (`PremieSetow`)
- [x] próba Play zbroi: 3 legendy na kocie w świecie (5 części, 16 / 18 / 23 siatki), walka i konsola bez błędów
- [x] próba Play broni: miecz, łuk i berło w łapie kota w walce, właściwy rodzaj ruchu (cięcie, strzał z łuku, czar kostura), konsola bez błędów
- [ ] kowal nie zna przedmiotów Lasu (jak Unique) — broń i zbroja przychodzą tylko z kuźni

## Do decyzji
- Pilot przyjęty 16.12 („tak lec” Karola); cała seria 8 setów w grze (w Studio, gra niewydana) — wygląd do oceny w grze, liczby robocze (statystyki, ceny, premie za komplet).
