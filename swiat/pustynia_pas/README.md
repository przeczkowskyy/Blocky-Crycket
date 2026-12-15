# swiat/pustynia_pas — Pustynia jako odcinek wąskiego pasa (SZKIC offline)

Status: **propozycja / szkic** (15.12.2026, agent Pawła) — nic tu nie jest kanonem i **w Studio nic nie jest zbudowane**.
Plan, generator, kontrola i podglądy offline, tak jak Dżungla-pas przed akceptacją. Treść według
`B&C/Gra/Pustynia — plan krainy (propozycja).md`; zasady pasa: D-061, D-069, D-075, D-076, D-077, D-096.

> **W skrócie.** Długi projekt (57,5 s biegu × 4,5 s) ułożony **dokładnie jak Dżungla-pas przesunięta o +940 st**
> (Bagno + 1880; u 2814…3760, świat X 3914…4860, oś z = −700). Arrival Oasis (kafle przybycia, inkubator, Kamień
> Powrotu, staw, pasiasty namiot, karawana) → **Rolling Dunes** (Scarab Roller) → **Whirl Flats** (Sandwhirl) →
> **Cactus Canyon** (Thorntail Scorpion) → **Sphinx Ruins** (rzadki Sandstone Sphinx) → **Hourglass Ring** (arena
> Strażnika, Wielka Klepsydra, obeliski) → **Gate to the Peaks**. Przez całość biegnie Karawanowy Trakt.
> **9 441 części** (przed poprawkami struktur 9 348), kontrola **0 błędów, 1 ostrzeżenie** (wymiary potworów to
> szacunek — modeli jeszcze nie ma). Przed i po poprawkach: `podglad/przed_po.jpg`.

## Styl: Candy Sky od razu w generatorze

Pierwsza kraina, której generator rysuje od razu w stylu Candy Sky (ściąga: `STYL_CANDY.md`): paleta `pu_*` to gotowe
pastele, korony, kaktusy i kamyki to kule, mesy i wydmy to walce i kule, materiał wszędzie gładki, Neon tylko jako akcent
(85 części). Na koniec `generuj.wykoncz_candy` wyrównuje materiał i przemalowuje rzeczy w kolorach spoza palety mapą
jasnego miasteczka. Skutki, o których trzeba wiedzieć:

- **Kule: 3 406** (było 3 992; sufit własny 4 500), walce 2 411 (sufit 3 000). Dżungla miała sufit 300 kul przed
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
  `pomin_grupy: ["ZapowiedzPustyni"]`. **Próba w pamięci** (`przycinarka.wszystko(W, styl=False)`, bez zapisu; powtórzona po poprawkach): 9 441 →
  **4 955 części** (kule 1 616), pas 400 st = 25,0 s od przybycia do bramy, cztery krainy liczą się w ok. 2–3 s, żadna
  kula ani walec nie zostały ściśnięte.

## Pliki

| Plik | Co to jest |
|---|---|
| `plan.py` → `plan_pustyni.json` | plan w formacie planu Dżungli (pas, przegrody, przejścia, miejsca, strefy, Strażnik, przelot, czas) + opisy potworów |
| `kontekst.py` | klasa `Pustynia` (dziedziczy `las_pas.kontekst.Pas`), `ZasadyPustyni` (dziedziczy `las_pas.zasady.Zasady`, + styk z Dżunglą), oś Traktu, paleta `KOLORY_PUSTYNI` (prefiks `pu_`) |
| `rosliny.py` | kaktusy (kolumnowy, kulka, opuncja), palma z kulistą koroną, trawa 3–5 źdźbeł, krzaczek, kwiatki, kamyki, głaz, kula piasku, kryształ soli, wydma-beza, mesa-tort, skała-tort, sosenka Gór |
| `teren.py` | płyta, plamy gruntu, tafle (Kanał Oazy, solanka), zagrody-koniczyny ze schodkowym brzegiem (`polanki`), skorupa soli z sześciokątów, posadzka ruin z mozaiką, Trakt i mostki, pętle, zmarszczki, `y_gruntu` |
| `struktury.py` | przepisy ze skilla `budowanie-map`: piramida schodkowa (`piramida_candy`), łuk z segmentów i nierówne filary, pięć wariantów skał kulis (mesa-stół, butte-schodki, hoodoo-grzyb, mesa rozłupana, skała z nawisem), pralinka, kępa, płotek, znak zagrody, lukier, `mgla` (rozjaśnianie tła) |
| `miejsca.py` | Oaza Przybycia, punkty orientacyjne (Balon Karawany, Iglica Soli, Kaktus-Olbrzym, Kapliczka Sfinksa, Posągi Kotów, Wielka Klepsydra), przejścia ze Skalnym Łukiem, wyposażenie zagród (`zagrody`), Krąg Klepsydry, przegródki kojców, domy, rekwizyty, przedbramie, brama i zapowiedź Gór |
| `kulisy.py` | rzędy kulis (rytm wariantów `_rytm`, dwa kolory warstw na strefę w `STREFA`), ściany wąwozu z oknem na piramidę, Pastelowa Piramida, mosty linowe, latawce, chmurki, tło, niewidzialne ściany, drobiazgi przy Trakcie i w polu gry |
| `generuj.py` → `czesci.json`, `znaczniki.json` | składa całość (ziarno 15, wynik deterministyczny), raport liczb |
| `sprawdz.py` | kontrola offline (układ = Dżungla + 940, plan, format, limity, zasady na częściach, grunt, brama, styl Candy) |
| `podglad.py` → `podglad/*.jpg`, `ujecia_swiat.json` | rzut z góry (ze strefami), sześć ujęć i `plansza.jpg` — rysunek w Pillow, nie wygląd z Roblox. `podglad/przed_po.jpg` to plansza poprawek struktur (zbliżenia `zblizenie.py` ze skilla, stan sprzed poprawek z HEAD) |
| `STYL_CANDY.md` | ściąga stylu map Candy Sky dla następnych krain |

