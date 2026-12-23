# Arkusze VFX umiejętności

Wzory do budowania efektów walki (D-326, Paweł 22.12.2026). Każda umiejętność przeciwnika i gracza ma jeden arkusz z ośmioma elementami. Efekt w grze powstaje z tych elementów, złożony z klocków.

- **Wszystkie naraz:** `przeglad_1_las_bagno.jpg`, `przeglad_2_dzungla.jpg`, `przeglad_3_pustynia.jpg`, `przeglad_4_gory.jpg`, `przeglad_5_gracz.jpg`.
- **Jeden arkusz:** `<kraina>_<umiejętność>.jpg`, gracz `gracz_<umiejętność>.jpg`. Trzy najstarsze mają inne nazwy: `slime_acid_splash.jpg`, `wilk_thorn_maul.jpg` (Gemini, Paweł), `muchomor_spore_cloud.jpg` (przyjęty przez Pawła 22.12).
- **Lista z id potwora i umiejętności:** `python -B assets/refs/vfx_umiejetnosci/arkusze.py`
- **Opis ośmiu elementów i kolorów:** `python -B assets/refs/vfx_umiejetnosci/arkusze.py bagno_house_drop`

## Co znaczą elementy (rzędami, od lewej)

| Nr | Cios i pocisk | Umiejętność na siebie |
|---|---|---|
| 1 | kształt, który gracz ma zapamiętać | to samo |
| 2 | ten sam pomysł wokół celu albo drugi stan | to samo wokół postaci |
| 3 | lot albo zamach | zbieranie |
| 4 | zbieranie albo wypuszczenie | zatrzask |
| 5 | chwila trafienia | to, co zostaje wokół postaci |
| 6 | drobiazgi, które lecą | drobiazgi |
| 7 | stan na trafionym; bez stanu: żart po ciosie | reakcja na cios albo znak skupienia |
| 8 | ślad na ziemi | ślad na ziemi |

## Zasady przy budowaniu
- **Składaj z gotowych klocków.** Kolejność pracy, lista funkcji i polecenia: `swiat/test_walki2/README.md`, „Nowy efekt umiejętności = jeden plik”.
- **Kot musi być widoczny.** Puste środki na arkuszach to miejsce na postać. Pierwsza wersja muchomorka miała trzon chmury tam, gdzie stoi kot, i wyglądała jak wybuch atomowy.
- **Nic się nie powtarza.** Każdy arkusz ma własny kształt i własny stan nad głową. Nie pożyczaj elementów z innego.
- **Kierunek jest umowny.** W grze pocisk i zamach zawsze idą w stronę celu, nawet gdy na arkuszu jest odwrotnie.
- **Kolor musi odcinać się od tła krainy.** Jasny neon w grze żółknie i bieleje, szczegóły: skill `animacje-i-efekty`, `references/walka.md`.

## Gdzie obrazek różni się od zamiaru
- `bagno_log_chomp`, element 2: w grze szczęki zamykają się z góry i z dołu.
- `bagno_will_o_wisps`, element 3: małe płomyki lecą za duszkiem, nie przed nim.
- `pustynia_rolling_boulder`, element 8: płaski tor, bez zwiniętego końca.
- `pustynia_sand_quake`: piaskowiec ciemniejszy i mniej różowy.
- `gory_pickaxe_flurry`, element 2: żelazne głowice do środka, trzonki na zewnątrz.
- `gory_bell_charge`: ósmy i dziewiąty rysunek to kopyto (zbieranie) i ślad na śniegu.
- `gory_stone_sheep`: owce biegną do celu.
- `gracz_mighty_slash`, element 1: jasne ostrze z przodu, od strony wroga.

## Jak zrobić następny arkusz
Higgsfield, `nano_banana_2_1`, jeden wariant, 2 kredyty. 23.12.2026 powstało tak 59 arkuszy za 126 kredytów.
1. Dopisz opis w `opisy_<kraina>.py`: osiem zdań, kolory, cecha budowy potwora.
2. `arkusze.py --json <plik> <media.json> <klucz>` składa polecenia. `media.json` to id wgranych obrazów: `styl` (arkusz Slime'a) i widoki potworów z boku i z tyłu.
3. Poprawki rób edycją (`use_case` edit, poprzedni wynik jako jedyny obraz): wypisz, co zostaje, i opisz tylko zmianę.
4. Zapisz JPG o szerokości 1920 px i uruchom `arkusze.py --przeglad`.

Uwaga na skojarzenia: gruba rura z kulą na końcu (pierwszy język kameleona) odpada, gra jest dla dzieci.
