---
status: propozycja
tags: [gra, walka, zestawienie]
źródło: "wygenerowane 2026-12-02 przez tools/zestawienie_walki.py z danych silnika i pakietów krain"
---
# Walka — umiejętności, efekty i przeciwnicy (zestawienie)

> [!info] Co to jest
> Stan kodu, nie decyzja: spis tego, co dziś jest w silniku walki (`tools/walka/dane_walki.json` = `src/server/Walka/Dane.luau`) i w pakietach krain. Zbudowane na prośbę Pawła z 2.12.2026, żeby łatwo było coś zmienić, dodać albo usunąć. Liczby zmienia się w źródłach, potem tę notatkę generuje się od nowa: `python tools/zestawienie_walki.py`.

## Umiejętności aktywne (gracz)

Koszt many 100 = pasek many pełny (mana rośnie z ciosów i z otrzymanych obrażeń). Siła = cios × mnożnik × moc (Inteligencja).

| Klasa | Umiejętność | Na kogo | Mnożnik ciosu | Rodzaj | Efekty | Koszt many |
|---|---|---|---|---|---|---|
| Wojownik | Potężne cięcie (`ciecie`) | wróg | 2.06 | fizyczne | — | 100 |
| Wojownik | Kamienna skóra (`kamienna_skora`) | siebie | — | — | Kamienna skóra | 100 |
| Wojownik | Miażdżący cios (`miazdzacy_cios`) | wróg | 1.412 | fizyczne | Zdarty pancerz, Ogłuszenie (15%) | 100 |
| Zwiadowca | Skupienie (`skupienie`) | siebie | — | — | Skupienie | 100 |
| Zwiadowca | Uderzenie z góry (`uderzenie_z_gory`) | wróg | 1.527 | fizyczne | — | 100 |
| Zwiadowca | Zatruta strzała (`zatruta_strzala`) | wróg | 1.5 | fizyczne | Trucizna | 100 |
| Mag | Bariera (`bariera`) | siebie | — | — | Bariera | 100 |
| Mag | Kula ognia (`kula_ognia`) | wróg | 1.69 | magiczne | Podpalenie | 100 |
| Mag | Lodowy pocisk (`lodowy_pocisk`) | wróg | 1.356 | magiczne | Spowolnienie | 100 |

## Umiejętności pasywne (gracz)

| Klasa | Pasywka | Co robi | Modyfikatory |
|---|---|---|---|
| Wojownik | Bitewny rytm (`bitewny_rytm`) | szybsze ładowanie many | zysk_many +10%, mana_startowa +15 |
| Wojownik | Furia (`furia`) | mocniejsze zwykłe ciosy | cios_zwykly +11% |
| Wojownik | Kolos (`kolos`) | na całą walkę: więcej życia i obrażeń | zycie +4.0%, cios +2.0% |
| Wojownik | Mur tarczy (`mur_tarczy`) | większy blok i Pancerz | blok +4.2%, pancerz +16% |
| Wojownik | Rozdzieracz (`rozdzieracz`) | na starcie zdziera 12% Pancerza przeciwnika na całą walkę | pancerz_wroga -12% |
| Zwiadowca | Oko łowcy (`oko_lowcy`) | częstsze i mocniejsze krytyki | krytyk +0.7%, mnoznik_krytyka +2.5% |
| Zwiadowca | Przypływ adrenaliny (`przyplyw_adrenaliny`) | szybsze ładowanie many | zysk_many +10%, mana_startowa +15 |
| Zwiadowca | Seria (`seria`) | mocniejsze zwykłe ciosy | cios_zwykly +13% |
| Zwiadowca | Zwinność (`zwinnosc`) | więcej uniku | unik +7.1% |
| Mag | Kumulowanie trucizny (`kumulowanie_trucizny`) | więcej stosów i mocniejsza trucizna | stosy_trucizny +4, sila_trucizny +43% |
| Mag | Magiczny pocisk (`magiczny_pocisk`) | mocniejsze zwykłe ataki | cios_zwykly +12% |
| Mag | Przepływ many (`przeplyw_many`) | szybsze ładowanie many | zysk_many +10%, mana_startowa +15 |
| Mag | Skupiona magia (`skupiona_magia`) | mocniejsze umiejętności | moc +2.5% |
|  | Wskrzeszenie (`wskrzeszenie`) ★ | legendarna (propozycja D-094): raz na walkę śmiertelna strata życia kończy się powrotem z 25% maks. życia | — |

## Pasywki broni

