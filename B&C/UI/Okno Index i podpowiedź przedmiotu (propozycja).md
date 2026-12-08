---
status: propozycja
tags: [ui, index, przedmioty, pety, sklep, ekwipunek, umiejętności]
źródło: "polecenia Pawła w Claude Code 26.11.2026 (Index, awans z konfetti, ikony przedmiotów, podpowiedź i porównanie, losowanie towaru, rybka przy cenie, zakładka SKILLS)"
---
# Okno Index i podpowiedź przedmiotu (propozycja)

> [!info] W skrócie
> - **Index** (przycisk w [[HUD]]): zakładka PETS — wszystkie pety do zdobycia według krain (Forest, Swamp, Jungle), zdobyte w kolorze, niezdobyte jako sylwetka „???”; zakładka ITEMS — przedmioty z katalogu Karola **tylko dla klasy gracza**, według krain/stopni, z ikonami.
> - **Awans na poziom:** złota wstęga LEVEL UP!, wybuch światła, napis LEVEL N i konfetti (wybuch spod wstęgi i deszcz z góry). Bez dźwięku — w projekcie brak dźwięków UI.
> - **Podpowiedź przedmiotu** (Index, ekwipunek, sklep): nazwa, rzadkość i kraina, statystyki, wymagany poziom; w sklepie cena z rybką. **Porównanie** (lupa w sklepie i ekwipunku): +N / −N / 0 przy każdej statystyce względem założonego przedmiotu w tym samym slocie.
> - **Sklep:** towar losowany przy każdym otwarciu i odświeżeniu (zamiast przewijania stałej listy), tylko przedmioty klasy gracza; rybka przed ceną na ladzie i na karcie.
> - **Okno ekwipunku (przebudowa po konsultacji, Paweł 26.11 wieczorem):** CHARACTER ma dwie szerokie zakładki ATTRIBUTES i INFO; BACKPACK — trzy: ITEMS, OTHERS, SKILLS, a ITEMS i OTHERS mają po 3 strony po 25 slotów (strzałki i tabliczka „1 / 3” pod plecakiem). Pas z 3 slotami umiejętności stoi między postacią a plecakiem, pod lupą; zdobyte umiejętności leżą w zakładce SKILLS i **przeciąga się je na sloty** (ze slotu poza pas = zdjęcie). Zamknięty slot: kłódka na placeholderze kuli ognia. Podpowiedź umiejętności: aktywna/pasywna, koszt many, obrażenia, efekty, premia z drzewka (dane walki Karola, `src/shared/SkilleDane.luau`). Sklep po lewej: te same zakładki ITEMS / OTHERS i strony po 15 slotów.

## Skąd dane
- Pety: dane Karola (`Workspace/PetyProba/Moduly/DanePetow`) przez `src/server/Indeks.server.luau`; kraina peta = kraina jego jajka. Moduły Karola działają tylko w Studio.
- Przedmioty: `src/shared/IndeksPrzedmioty.luau` generowany z katalogu Karola (`swiat/postacie/sklep_przedmioty.json`) przez `tools/indeks_dane.py` — klasa, slot, stopień, poziom, cena, statystyki (baza + poziom ulepszenia × krok, jak u kowala).
- Ikony 80 przedmiotów: render z Blendera Karola, przycięte do 256 px, wgrane 26.11 po „tak” Pawła — `src/shared/IkonyPrzedmiotow.luau`.
- Umiejętności: drzewko (`SkillTreeData`, gałąź SKILLS), wybór w slotach: `src/server/SkillSloty.server.luau`, atrybut gracza `SkillLoadout`.

