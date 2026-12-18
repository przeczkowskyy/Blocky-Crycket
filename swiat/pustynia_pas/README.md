# swiat/pustynia_pas — Pustynia jako odcinek wąskiego pasa (sama mapa, bez potworów)

Status: **propozycja** (15–16.12.2026, agent Pawła) — nic tu nie jest kanonem. Od 16.12.2026 krótka mapa stoi w Studio:
`Workspace/PustyniaPas` (6 298 części) i dalekie tło `Workspace/PustyniaPasTlo` (418). **Od 18.12.2026 Pustynia jest
otwarta dla graczy (D-302, auto-akcept nocny):** mapa nazywała się `PustyniaPasSzkic`, żeby serwer Dżungli
(`DaneDzungli`: `nastepny.mapa = "PustyniaPas"`) nie usuwał ściany „wkrótce”; agent Karola zmienił nazwę w plikach
(`kontekst.KONTENER`, grupy w `czesci.json`, `znaczniki.json`, `plan_pustyni.json`, także w `krotki/`) i w Studio
(sama nazwa kontenera, bez przebudowy). Potwory i walki: `swiat/pustynia_pas_gra`.

Budowa w Studio:
```
python -B swiat/pustynia_pas/generuj.py            # długi projekt; na końcu kolor_pod_swiatlo (dosycenie pod światło gry)
python -B swiat/pustynia_pas/sprawdz.py
python -B swiat/biomy/przycinarka.py               # → krotki/ (wpis „pustynia” w wymiary_pasa.json: styl_wlasny, wstegi)
python -B swiat/pustynia_pas/tlo.py                # dalekie tło (X z krotki/)
python -B tools/studio_buduj.py swiat/pustynia_pas/krotki/czesci.json --paczka 300
python -B tools/studio_buduj.py swiat/pustynia_pas/tlo.json --paczka 300
python -B swiat/biom_las/studio_atrybuty.py --znaczniki swiat/pustynia_pas/krotki/znaczniki.json   # i tlo_znaczniki.json
python -B tools/studio_zrzuty.py swiat/pustynia_pas/ujecia_krotkie.json --wyj <folder>
```

Plan, generator, kontrola i podglądy offline, tak jak Dżungla-pas przed akceptacją. Treść według
`B&C/Gra/Pustynia — plan krainy (propozycja).md`; zasady pasa: D-061, D-069, D-075, D-076, D-077, D-096.

> **W skrócie.** Długi projekt (57,5 s biegu × 4,5 s) ułożony **dokładnie jak Dżungla-pas przesunięta o +940 st**
> (Bagno + 1880; u 2814…3760, świat X 3914…4860, oś z = −700). Arrival Oasis (kafle przybycia, inkubator, Kamień
> Powrotu, staw, pasiasty namiot, karawana) → **Rolling Dunes** (Scarab Roller) → **Whirl Flats** (Sandwhirl) →
> **Cactus Canyon** (Thorntail Scorpion) → **Sphinx Ruins** (rzadki Sandstone Sphinx) → **Hourglass Ring** (arena
> Strażnika, Wielka Klepsydra, obeliski) → **Gate to the Peaks**. Przez całość biegnie Karawanowy Trakt.
> **10 369 części** (szkic 9 348, po rundzie 1 poprawek 9 441), kontrola **0 błędów, 1 ostrzeżenie** (wymiary potworów
> to szacunek — modeli jeszcze nie ma). Przed i po: `podglad/przed_po.jpg` (runda 1), `podglad/przed_po_2.jpg` (runda 2).

## Poprawki po spacerze Pawła (16.12.2026, wieczór) — ważniejsze niż opisy niżej

- Poziomy gruntu co 0,05 (`teren.py`); `rozwarstwienie.py` w przycinarce rozsuwa to, co skracanie zbliżyło; kontrola: `migotanie.py`.
- Woda: koryta z dnem −0,85 (kolizja) i lustrem −0,30; płyta gruntu pocięta, więc ma kilka kawałków. Mostki: `most_garbaty`.
- Trakt dobija do mostków w osi (`kontekst.PROSTE`).
- Whirl Flats: różowy piasek i różowe kryształy, bez panwi i kałuż. Oaza: u 2814–2865, zabudowana z obu stron.
- Wpis w `wymiary_pasa.json` (nowe `zostaw`, `utnij_od_u` Dżungli) czeka w repo na koniec pracy Karola nad balansem walki.
- Próba w grze: oba mostki i wyjście z wody bez skoku. Niezmierzone: telefon.