| Klasa | Broń | Co robi | Modyfikatory |
|---|---|---|---|
| Mag | Ognista różdżka (`ognista_rozdzka`) | podpalenie trwa o 2 tury dłużej | trwanie_podpalenia +2 |
| Mag | Ciężka różdżka (`ciezka_rozdzka`) | mocny zwykły atak, wolniejsza mana | cios_zwykly +16%, zysk_many -30% |
| Mag | Jadowity kostur (`jadowity_kostur`) | częstsza i mocniejsza trucizna z zaklęcia, słabszy zwykły atak | szansa_zaklecia +28%, sila_trucizny +28%, cios_zwykly -10% |
| Mag | Kostur many (`kostur_many`) | szybsza mana, słabszy zwykły atak | zysk_many +25%, cios_zwykly -10% |
| Wojownik | Topór rzeźnika (`topor_rzeznika`) | mocny zwykły cios, wolniejsza mana | cios_zwykly +15%, zysk_many -30% |
| Wojownik | Miecz runiczny (`miecz_runiczny`) | szybsza mana, słabszy zwykły cios | zysk_many +25%, cios_zwykly -10% |
| Zwiadowca | Łuk wiatru (`luk_wiatru`) | więcej uniku, słabszy zwykły cios | unik +5.1%, cios_zwykly -8.0% |
| Zwiadowca | Łuk myśliwego (`luk_mysliwego`) | mocny zwykły strzał, wolniejsza mana | cios_zwykly +18%, zysk_many -30% |
| Zwiadowca | Łuk runiczny (`luk_runiczny`) | szybsza mana, słabszy zwykły strzał | zysk_many +25%, cios_zwykly -10% |

## Efekty w walce

Trwają N tur nosiciela (na końcu jego tury tracą 1).

| Efekt | Rodzaj | Działanie |
|---|---|---|
| Trucizna (`trucizna`) | fizyczne | obrażenia co turę: 12% ciosu atakującego, do 5 stosów, 4 tur |
| Podpalenie (`podpalenie`) | magiczne | obrażenia co turę: 5.3% maks. życia celu, najwyżej 60% ciosu, 2 tur |
| Krwawienie (`krwawienie`) | fizyczne | obrażenia co turę: 25% trafienia, 3 tur |
| Spowolnienie (`spowolnienie`) | — | wartość 0.56, kara many 0.5, spowolnienie, 2 tur |
| Ogłuszenie (`ogluszenie`) | — | ogluszenie, 1 tur |
| Zdarty pancerz (`zdarcie_pancerza`) | — | wartość 0.5, zdarcie, 3 tur |
| Kamienna skóra (`kamienna_skora`) | — | wartość 0.42, oslona, 3 tur |
| Bariera (`bariera`) | — | wartość 0.36, oslona, 3 tur |
| Skupienie (`skupienie`) | — | wartość 0.46, wzmocnienie, 3 tur |

## Zaklęcia broni (silnik)

Silnik zna dziś tyle zaklęć; szansa zadziałania jest stała (nie zależy jeszcze od rzadkości zaklęcia z enchantera).

| Zaklęcie | Efekt | Szansa przy ciosie |
|---|---|---|
| Zaklęcie trucizny (`trucizna`) | Trucizna | 30% |
| Zaklęcie ognia (`podpalenie`) | Podpalenie | 25% |

Enchanter projektuje szansę według rzadkości zaklęcia: common 15%, rare 25%, epic 35%, legendary 50% — w silniku to jeszcze nie działa (README kuźni, „Zaklęcie w walce”).

## Przeciwnicy krain

Łup: wygrana daje składnik gatunku do kuźni (przegrana nic). Umiejętność potwora to atak jak cios gracza: można go uniknąć i zablokować.

### Las

| Przeciwnik | Ranga | Charakter | Umiejętności | Premie | Łup (kuźnia) |
|---|---|---|---|---|---|
| Leśny Slime (`lesny_slime`) | zwykły | dużo życia, słabe ciosy; kwaśny plusk zdziera pancerz | Kwaśny plusk (×1.2, Zdarty pancerz) | zycie -35%, cios +40%, pancerz -15%, odpornosc -90% | Kula slime'a × 1 (+1 z szansą 50%) |
| Cierniowy Wilk (`cierniowy_wilk`) | zwykły | zwinny: często unika, gryzie mocno przy krytyku, rani do krwi | Rozszarpanie (×1.4, Krwawienie) | pancerz -15%, odpornosc -20%, zycie -50%, cios +5.5% | Kieł wilka × 1 (+1 z szansą 50%) |
| Muchomornik (`muchomornik`) | zwykły | mały szaman lasu: bije laską, a chmura zarodników truje magią | Chmura zarodników (×1.0, Trucizna) | pancerz -5.0%, odpornosc -65%, zycie -28%, cios +8.5% | Grzybek muchomornika × 1 (+1 z szansą 50%) |
| Leśny Troll (`lesny_troll`) | rzadki | rzadki, ciężki: gruba skóra, potężne ciosy, ogłusza | Ogłuszające uderzenie (×1.66, Ogłuszenie (60%)) | zycie +6.4%, pancerz -5.0%, odpornosc +60%, cios +29% | Mech trolla × 2 |
| Strażnik Gaju (`straznik_lasu`) | Strażnik | strażnik biomu: najwięcej życia, magiczne korzenie unieruchamiają | Uścisk korzeni (×1.4, Ogłuszenie) | zycie +53%, pancerz +5.0%, odpornosc -30%, cios +11% | Serce gaju × 3 |