## Pliki
`src/gui/OknoIndeksu.model.json`, `src/gui/Awans.model.json` (`tools/okno_indeksu_build_gui.py`, grafika `tools/okno_indeksu_ui.py`), `src/client/OknoIndeksuClient.client.luau`, `src/client/AwansClient.client.luau`, `src/client/PodpowiedzPrzedmiotu.luau`, `src/client/ShopClient.client.luau`, `src/client/EquipmentPanelClient.client.luau`, `tools/shop_build_gui.py`, `tools/eq_skille_build.py` (wołany z `tools/eq_build_gui.py`), grafiki slotów: `tools/skille_ui.py`.

## Wersja Candy Sky — makieta 8.12.2026 (propozycja, nic nie wdrożone)
Polecenie Pawła z 8.12 (czat z agentem): przerobić Index pod styl Candy Sky, obie zakładki. Raport `r-20261208-214808-4223`, pytanie 193, obrazy `assets/makiety/candy-sky/08_indeks_items.jpg` i `09_indeks_pets.jpg`.
- **Okno:** ta sama ramka i żółty baner co drzewko i ekwipunek; zakładki PETS / ITEMS u góry po lewej (jak PLAYER / PETS w drzewku), po prawej pasek postępu całej kolekcji („FOUND 27 / 105”); białe wnętrze jak plecak.
- **ITEMS:** zakładki krain FOREST / SWAMP / JUNGLE / UNIQUE w kolorach, każda z licznikiem; zestawy jako karty w **dwóch kolumnach** — cała kraina klasy na jednym ekranie bez przewijania. Karta: nazwa, poziom, rzadkość, licznik części, komplet ze złotą obwódką. Część znaleziona: ramka rzadkości z arkusza ekwipunku (te same ramki co w plecaku); nieznaleziona: pusty slot, sylwetka, pytajnik, „???” (D-241 bez zmian).
- **PETS:** wszystkie 15 petów na jednym ekranie w trzech pasach według jajka, bez zakładek krain; znaleziony — ramka rzadkości, nazwa, rzadkość, premia; nieznaleziony — sylwetka i „???”, ale z rzadkością i jajkiem, z którego się wykluwa (**zmiana względem dziś**, do decyzji w pytaniu 193). Gdy petów przybędzie, pasy przewijają się w pionie.
- **Uwagi agenta (D-114):** (1) Wojownik ma 7 części w zestawie — kafelek 97 px na ekranie 1920 (ok. 5% szerokości), na telefonie do sprawdzenia; wyjście awaryjne: jedna kolumna z przewijaniem; (2) liczniki na zakładkach, kartach i pasek u góry dają graczowi cel kolekcji — dziś jest tylko jeden licznik; (3) pokazanie rzadkości nieznalezionego peta mówi, na co polować, ale odbiera część niespodzianki — dlatego pytanie; (4) liczby i stany na makiecie są przykładowe, obrazki petów wycięte z renderów Karola (w grze zostaje podobizna 3D).
- **Jak powstała:** bez nowej generacji — okno, baner, X i pigułki z arkusza drzewka, ramki rzadkości i puste sloty z arkusza ekwipunku, ikony z `assets/processed/ZbrojeIkony`, `ZestawyIkony`, `BronieEfektyIkony`; skrypty w `scratchpad` sesji (`indeks_candy_makieta.py`, `indeks_pety_wytnij.py`).

## Do ustalenia
- Nazwy przedmiotów w katalogu Karola są po polsku, a reszta interfejsu po angielsku.
- Rzadkość przedmiotów: dziś każdy przedmiot to „COMMON” — system epików i legend czeka na decyzję ([[Rzadkość przedmiotów — zwykłe, epickie, legendarne, sekretne (propozycja)]], pytanie 96).
- Losowanie towaru jest po stronie klienta (serwer Karola i tak sprawdza klasę, poziom i Rybki przy zakupie). Uczciwe losowanie odporne na „przelosowywanie” powinno żyć na serwerze sklepu Karola.
- Przypisanie umiejętności drzewka do walki (propozycja agenta): Power Slash = Potężne cięcie, Crushing Blow = Miażdżący cios, Stone Skin = Kamienna skóra, Shield Block = Mur tarczy (pasywna), War Cry = Furia (pasywna) — `tools/skille_dane.py`.
- Wybór umiejętności w slotach nie zapisuje się między sesjami (stan gracza Karola nie zna pola `SkillLoadout`) i silnik walki go jeszcze nie czyta.

