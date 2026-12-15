---
status: propozycja
tags: [pety, grafika, referencje]
zrodlo: Paweł, 2026-11-25
---
# Pety leśnego jajka — arkusze obrotów (propozycja)

Paweł 25.11.2026 przygotował rysunki referencyjne pięciu petów z leśnego jajka (próba petów Karola, `swiat/pety_proba`). Każdy arkusz pokazuje jednego peta z kilku stron w stylu [[Instrukcja promptów — Glossy Ink|Glossy Ink]]. Według nich agent Karola ma przebudować modele petów.

## Pliki
Folder `assets/refs/pety_las/`:

| Pet | Rzadkość | Plik | Widoki na arkuszu |
|---|---|---|---|
| Żołędziak | pospolity | `zoledziak_obroty.jpg` | przód, bok, tył, drugi bok |
| Mchowy Ślimak | zwykły | `mchowy_slimak_obroty.jpg` | **brak tyłu**: cztery widoki z buzią (boki i 3/4) |
| Liściolis | rzadki | `lisciolis_obroty.jpg` | przód, bok, tył, drugi bok |
| Świetlikówka | epicki | `swietlikowka_obroty.jpg` | **brak boku**: przód, 3/4, przód z zamkniętymi oczami, tył |
| Jelonek Gaju | legendarny | `jelonek_gaju_obroty.jpg` | przód, bok, tył, drugi bok |

## Jak z nich korzystać (dla agenta Karola)
- Przed przebudową modelu peta z leśnego jajka (`swiat/postacie/<pet>.py`, `przebuduj.py`) otwórz arkusz tego peta i dopasuj do niego sylwetkę, proporcje, kolory i szczegóły.
- Rysunek jest wzorem wyglądu, nie kanonem. Kości, klipy i rozmiar w studach zostają tak, jak wymaga gra (wyklucie, chodzenie za graczem, zagroda). Gdy rysunek się z nimi kłóci, wygrywa działająca gra, a różnicę zapisz w [[Pytania otwarte]] 104.
- Brakujące widoki (tył ślimaka, bok sówki) uzupełnij z pozostałych rysunków i z obecnego modelu.

## Co widać na rysunkach (różnice wobec dzisiejszych modeli do sprawdzenia)
- **Żołędziak:** czapka z daszkiem z przodu, rączki-patyczki z rozgałęzionymi palcami, liść przy ogonku.
- **Mchowy Ślimak:** kanciasta brązowa muszla z kwadratową spiralą, czapa mchu i czerwony grzybek; głowa w kształcie kostki.
- **Liściolis:** kanciasta głowa, uszy-liście, liściasty kołnierz, ogon z liściem, ciemne skarpetki.
- **Świetlikówka:** latarenka to lampion zawieszony na brzuszku (dziś świecący brzuszek), świetliki po bokach.
- **Jelonek Gaju:** kryształowe poroże w kwiatkach, wianek z zielonym klejnotem, złote kopytka, białe cętki na grzbiecie.

## Wersja Candy Sky (15.12.2026, propozycja, wdrożona w Studio)
Polecenie Pawła z 15.12. Wzorem są teraz ikony 2D z okien gry (`assets/processed/PetyIkony2D`), nie arkusze powyżej.

| Pet | Rzadkość | Charakter | Efekt |
|---|---|---|---|
| Acorny | Common | walczy z powietrzem drewnianym mieczem | brak |
| Mossy Snail | Uncommon | buksuje kołem i rusza z piskiem | brak |
| Leaf Fox | Rare | siedzi, biega na czterech łapach, goni własny ogon | brak |
| Glow Owl | Epic | popis „Firefly Glow”: rozkłada skrzydła, kapelusz podskakuje | świetliki ze smugami, latarenka, fala i rój |
| Grove Fawn | Legendary | popis „Crystal Bloom”: staje dęba i tupie | wstęgi, łuna, kwiaty w marszu, kryształy, dwie fale, słup światła, liście |

- Modele i klipy: `swiat/postacie/pety_lasu_candy.py`. Efekty: `swiat/pety_proba/zrodla/EfektyPetow.luau`, ustawienia `efekty_rzadkosci` w `swiat/pety_proba/ustawienia.json`.
- Zrzuty: `swiat/pety_proba/klatki/candy_popis_jelonka.jpg`, `candy_jelonek_za_graczem.jpg`.
- Do zrobienia: ocena Pawła, sprawdzenie na telefonie, scenka wyklucia z nowymi modelami.

## Powiązane
- [[Pety Bagna i Dżungli — wersja Candy Sky (propozycja)]] · [[Pety]] · [[Pytania otwarte]] · [[Dziennik zmian]]