## Styl: Candy Sky od razu w generatorze

Pierwsza kraina, której generator rysuje od razu w stylu Candy Sky (ściąga: `STYL_CANDY.md`): paleta `pu_*` to gotowe
pastele, korony, kaktusy i kamyki to kule, mesy i wydmy to walce i kule, materiał wszędzie gładki, Neon tylko jako akcent
(85 części). Na koniec `generuj.wykoncz_candy` wyrównuje materiał i przemalowuje rzeczy w kolorach spoza palety mapą
jasnego miasteczka. Skutki, o których trzeba wiedzieć:

- **Kule: 3 366** (szkic 3 992, runda 1: 3 406; sufit własny 4 500), walce 2 780 (sufit 3 000 — blisko; następne skały
  kulis i znaki lepiej robić z bloków). Dżungla miała sufit 300 kul przed
  stylem — po `styl_candy` też ma ich dużo, ale tu liczba jest jawna. Do sprawdzenia na telefonie po budowie; gdyby było
  za ciężko, następne do cięcia są kamyki i czapy w kulisach (drugi rząd i głąb).
- **Przycinarka nie ma wpisu „pustynia”** w `styl_lowpoly.json` ani `styl_candy.json`: `przycinarka.wszystko(styl=True)`
  zgłosi dla niej błąd klucza. Pustynia nie potrzebuje żadnego z tych stylów — właściciel przycinarki powinien dodać
  gałąź „kraina w stylu własnym, pomiń style” (opis w raporcie, pliki `swiat/biomy/*` nie były zmieniane).
- Duże krążki i walce (polanki, posadzka Kręgu, wydmy, mesy, piramida) są lekko obrócone wokół pionu — przycinarka je
  przesuwa, a nie ściska w elipsę.

## Położenie w pasie i sąsiedzi

- Układ jak w poprzednich krainach: u wzdłuż, v w poprzek (v > 0 po prawej ręce idącego do bramy), świat Studio =
  (1100 + u; y; −700 + v), bez obrotu. Pole gry 72, kulisy po 24, niewidzialna ściana |v| = 38.
- Brama Dżungli **u 2814** (jej mur zostaje częścią `Workspace/DzunglaPas`), przybycie **u 2834**, brama do Gór
  **u 3754**. Części Pustyni: **u 2816…3786**, |v| ≤ 90. Płyta Pustyni od u 2846 (płyta Dżungli kończy się na 2846).
- **Przed budową trzeba usunąć `Workspace/DzunglaPas/ZapowiedzPustyni`** (u 2816–2846, niewidzialna ściana u 2845) oraz
  grupę `Koniec` dalekiego tła Dżungli (`Workspace/DzunglaPasTlo`). Za bramą Dżungli przez ok. 26 st zostają jej kulisy
  (palmy i kaktusy w starym kroju) i brązowa Dróżka pod piaskiem — przejście między stylami.
- Wpis do `swiat/biomy/wymiary_pasa.json` (robi go właściciel przycinarki): `kotwica_u` 2834, `po_biomie` "dzungla",
  `wejscie_u` 2814, `brama_u` 3754, `zostaw` `[[2814,2864],[2884,2960],[3088,3172],[3300,3380],[3508,3642],[3668,3736],
  [3742,3786]]`, `strefy` {sr1: sr1–sr3, sw1: sw1–sw3, ts1: ts1–ts3, t1: t1}; Dżungli dochodzi
  `pomin_grupy: ["ZapowiedzPustyni"]`. **Próba w pamięci** (`przycinarka.wszystko(W, styl=False)`, bez zapisu; powtórzona po rundzie 2): 10 369 →
  **5 313 części** (kule 1 622), pas 400 st = 25,0 s od przybycia do bramy, cztery krainy liczą się w ok. 2–3 s, żadna
  kula ani walec nie zostały ściśnięte.

