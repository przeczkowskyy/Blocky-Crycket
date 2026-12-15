# swiat/pustynia_pas — Pustynia jako odcinek wąskiego pasa (SZKIC offline)

Status: **propozycja / szkic** (15.12.2026, agent Pawła) — nic tu nie jest kanonem i **w Studio nic nie jest zbudowane**.
Plan, generator, kontrola i podglądy offline, tak jak Dżungla-pas przed akceptacją. Treść według
`B&C/Gra/Pustynia — plan krainy (propozycja).md`; zasady pasa: D-061, D-069, D-075, D-076, D-077, D-096.

> **W skrócie.** Długi projekt (57,5 s biegu × 4,5 s) ułożony **dokładnie jak Dżungla-pas przesunięta o +940 st**
> (Bagno + 1880; u 2814…3760, świat X 3914…4860, oś z = −700). Arrival Oasis (kafle przybycia, inkubator, Kamień
> Powrotu, staw, pasiasty namiot, karawana) → **Rolling Dunes** (Scarab Roller) → **Whirl Flats** (Sandwhirl) →
> **Cactus Canyon** (Thorntail Scorpion) → **Sphinx Ruins** (rzadki Sandstone Sphinx) → **Hourglass Ring** (arena
> Strażnika, Wielka Klepsydra, obeliski) → **Gate to the Peaks**. Przez całość biegnie Karawanowy Trakt.
> **9 348 części**, kontrola **0 błędów, 1 ostrzeżenie** (wymiary potworów to szacunek — modeli jeszcze nie ma).

## Styl: Candy Sky od razu w generatorze

Pierwsza kraina, której generator rysuje od razu w stylu Candy Sky (ściąga: `STYL_CANDY.md`): paleta `pu_*` to gotowe
pastele, korony, kaktusy i kamyki to kule, mesy i wydmy to walce i kule, materiał wszędzie gładki, Neon tylko jako akcent
(90 części). Na koniec `generuj.wykoncz_candy` wyrównuje materiał i przemalowuje rzeczy w kolorach spoza palety mapą
jasnego miasteczka. Skutki, o których trzeba wiedzieć:

- **Kule: 3 992** (sufit własny 4 500). Dżungla miała sufit 300 kul przed stylem — po `styl_candy` też ma ich dużo, ale
  tu liczba jest jawna. Do sprawdzenia na telefonie po budowie; gdyby było za ciężko, dalsze rzędy kulis można zrobić
  z walców.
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
  `pomin_grupy: ["ZapowiedzPustyni"]`. **Próba w pamięci** (`przycinarka.wszystko(W, styl=False)`, bez zapisu): 9 348 →
  **4 907 części** (kule 1 819), pas 400 st = 25,0 s od przybycia do bramy, cztery krainy liczą się w ok. 2–3 s, żadna
  kula ani walec nie zostały ściśnięte.

## Pliki

| Plik | Co to jest |
|---|---|
| `plan.py` → `plan_pustyni.json` | plan w formacie planu Dżungli (pas, przegrody, przejścia, miejsca, strefy, Strażnik, przelot, czas) + opisy potworów |
| `kontekst.py` | klasa `Pustynia` (dziedziczy `las_pas.kontekst.Pas`), `ZasadyPustyni` (dziedziczy `las_pas.zasady.Zasady`, + styk z Dżunglą), oś Traktu, paleta `KOLORY_PUSTYNI` (prefiks `pu_`) |
| `rosliny.py` | kaktusy (kolumnowy, kulka, opuncja), palma z kulistą koroną, trawa 3–5 źdźbeł, krzaczek, kwiatki, kamyki, głaz, kula piasku, kryształ soli, wydma-beza, mesa-tort, skała-tort, sosenka Gór |
| `teren.py` | płyta, plamy gruntu, tafle (Kanał Oazy, solanka), okrągłe polanki, posadzka ruin z mozaiką, Trakt i mostki, pętle, zmarszczki, `y_gruntu` |
| `miejsca.py` | Oaza Przybycia, punkty orientacyjne (Balon Karawany, Iglica Soli, Kaktus-Olbrzym, Kapliczka Sfinksa, Posągi Kotów, Wielka Klepsydra), przejścia, Krąg Klepsydry, przegródki kojców, domy, rekwizyty, przedbramie, brama i zapowiedź Gór |
| `kulisy.py` | rzędy kulis, ściany wąwozu, Pastelowa Piramida, mosty linowe, latawce, chmurki, tło, niewidzialne ściany, drobiazgi przy Trakcie i w polu gry |
| `generuj.py` → `czesci.json`, `znaczniki.json` | składa całość (ziarno 15, wynik deterministyczny), raport liczb |
| `sprawdz.py` | kontrola offline (układ = Dżungla + 940, plan, format, limity, zasady na częściach, grunt, brama, styl Candy) |
| `podglad.py` → `podglad/*.jpg`, `ujecia_swiat.json` | rzut z góry (ze strefami), sześć ujęć i `plansza.jpg` — rysunek w Pillow, nie wygląd z Roblox |
| `STYL_CANDY.md` | ściąga stylu map Candy Sky dla następnych krain |

Uruchomienie (numpy, Pillow; bez Blendera i Studio):

    python -B swiat/pustynia_pas/generuj.py
    python -B swiat/pustynia_pas/sprawdz.py
    python -B swiat/pustynia_pas/podglad.py

## Odstępstwa od planu krainy i słabe miejsca

- **Wielka Klepsydra stoi z boku osi** (u 3728, v 27; wys. 34), nie w środku areny: środek to plac walki Strażnika
  (nic wyższego niż 1,6 w promieniu 12). W środku jest płaska mozaika tarczy zegara słonecznego.
- **Piramida ma bok 32 i wys. 48** i stoi w głębi lewych kulis (v −62), bo części pasa muszą się mieścić w |v| ≤ 90.
  Prawdziwie daleka piramida wymaga dalekiego tła (`swiat/biomy/dalekie_tlo.py`, właściciel: Karol).
- **Potworów nie ma w częściach** — tylko pętle, domy i węzły w `znaczniki.json`. Wymiary w planie to szacunek.
- Kamień Powrotu i stanowisko jajka mają te same wymiary i punkty E co w poprzednich krainach, ale własny wygląd
  (piaskowiec, kafle) zamiast brył starego lasu.
- Kulisy poza wąwozem są dość jednostajne (mesy-wieże w każdej strefie); Whirl Flats jest najjaśniejsza — Trakt
  odcina od soli tylko ciemniejsze obrzeże. Do oceny na podglądach i po budowie.
