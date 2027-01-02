---
status: propozycja
tags: [ui, pety]
implementacja: w Studio na próbę, 2026-11-25 (polecenie Pawła, czeka na Karola)
---
# Okno petów (propozycja)

Okno otwierane przyciskiem **Pets** w [[HUD]]. Zamówił je Paweł 25.11.2026; układ wzorowany na oknach petów z gier Roblox. Dane petów i ich premie pochodzą z próby petów Karola (`swiat/pety_proba`), bez zmian w jego plikach.

## Opis
- **Góra:** 4 sloty założonych petów. Dwa są otwarte, dwa mają kłódkę — do odblokowania w późniejszym etapie gry (warunek nieustalony). Obok licznik „założone / dostępne sloty” (np. 1/2).
- **Dół:** wszystkie posiadane pety, siatka 8 × 3. Jeden kafelek na gatunek, z licznikiem kopii, podobizną 3D, nazwą i obwódką w kolorze rzadkości; nad siatką łączna liczba petów.
- **Klik** w peta na dole zakłada go, klik w założonego zdejmuje.
- **Przyciski:** EQUIP BEST (zakłada najrzadsze), UNEQUIP ALL, DELETE.
- **Podpowiedź** po najechaniu: nazwa, rzadkość, co pet daje graczowi (premie i pasywy z danych Karola), liczba kopii.

## Czego dziś nie ma (ograniczenia próby)
- Stan gracza Karola zna **jednego** aktywnego peta. Slot 1 to ten pet i tylko on daje premię. Slot 2 istnieje wyłącznie w oknie: premii nie daje i znika po wyjściu z gry.
- Peta ze slotu 1 nie da się zdjąć poza zagrodą (haczyk Karola pozwala tylko wybrać innego) — można go zamienić.
- DELETE odpowiada „coming soon”: w stanie gracza nie ma usuwania petów.
- Podobizny 3D buduje moduł Karola, który działa tylko w Studio (zob. [[Pytania otwarte]] 90).
- Opisy premii są po polsku (z danych Karola), reszta okna po angielsku.