## Pliki

| Plik | Co to jest |
|---|---|
| `plan.py` → `plan_pustyni.json` | plan w formacie planu Dżungli (pas, przegrody, przejścia, miejsca, strefy, Strażnik, przelot, czas) + opisy potworów |
| `kontekst.py` | klasa `Pustynia` (dziedziczy `las_pas.kontekst.Pas`), `ZasadyPustyni` (dziedziczy `las_pas.zasady.Zasady`, + styk z Dżunglą), oś Traktu, paleta `KOLORY_PUSTYNI` (prefiks `pu_`) |
| `rosliny.py` | kaktusy (kolumnowy, kulka, opuncja), palma z kulistą koroną, trawa 3–5 źdźbeł, krzaczek, kwiatki, kamyki, głaz, kula piasku, kryształ soli, wydma-beza, mesa-tort, skała-tort, sosenka Gór |
| `teren.py` | płyta, plamy gruntu, tafle (Kanał Oazy, solanka), zagrody-koniczyny ze schodkowym brzegiem (`polanki`), skorupa soli z sześciokątów, posadzka ruin z mozaiką, Trakt i mostki, pętle, zmarszczki, `y_gruntu` |
| `struktury.py` | przepisy ze skilla `budowanie-map`: piramida schodkowa (`piramida_candy`), łuk z segmentów i nierówne filary, pięć wariantów skał kulis (mesa-stół, butte-schodki, hoodoo-grzyb, mesa rozłupana, skała z nawisem), pralinka, kępa niska i wysoka, płotek, znak zagrody, lukier, `mgla` (rozjaśnianie tła) |
| `miejsca.py` | Oaza Przybycia, punkty orientacyjne (Balon Karawany, Iglica Soli, Kaktus-Olbrzym, Kapliczka Sfinksa, Posągi Kotów, Wielka Klepsydra), przejścia ze Skalnym Łukiem, wyposażenie zagród (`zagrody`: krawężnik, pralinki, kępy, znak, płotek), oddechy soli (`oddechy_soli`), Krąg Klepsydry, przegródki kojców, domy, rekwizyty, przedbramie, brama i zapowiedź Gór |
| `kulisy.py` | rzędy kulis (rytm wariantów `_rytm`, dwa kolory warstw na strefę w `STREFA`), ściany wąwozu z oknem na piramidę, Pastelowa Piramida, mosty linowe, latawce, chmurki, tło, niewidzialne ściany, drobiazgi przy Trakcie i w polu gry |
| `generuj.py` → `czesci.json`, `znaczniki.json` | składa całość (ziarno 15, wynik deterministyczny), raport liczb |
| `sprawdz.py` | kontrola offline (układ = Dżungla + 940, plan, format, limity, zasady na częściach, grunt, brama, styl Candy) |
| `podglad.py` → `podglad/*.jpg`, `ujecia_swiat.json` | rzut z góry (ze strefami), sześć ujęć i `plansza.jpg` — rysunek w Pillow, nie wygląd z Roblox. `podglad/przed_po.jpg` i `przed_po_2.jpg` to plansze poprawek struktur (zbliżenia `zblizenie.py` ze skilla; „przed” = stan z poprzedniego commita) |
| `STYL_CANDY.md` | ściąga stylu map Candy Sky dla następnych krain |

Uruchomienie (numpy, Pillow; bez Blendera i Studio):

    python -B swiat/pustynia_pas/generuj.py
    python -B swiat/pustynia_pas/sprawdz.py
    python -B swiat/pustynia_pas/podglad.py

## Odstępstwa od planu krainy i słabe miejsca

- **Wielka Klepsydra stoi z boku osi** (u 3728, v 27; wys. 34), nie w środku areny: środek to plac walki Strażnika
  (nic wyższego niż 1,6 w promieniu 12). W środku jest płaska mozaika tarczy zegara słonecznego.
