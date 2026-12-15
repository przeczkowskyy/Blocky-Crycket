# Styl map Candy Sky — ściąga dla generatorów krain

Status: notatka robocza (15.12.2026) do szkicu Pustyni; zasady spisane z `swiat/biomy/styl_candy.py` + `styl_candy.json`,
`swiat/las_jasny/` (README, `generuj.py`, `detale.py`, obrazy `podglad/przed_po.jpg`, `po.jpg`),
`swiat/biomy/podglad/pas_przed_po.jpg`, `swiat/miasteczko_bazar/styl_jasny.json` i `swiat/biomy/przycinarka.py`.
Wzór użycia: `swiat/pustynia_pas/` (pierwsza kraina rysowana od razu w tym stylu).

## Jak wygląda
- **Jasno i czysto.** Materiał `SmoothPlastic`, czyste kolory, żadnych faktur i ciemnych obwódek (obrys klocków zdjęty
  11.12). `Neon` tylko tam, gdzie ma prowadzić wzrok (romb przybycia, oczy posągów, kryształy, lampiony) — do 300.
- **Paleta.** Pastele o jasności ≥ 0,55; „nic szarego” i nic beżowo-burego. Ciemne („tusz”) zastępuje ciepły brąz
  `6B4220` / `A8702F`. Zieleń jasna, w stronę żółtej trawy. Grunt o ton ciemniejszy niż niebo, ścieżka kremowa
  i wyraźnie jaśniejsza od gruntu — z ciemniejszym obrzeżem, bo jasne na jasnym ginie na telefonie.
- **Kształty okrągłe.** Korony, krzaki i czapy to kule (wysoka korona = dwie kule), pnie i trzony walce, skały
  z warstw. Kanciaste „kępki” zastąpiły kępy trawy z 3–5 źdźbeł (kliny narożne, najwyższe pośrodku).
- **Dużo małych, kolorowych rzeczy.** Na próbkę 216 st lasu: do 7 grzybków, 18 kęp kwiatów, 6 krzaków z jagodami,
  48 kęp trawy; do tego kamyki przy krawędzi ścieżki, lampiony parami, sznury proporczyków (flagi `FF8FC0`, `FFD34D`,
  `B48CFF`, `FFFFFF`, `FF7A5C`, `7FD3FF`), deski i mostki z poręczami. Paweł: mniej kamyków na trawie.
- **Paski i kropki jak cukierki** (namioty, słupki, balon), „bita śmietana” na szczytach, kremowe gzymsy.

## Czego unikać
- Ciemnych pierścieni u stóp roślin, czarnych otworów nor (brąz zamiast czerni), odblasków „Blik” na wodzie.
- Faktur starego lasu (`faktury.naloz`), materiałów innych niż gładki i Neon.
- Dużych jednolitych płaszczyzn bez drobiazgu oraz kanciastych koron i krzaków.
- Wysokich rzeczy na placach walki, na ścieżce, w otwarciach przejść i na torze kamery (zasady pasa, niżej).

## Co robi przycinarka i styl, a co generator
- **`styl_candy.zastosuj` (dokładka do starych map, uruchamia ją przycinarka na krótkiej mapie):** przemalowuje kolory
  mapą jasnego miasteczka i `styl_jasny.auto`, zamienia bloki `Korona*` / `Krzak*` / `Czapa*` na kule, dokłada detale
  po nazwach części (`las_jasny/detale.py`) i rekwizyty (`las_jasny/generuj.py`), ma poprawki barw na krainę.
  Części nie przesuwa; nowe, które łamią zasady pasa, usuwa. Działa tylko dla krain wpisanych w `styl_candy.json`.
- **Przycinarka:** zostawia odcinki `zostaw` (przybycie, pierwszy kojec każdej przegrody, leże, arena, brama), resztę
  odrzuca, ściska pas w poprzek (×0,826) i odsuwa drobiazgi od placów. Części „osiowe” dłuższe niż 20 st wzdłuż pasa
  przycina — walec albo kula po takim przycięciu przestaje być okrągła.
- **Generator nowej krainy (wzór: Pustynia):** od razu gotowe kolory własnej palety, kule i walce, materiał gładki;
  na koniec `wykoncz_candy` (materiał + przemalowanie rzeczy pożyczonych). Duże krążki i walce obracać lekko wokół
  pionu (wtedy przycinarka je przesuwa, nie ściska). Układ pasa co do studa = poprzednia kraina + 940, ważne rzeczy
  w odcinkach `zostaw`. Nazwy części: woda ma nazwy z `WODA_NAZWY` (bez kolizji), płyta to pierwsza część
  `Teren/Grunt`.

## Budżet i zasady pasa (sprawdza `sprawdz.py`)
- Ok. 9 000 części w długim projekcie (twardo 12 000), ok. 4 900–5 200 w krótkiej mapie; kolizja ≤ 25 % części;
  półprzezroczyste ≤ 30. Kule: styl potrzebuje ich dużo (Pustynia 3 406 po poprawkach struktur, wcześniej 3 992) — do zmierzenia na telefonie.
- Plac walki: nic wyższego niż 1,6 w promieniu 12 od węzła; ścieżka: nic na wys. 0,6–7; otwarcie przejścia: nic
  powyżej jego progu aż do 12; pętla potworów: 2 st luzu; tor kamery: 2 st luzu; części w |v| ≤ 90, spód ≥ −4.
- Grunt płaski (wierzch 0), różne kolory na płaszczyznach co najmniej 0,02 od siebie (migotanie).
