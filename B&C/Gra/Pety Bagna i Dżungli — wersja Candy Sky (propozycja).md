---
status: propozycja
tags: [pety, grafika, animacje]
zrodlo: Paweł, 2026-12-15
---
# Pety Bagna i Dżungli — wersja Candy Sky (propozycja)

Paweł 15.12.2026: „przerób też resztę petów zgodnie z tymi kryteriami co pety lasu”. Dziesięć petów jest zrobionych tą samą metodą co pety lasu ([[Pety leśnego jajka — arkusze obrotów (propozycja)]]). Wzorem są ikony 2D z okien gry. **Wzrost petów się nie zmienił.**

## Bagno (Swamp Egg)
| Pet | Rzadkość | Charakter | Efekt |
|---|---|---|---|
| Cattail | Common | wstydzi się, odwraca i zerka zza ramienia | brak |
| Lily Turtle | Uncommon | chowa się do skorupy, zostaje sam kapelusz z lotosem | brak |
| Dragonfly | Rare | pętla akrobacyjna pilotki w goglach | brak |
| Wisp | Epic | popis „Will-o'-Wisp”: płomyk wyskakuje z latarni | płomienie, wstęgi iskier, fala, małe ogniki z bagna |
| Pearl Otter | Legendary | popis „Pearl Tide”: podrzuca perłę i łapie ją w objęcia | perełki na orbitach, bańki, kręgi na wodzie w marszu, słup światła, dwie fale, korona wody |

## Dżungla (Jungle Egg)
| Pet | Rzadkość | Charakter | Efekt |
|---|---|---|---|
| Pineapplet | Common | łyk soku, opuszcza okulary i puszcza oko | brak |
| Lazy Sloth | Uncommon | przysypia, zrywa się, zasypia na poduszce | brak |
| Toucanet | Rare | wypatruje spod hełmu, stuka laską, kłapie dziobem | brak |
| Ruin Idol | Epic | popis „Rune Awakening”: rozpada się w powietrzu i wali w ziemię | kamyki z runą, krąg krzyżyków z ziemi, fala, kurz |
| Jaguar Cub | Legendary | popis „Jungle Roar”: ryk z otwartą paszczą, potem „mew” | płatki na orbitach, świecące ślady łap w marszu, kręgi ryku, kępy liści i kwiaty z ziemi |

## Gdzie to jest
- Modele i klipy: `swiat/postacie/pety_bagna_candy.py`, `swiat/postacie/pety_dzungli_candy.py`.
- Efekty: motywy `ogniki`, `runy`, `przyplyw`, `dzungla` w `swiat/pety_proba/zrodla/EfektyPetow.luau`.
- Zrzuty: `swiat/pety_proba/klatki/candy_bagno_dzungla_modele.jpg`, `candy_bagno_dzungla_popisy.jpg`, z gry: `candy_bagno_dzungla_gra.jpg`.
- W grze: Studio, `Workspace/PetyProba` (od 15.12.2026, jeszcze niewydane). Próby w Play dla obu jajek przeszły bez błędów w konsoli.

## Do zrobienia
- Wygląd przyjęty przez Pawła 15.12.2026 (D-284). Wielkość petów do oceny w grze.
- Popis po wykluciu: moduł `PopisWyklucia` gotowy, czeka na nową scenkę jajek Candy.
- Sprawdzenie płynności na telefonie. Jaguar Cub jest najcięższy: 145 części modelu i ok. 95 części efektu.
- Filmy wyklucia w `swiat/jajka_candy` pokazują jeszcze stare modele tych dziesięciu petów.

## Powiązane
- [[Pety]] · [[Skille Claude do Roblox]] · [[Dziennik zmian]]