- **Piramida ma bok 40 i wysokość 44,5** (6 stopni do 31 + świątynka; runda 1 miała 36 × 33, plan mówi 32 × 48 —
  `plan_pustyni.json` nie był zmieniany). Żeby była wysoka, podest ma 0,5 wysokości stopnia (zarys ok. 63°), a nie
  0,7 z przepisu skilla; stoi 1,5 st głębiej niż w planie (v −63,5), bo róg podstawy wchodziłby w pole gry.
  Prawdziwie daleka piramida wymaga dalekiego tła (`swiat/biomy/dalekie_tlo.py`, właściciel: Karol).
- **Zagrody mają kształt koniczyny, a nie fasolki.** Każda pętla ma 8 węzłów 18–24 st od środka zagrody, więc place
  walki r 12 pokrywają prawie całą zagrodę. Brzeg, pralinki, znak i płotek stoją tuż za sumą tych kół (pralinki
  ok. 13,2 st od węzła), a kępy tylko w lukach między kołami. Przez to zagrody są duże i z oczu gracza dość płaskie.
- **Potworów nie ma w częściach** — tylko pętle, domy i węzły w `znaczniki.json`. Wymiary w planie to szacunek.
- Kamień Powrotu i stanowisko jajka mają te same wymiary i punkty E co w poprzednich krainach, ale własny wygląd
  (piaskowiec, kafle) zamiast brył starego lasu.
- **Whirl Flats ma teraz błękitne panwie solne, nie białą sól.** Biało-kremowa sól nie da kontrastu z kremowym
  Traktem (wymagane ΔL* ≥ 8), więc posadzka zagród to lodowy błękit C9DCEA (L* 86,8; Trakt ΔL* 8,8), a różowa jest
  skorupa między panwiami, brzegi i płaty w panwiach. To odejście od opisu „biało-różowej soli” — do oceny ludzi;
  w rysunku Pillow błękit wychodzi bledszy niż w palecie i zbliża się do koloru nieba.
- **Zagrody z oczu gracza** mają krawężnik 1,0 z pralinkami i wysokie kępy za brzegiem, ale środek zagrody dalej jest
  płaski (plac walki r 12 musi być pusty) — z daleka krawężnik to cienka kreska. Posadzki zagród Rolling Dunes
  i Cactus Canyon nie mają wzoru poza wydeptaną pętlą.
- **Oddechy soli stoją w środku zagród** (kieszeń ≥ 12,7 st od węzłów tuż przy Trakcie), bo poza zagrodami w Whirl
  Flats nie ma wolnego miejsca przy Trakcie. Kryształy mają ok. 5 st wysokości — do oceny, czy nie przeszkadzają.
- **Skalny Łuk ma wznios 0,33 rozpiętości** (spód 13,6 nad stopą przy rozpiętości 41) — dolna granica przepisu; wyżej
  nie próbowano, bo łuk ma zostać pod torem przelotu kamery (ok. 22,8 nad Traktem).
- Kulisy: pierwszy rząd ma teraz skały w trzech wariantach (nawis, hoodoo, butte), ale nadal dużo w nim wydm-bez,
  kaktusów i palm; skały typu „mesa rozłupana” to z bliska gładkie pudła. Dwie pozycje rytmu nadal bez miejsca.
- W r 12 od węzłów zostały 3 niskie drobiazgi (kępki trawy i kamyk do 0,9 wys.) z modułu ozdób.
- Części jest 10 369 — ponad własny cel 9 500 (limit 12 000 zachowany); najwięcej dołożyły krawężniki zagród (393).

## Poprawki struktur (15.12.2026, agent Pawła, skill `budowanie-map`)

Układ stref, plan, pętle, place walki r 12, przelot i „Dżungla + 940” bez zmian. Części 9 348 → **9 441** (limit
12 000), kule 3 992 → 3 406, Neon 90 → 85, `sprawdz.py` 0 błędów. Części wyższych niż 0,5 w r 12 od węzłów pętli:
1 034 → 1 (jedna kępka trawy 0,9).

1. **Pastelowa Piramida** — od nowa według przepisu: 5 stopni z kremowymi gzymsami, fazki na dwóch dolnych, podesty,
   schody z balustradą, portal ze złotym słońcem, świątynka z jednym Neonem, pralinki, lukier, proporczyki. W lewych
   ścianach wąwozu jest okno szerokości ok. 50 st (niższe ściany, w tle tylko wydmy); nic przed piramidą nie przekracza
   ok. 17 st.