Uruchomienie (numpy, Pillow; bez Blendera i Studio):

    python -B swiat/pustynia_pas/generuj.py
    python -B swiat/pustynia_pas/sprawdz.py
    python -B swiat/pustynia_pas/podglad.py

## Odstępstwa od planu krainy i słabe miejsca

- **Wielka Klepsydra stoi z boku osi** (u 3728, v 27; wys. 34), nie w środku areny: środek to plac walki Strażnika
  (nic wyższego niż 1,6 w promieniu 12). W środku jest płaska mozaika tarczy zegara słonecznego.
- **Piramida ma bok 36 i wysokość ok. 33** (5 stopni do 25 + świątynka), a nie bok 32 i wys. 48 z `plan_pustyni.json`
  (`tlo_punkty`; planu nie zmieniano): przepis wymaga podestów co najmniej 0,7 wysokości stopnia i wysokości ok. 0,75
  boku, a wieża 32 × 48 czytała się jak komin. Stoi w głębi lewych kulis (v −62), bo części pasa muszą się mieścić
  w |v| ≤ 90. Prawdziwie daleka piramida wymaga dalekiego tła (`swiat/biomy/dalekie_tlo.py`, właściciel: Karol).
- **Zagrody mają kształt koniczyny, a nie fasolki.** Każda pętla ma 8 węzłów 18–24 st od środka zagrody, więc place
  walki r 12 pokrywają prawie całą zagrodę. Brzeg, pralinki, znak i płotek stoją tuż za sumą tych kół (pralinki
  ok. 13,2 st od węzła), a kępy tylko w lukach między kołami. Przez to zagrody są duże i z oczu gracza dość płaskie.
- **Potworów nie ma w częściach** — tylko pętle, domy i węzły w `znaczniki.json`. Wymiary w planie to szacunek.
- Kamień Powrotu i stanowisko jajka mają te same wymiary i punkty E co w poprzednich krainach, ale własny wygląd
  (piaskowiec, kafle) zamiast brył starego lasu.
- **Whirl Flats jest bardzo różowa.** Sól ma teraz L* 86 (Trakt odcina się o ΔL* 9,4, obrzeże `pu_piasek_ciemny`
  o 8,0), ale zagrody zajmują większość pola gry i ich pudrowa posadzka zlewa strefę w jedną różową plamę. Do oceny
  w Roblox; prostym ratunkiem byłaby chłodniejsza (liliowa) posadzka zagród.
- **Skalny Łuk ma wznios 0,33 rozpiętości** (spód 13,6 nad stopą przy rozpiętości 41) — dolna granica przepisu; wyżej
  nie próbowano, bo łuk ma zostać pod torem przelotu kamery (ok. 22,8 nad Traktem). Ujęcie `wawoz.jpg` patrzy teraz
  znad samego łuku i łuk zasłania dół kadru (kamery w `podglad.py` nie zmieniano).
- Piramida z oczu gracza jest niska i szeroka (schody i portal są większe niż stopnie); z Whirl Flats widać ją na
  lewo od łuku, ale mała. Świątynka ma jeden Neon (wisienka).
- Kulisy: 87 form w 5 wariantach w drugim rzędzie i głębi, żadne dwa takie same obok siebie, ale pierwszy rząd
  (`przód`, 200 rzeczy) i skraj to nadal stare mesy-torty i skały. 9 pozycji rytmu nie dostało miejsca.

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