## Stan implementacji
- [x] 2026-12-09 (Paweł): **okno w stylu Candy Sky jest w grze** (makieta `10`, D-259) — po „tak” Pawła wgrane 24 obrazy (16 wspólnych części okien `Candy…`: rama w 4 kaflach, X, 4 guziki, 6 ramek rzadkości, pusty slot; 8 ikon `PetyOkno…`), model z `tools/okno_petow_candy_build_gui.py` (biblioteka `tools/candy_ui.py`, części `tools/candy_kit.py`), `OknoPetowClient` napisany od nowa: stuknięcie wybiera peta, karta po prawej z EQUIP / UNEQUIP i SELL (jedna kopia, potwierdzenie „SURE?”), dół EQUIP BEST / UNEQUIP ALL / SELL PETS. Sprzedaż hurtowa rusza tylko nadwyżkę — ostatnia kopia zawsze zostaje. „+” tylko mówi „Upgrade Pet Bag in SKILLS to carry more pets” (pytanie 195). Serwer bez zmian. Próba Play w oknie wielkości telefonu (749 × 391): otwieranie, lista, wybór, tryb sprzedaży, komunikaty; bez akcji zmieniających zapis. Raport `r-20261209-184941-feb5`.
- [x] 2026-12-09: cienkie ramki jak na makiecie — okno skalowane jednym `UIScale` (`Shared.CandyOkno`), ramki rzadkości 9-polowe ok. 5 px (D-257); wcześniej obrysy w grze były ok. 2,5 raza za grube (uwaga Pawła).
- [ ] Zakładanie, zdejmowanie i sprzedaż w nowym oknie kliknięte przez człowieka (zmieniają zapis, agent ich nie wykonuje).
- [x] 2026-11-25: grafika okna i podpowiedzi z jednej generacji (`assets/raw/HudPety/arkusz_v1.png`, `tools/hud_pety_ui.py`), wgrana po „tak” Pawła (OknoPetow1–4, PodpowiedzPeta).
- [x] 2026-11-25: `src/gui/OknoPetow.model.json` (`tools/hud_pety_build_gui.py`), `src/client/OknoPetowClient.client.luau`, `src/server/OknoPetow.server.luau`; w Play sprawdzone: otwieranie, lista petów, zakładanie, zamiana, EQUIP BEST, odmowy, podpowiedź.
- [ ] Podobizny 3D w kafelkach obejrzane na ekranie (zrzuty z 25.11 nie łapały widoku 3D).
- [ ] Telefon (dotyk zamiast najechania).
- [x] 2026-11-25: elementy w Figmie — strona „HUD Buttons”, grupa „HUD + Pets (2026-11-25)” (okno petów [57:116](https://www.figma.com/design/BbLd4jDnvxAmOWZN1hAZQJ?node-id=57-116), panel questów 57:118, zakładki 57:120 i 57:122, Index 57:124, podpowiedź 57:126). Plan Figmy ma limit 3 stron, więc bez osobnej strony.
- [x] **Opisy petów przy samym jajku (2.01.2027, uwaga Karola z gry):** na komputerze najechanie na wiersz karty nad jajkiem pokazuje premię i dochód peta, a karta jest o 18% większa. Na telefonie przy jajku sam pojawia się pasek z pięcioma petami, szansami i ceną: stuknięcie w peta rozwija opis, drugie zwija, X chowa pasek do następnego podejścia. Kod: `src/client/OpisPetaJajka.luau`, próba: `tools/studio/proba_dotyku_jajka.py`.

## Wersja Candy Sky — makieta 8.12.2026 (w grze od 2026-12-09, polecenie Pawła)
**Makieta przyjęta: D-259 (Paweł 2026-12-08).** Otwarte zostają limit petów i waluta przycisku „+” (pytanie 195).

Polecenie Pawła z 8.12 (czat z agentem): okno pod przyciskiem Pets ma pokazywać, ile petów można mieć (plecak), i dostać przyciski typu sprzedaj — dobór po stronie agenta, generacja w Higgsfield. Raport `r-20261208-222900-7658`, pytanie 195, obraz `assets/makiety/candy-sky/10_okno_petow.jpg`.
- **Okno:** ta sama ramka, żółty baner i przycisk X co ekwipunek, drzewko i Index (D-258).
- **Pojemność:** u góry po lewej plecak z licznikiem „23 / 30” (wszystkie kopie petów) i zielony „+” na dokupienie miejsc; po prawej „EQUIPPED 2/2”.
- **EQUIPPED:** cztery sloty (dwa otwarte, dwa z kłódką i napisem LOCKED), obok lista TEAM BONUS — co dają założone pety.
- **Plecak:** siatka 6 × 3, jeden kafelek na gatunek (jak dziś), ikony 2D petów w cienkich ramkach rzadkości (D-257), licznik kopii w rogu, zielony znaczek przy założonych, pod nazwą Rybki na sekundę w zagrodzie. 18 kafelków mieści wszystkie 15 gatunków; gdy gatunków przybędzie, dochodzą strzałki i kropki stron jak w ekwipunku (D-255).
- **Karta wybranego peta** (prawa strona): duży kafelek, rzadkość, premia, dochód w zagrodzie, liczba kopii, cena sprzedaży jednej kopii, przyciski SELL i EQUIP. Zastępuje podpowiedź po najechaniu — na telefonie nie ma najechania (punkt „Telefon” ze stanu implementacji).
- **Dół:** EQUIP BEST, UNEQUIP ALL, SELL PETS (tryb sprzedaży wielu kopii naraz, jak dziś).
- **Uwagi agenta (D-114):** (1) limit 30 i „+” to propozycja — limit daje powód do sprzedawania nadmiaru, a „+” jest naturalnym miejscem na płatne miejsca; liczba i waluta do decyzji (pytanie 195); (2) karta po prawej kosztuje szerokość siatki (6 kolumn zamiast 8), ale rozwiązuje telefon; (3) warunek odblokowania slotów 3 i 4 oraz drugi slot z premią dalej czekają na Karola (pytanie 103); (4) liczby, ceny i dochody na makiecie są przykładowe.
- **Jak powstała:** okno, baner, X i pigułki z arkusza drzewka (zielona i czerwona pigułka przebarwione programem z żółtej), ramki z arkusza ekwipunku, ikony petów `assets/processed/PetyIkony2D`, Rybka `assets/processed/Fish.png`. Jedna generacja: arkusz 8 ikon (Higgsfield `nano_banana_2_1`, 16:9, 2k, jedna wersja, 1,5 kredytu, zadanie `ef6aa0d0-8272-41bc-9bb1-fb7d45f2d886`, referencje: arkusz Candy Sky i okno ekwipunku) — kłódka, plecak, zielony znaczek, zielony plus, żółta strzałka (na razie nieużyta), łapa, gwiazdka, metka z monetą; pliki `assets/processed/PetyOknoIkony/`, wgrane do Roblox 9.12.2026 po „tak” Pawła. Skrypty w `scratchpad` sesji (`pety_candy_makieta.py`, `arkusz_wytnij.py`).
- Zmienny środek promptu arkusza (stały początek, koniec i negative jak w pozostałych arkuszach Candy Sky):

```
Layout (icon sheet for a pets window: eight separate small UI icons in the same cheerful candy-bright look as the reference images, arranged in a neat grid of exactly 4 columns and 2 rows with very wide pure white #FFFFFF gaps between them). Every icon is one complete object, front view, all eight drawn at the same size, each with a thick dark ink outline closed all the way around, flat vibrant cel-shading and one curved glossy highlight. No text, no letters, no numbers, no labels, no frames, no tiles, no scenery, no ground shadows - only the eight icons on white. ROW 1, left to right: (1) a chunky golden closed padlock with a dark keyhole; (2) a cute chubby brown leather adventurer backpack with a front pocket, two buckles and a small paw print stitched on the flap; (3) a round glossy green badge with a bold white check mark; (4) a round glossy green button with a bold white plus sign; ROW 2, left to right: (5) a round glossy yellow button with a bold white arrow head pointing to the right; (6) a chunky white paw print with four toe pads on a round glossy sky-blue badge; (7) a chunky glossy gold five-point star; (8) a red price tag with a round hole and a short string, with a small gold coin in front of it.
```

## Do ustalenia
- Drugi slot z premią, zdejmowanie poza zagrodą, usuwanie petów — [[Pytania otwarte]] 103.
- Warunek odblokowania slotów 3 i 4; limit liczby petów w plecaku.

## Powiązane
- [[HUD]] · [[Pytania otwarte]] · [[Dziennik zmian]]