2. **Skalny Łuk** — półelipsa z 9 segmentów (grubość 3,6 u stóp → 2,4 w zworniku), nierówne filary (4 i 5 warstw),
   polewa, krople lukru, kaktus na zworniku. Wznios dobierany tak, by przeszły zasady kamery i otwarcia przejścia.
3. **Kulisy** — pięć wariantów sylwetki, grupy hoodoo po 3 i 5, przerwy z wypełniaczami, dwa kolory warstw na strefę,
   głąb i tło rozjaśnione ku kolorowi mgły (`mgla`, nie `ton` — `ton` przyciemnia).
4. **Zagrody** — trzy schodki brzegu w trzech odcieniach, 192 pralinki z przerwą na Trakt, 44 kępy (≤ 1,6), znak
   zagrody (totem, chorągiew albo tarcza z godłem strefy) i płotek przy ścianie pola. Place walki r 12 puste; kryształy
   domów Sandwhirla przeniesione na stronę ściany, drobiazgi ≥ 0,5 nie stają już w r 12 (`Pustynia.miejsce_ok`).
5. **Whirl Flats** — sól przyciemniona z FDEDE6 na EFD1CF (L* 86,2), szersze obrzeże Traktu, 127 krawędzi
   sześciokątnej skorupy w jasnej soli.
6. **Landmarki** — Posągi Kotów (dwustopniowy cokół z gzymsem; lewy z berłem i złotym słońcem, prawy z turkusową
   kulą), filary Bramy do Gór (cokół, gzyms, kryształ lodu), Iglica Soli (dwustopniowa podstawa), Kapliczka (pralinki,
   lukier). Balon, Kaktus-Olbrzym i Klepsydra bez zmian.

Wspólny kod (`swiat/las_pas/*`, `swiat/biblioteka/*`, `swiat/biomy/*`) nie był zmieniany.

## Poprawki — runda 2 (16.12.2026, agent Pawła)

Na stanie z commita a0efdc14. Układ stref, plan, pętle, place r 12 i przelot bez zmian. Części 9 441 → **10 369**, kule
3 406 → 3 366, walce 2 411 → 2 780, Neon 85, `sprawdz.py` 0 błędów. Plansza: `podglad/przed_po_2.jpg`.

1. **Whirl Flats** — posadzki zagród jako błękitne panwie solne, między nimi i pod kulisami różowa skorupa; w panwiach
   różowe płaty i białe pęknięcia sześciokątów; trzy „oddechy” (kryształy soli z klejnotem Neon i kałuża solanki) przy
   Trakcie; skały kulis w pasy róż / biel. Trakt: ΔL* 8,8 do panwi, 16,4 do skorupy.
2. **Zagrody** — krawężnik 1,0 w dwa kolory na obrysie (393 części, przerwa na Trakt), pralinki 1,35× na krawężniku,
   45 wysokich kęp (2,8–4,6) tuż za brzegiem, znak zagrody 1,4× (10–13 wys.), wszystkie 9 zagród ma znak.
3. **Piramida** — 6 stopni, bok 40, wysokość 44,5, dwustopniowa świątynka; rama okna z dwóch wysokich butte na końcach
   przerwy w ścianie wąwozu.
4. **Kulisy** — pierwszy rząd: stara skała-tort zastąpiona małym butte, „mesa” ma trzy warianty, mniej wydm; na skraju
   małe hoodoo; wieże mostów linowych i butte w tle w pełnym wariancie; pozycja rytmu bez miejsca dostaje mniejszą
   formę (bez miejsca 9 → 2).
5. **Kamera `wawoz`** w `podglad.py` — nisko sprzed łuku; łuk kadruje kanion, piramida po lewej.
6. **Landmarki** — Balon (palnik Neon, falbana lukru), Kaktus-Olbrzym (donica z lukrem, pierścienie, środek kwiatu
   Neon), Wielka Klepsydra (złote słońce z klejnotem, lukier pod płytą, pralinki na cokole).

Wspólny kod (`swiat/las_pas/*`, `swiat/biblioteka/*`, `swiat/biomy/*`) nie był zmieniany.