### Bagno

| Przeciwnik | Ranga | Charakter | Umiejętności | Premie | Łup (kuźnia) |
|---|---|---|---|---|---|
| Rechotek (`rechotek`) | zwykły | skacze susami: często unika, a z góry spada całym ciałem z dużą szansą na krytyk | Uderzenie z góry (×1.527) | unik +6.0% | Pęcherz rechotka × 1 (+1 z szansą 50%) |
| Bulgotnik (`bulgotnik`) | zwykły | błotny szaman: osłania się bańką gazu, a chmurą trującego oparu przeciąga walkę | Bariera (×—, Bariera); Chmura zarodników (×1.0, Trucizna) | odpornosc -35%, zycie -27% | Zarodnik bulgotnika × 1 (+1 z szansą 50%) |
| Kłodokłap (`klodoklap`) | zwykły | żywa kłoda: gruby Pancerz, blokuje korą, nie unika; miażdżące kłapnięcie zdziera pancerz | Miażdżący cios (×1.412, Zdarty pancerz, Ogłuszenie (15%)) | zycie -14%, cios -2.0%, pancerz +20%, unik -50% | Kora kłodokłapa × 1 (+1 z szansą 50%) |
| Ropucha z Chatką (`ropucha_z_chatka`) | rzadki | rzadka, stara ropucha z chatką na grzbiecie: dym z komina truje, ciężki sus rani fizycznie | Chmura zarodników (×1.0, Trucizna); Uderzenie z góry (×1.527) | zycie -5.0%, cios -8.0%, odpornosc +20% | Komin ropuchy × 2 |
| Strażnik Topieli (`straznik_topieli`) | Strażnik | strażnik Bagna: olbrzym z błota i korzeni, uderza w taflę i ogłusza, odporny na magię | Ogłuszające uderzenie (×1.66, Ogłuszenie (60%)) | odpornosc +30%, zysk_many +25%, zycie +36% | Perła topieli × 3 |

### Dżungla

| Przeciwnik | Ranga | Charakter | Umiejętności | Premie | Łup (kuźnia) |
|---|---|---|---|---|---|
| Zwijogon (`zwijogon`) | zwykły | kameleon z liści: wtapia się w gąszcz i najczęściej ze wszystkich unika, pazurami rani do krwi | Skupienie (×—, Skupienie); Rozszarpanie (×1.4, Krwawienie) | unik +6.0%, zycie -48% | Liść zwijogona × 1 (+1 z szansą 50%) |
| Gębokwiat (`gebokwiat`) | zwykły | kwiat z paszczą: pluje usypiającym pyłkiem, który spowalnia; kruchy, ale trudno go trafić | Lodowy pocisk (×1.356, Spowolnienie) | odpornosc -30%, zycie -36%, unik +4.0% | Pyłek gębokwiatu × 1 (+1 z szansą 50%) |
| Kokosowy Siłacz (`kokosowy_silacz`) | zwykły | krępa małpa-siłacz: kokosami bije mocno i z góry, nie blokuje, za to rzadko daje się trafić z boku | Potężne cięcie (×2.06) | zycie -22%, cios -2.0% | Łupina kokosa × 1 (+1 z szansą 50%) |
| Pancernik Ruin (`pancernik_ruin`) | rzadki | rzadki pancernik obrośnięty płytami ruin: zwija się w kamienną kulę i przeczekuje ciosy | Kamienna skóra (×—, Kamienna skóra) | zycie +40%, cios +15%, pancerz +30% | Płyta pancernika × 2 |
| Wąż Stu Lian (`waz_stu_lian`) | Strażnik | strażnik Dżungli: ogromny wąż z lian, pluje jadem i kąsa do krwi, wije się poza zasięgiem ciosów | Zatruta strzała (×1.5, Trucizna); Rozszarpanie (×1.4, Krwawienie) | unik +5.0%, zysk_many +25%, zycie +10% | Łuska węża × 3 |

## Umiejętności potworów (silnik)

| Umiejętność | Na kogo | Mnożnik | Rodzaj | Efekty |
|---|---|---|---|---|
| Kwaśny plusk (`kwasny_plusk`) | wróg | 1.2 | magiczne | Zdarty pancerz |
| Rozszarpanie (`rozszarpanie`) | wróg | 1.4 | fizyczne | Krwawienie |
| Chmura zarodników (`chmura_zarodnikow`) | wróg | 1.0 | magiczne | Trucizna |
| Ogłuszające uderzenie (`ogluszajace_uderzenie`) | wróg | 1.66 | fizyczne | Ogłuszenie (60%) |
| Uścisk korzeni (`uscisk_korzeni`) | wróg | 1.4 | magiczne | Ogłuszenie |

## Powiązane

- [[Kuźnia i enchanter — dane i balans (propozycja)]] · [[Rejestr decyzji]] · [[Pytania otwarte]]