## Stan implementacji
- [x] 2026-11-26: Index (pety według krain, przedmioty klasy z ikonami) i awans z konfetti — wdrożone w Studio, sprawdzone w Play.
- [x] 2026-11-26: 80 ikon przedmiotów wgranych i podpiętych (Index, ekwipunek, sklep).
- [x] 2026-11-26: 5 grafik (ramka slotu, kula ognia, kłódka, strzałka, lupa) wgranych po „tak” Pawła; zakładka SKILLS (tło pod slotami gładkie — zasłona kart statystyk, Paweł), wybór umiejętności z listy, podpowiedź przedmiotu, lupa (między slotem amuletu a plecakiem — Paweł), rybka przy cenie, losowy towar — wdrożone i sprawdzone w Play na komputerze.
- [x] 2026-11-26 (wieczór): przebudowa EQ (zakładki 2 + 3, strony plecaka, pas umiejętności pod lupą, przeciąganie umiejętności, podpowiedź umiejętności), strony w sklepie — 8 grafik z jednej generacji wgranych po „tak” Pawła, wdrożone, w Play sprawdzony układ, zakładka SKILLS i podpowiedź przedmiotu. Przeciągania umiejętności na pas nie udało się sprawdzić (Paweł grał w tej samej sesji). Telefon niesprawdzony.
- [x] 2026-12-05: zakładka ITEMS pokazuje też zbroje gładkie krain (zestaw po zestawie: zwykłe, epickie, legendarne, Unique — `Shared.ZbrojeGladkieIndeks`, dziś 21 zestawów) z ikonami i podpowiedzią; klik w kafelek przymierza część na kocie gracza (atrybut `StrojKotaProba`, bez zapisu), drugi klik zdejmuje — wdrożone w Studio, sprawdzone w Play (prośba Pawła 4.12: „dodawaj też do indeksu”). Zdobywanie tych części czeka na pytanie 166.
- [x] 2026-12-05: doszło 10 zestawów Dżungli — lista ma 31 zestawów i 155 części; próba Play: Wojownik widzi 10 zestawów i 50 kafelków, wszystkie z ikoną.
- [x] 2026-12-05 (Paweł): zakładki krain FOREST / SWAMP / JUNGLE (+ UNIQUE w ITEMS) nad listą, filtr petów i przedmiotów według krainy; lewa kolumna ramek już nie ucięta (margines listy) — D-237.
- [x] 2026-12-06 (Paweł, D-241): przedmiot nieznaleziony zakryty — ciemna sylwetka, pytajnik, „???”, bez podpowiedzi i przymiarki (znaleziony = gracz ma go u kowala albo choć raz go wykuł: lista „odkryte” serwera kuźni); broń i tarcza setu na początku rzędu swojego zestawu (pole `zestaw` w `Shared.IndeksPrzedmioty`, w Lesie Maga i Zwiadowcy n-ta broń puli przy n-tym zestawie); licznik „ITEMS FOUND x / y” dla wybranej krainy. Próba Play (Mag): Las 14 / 30, Bagno 0 / 30, bez błędów skryptu.
- [ ] Nie oglądane: zestawy Wojownika z tarczą (7 kafelków w rzędzie, węższe), zakładka UNIQUE, telefon.
- [ ] Skład setów według rzadkości (2× Common, Rare, Epic, w Bagnie i Dżungli Legendary) — pytanie 181, dane Karola.

## Powiązane
- [[HUD]] · [[Okno ekwipunku]] · [[Sklepy i bronie startowe — prompty]] · [[Okno petów (propozycja)]] · [[Okno drzewka umiejętności]]
