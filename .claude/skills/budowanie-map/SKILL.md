---
name: budowanie-map
description: Budowanie i dopracowywanie map z brył (pasy krain, czesci.json) w stylu Candy Sky — kompozycja pasa czytelna z kamery gracza na telefonie (landmark na strefę, prowadzenie wzroku do bramy, trzy plany, rytm gęsto/pusto, jasność stref), przepisy na struktury z naszych kształtów (piramida schodkowa z gzymsami i lukrem, łuk skalny z segmentów, mesa/butte/hoodoo w 5 wariantach, zagroda walki z obrzeżem, brama, posąg, kępy roślin), antywzorce, budżet części na telefon i sprawdzanie na zbliżeniach. Użyj ZAWSZE, gdy budujesz albo poprawiasz mapę, pas, krainę, strefę, kulisy, tło, budynek, piramidę, łuk, bramę, posąg, skały, mesy, zagrodę, plac walki, landmark, punkt orientacyjny, generator `swiat/*_pas/` — także gdy ktoś mówi „dopracuj mapę”, „ładniejsze struktury”, „płaskie”, „nudne kulisy”, „za jasne”, „nie widać”, „poprawki Pustyni”.
---

# Budowanie map z brył (BLOCKY & CRYCKET)

Mapy pasów krain to listy brył w `swiat/<pas>/czesci.json` (Block, Ball, Cylinder, Wedge, CornerWedge — geometria:
`panel/luau/KSZTALTY.md`), składane kodem przez `swiat/biblioteka/scena.py`. Wzór pasa w stylu Candy Sky:
`swiat/pustynia_pas/` (README + `STYL_CANDY.md` — **ściąga stylu: paleta, materiały, czego unikać; tu jej nie powtarzamy**).
Ten skill mówi, **jak z tych brył zrobić ładne, czytelne struktury i dobrze złożony pas**.

Przed pracą: CLAUDE.md (praca.py — rejestr pracy z obszarem `swiat/<pas>/`, status `propozycja`, raport w panelu po
wdrożeniu). Przepisy z liczbami: `references/przepisy.md`. Narzędzia: `skrypty/zblizenie.py`, `skrypty/kontrast.py`.

## 1. Kompozycja pasa — z oczu gracza na telefonie

Kamera gracza: ok. 5,5–6 st nad gruntem, za plecami, patrzy wzdłuż Traktu; ekran telefonu jest mały i szeroki. Co nie
czyta się w tym kadrze w 1 s, nie istnieje.

- **Jeden landmark na strefę** (piramida, łuk, iglica, olbrzym, klepsydra) — unikalna sylwetka, której nie powtarza nic
  innego w pasie. Widoczny **z wejścia do strefy** (sprawdź zbliżeniem z u wejścia). Landmark w kulisach potrzebuje
  „okna” — w stożku od Traktu do niego nic wyższego niż połowa jego wysokości — i ramy z dwóch niższych brył.
- **Pokaż – schowaj – pokaż bliżej.** Landmark następnej strefy widać zza bieżącej, potem znika za łukiem/skałą i wraca
  z bliska. Brama do kolejnej krainy to „weenie” całego pasa: najwyższa w ostatniej strefie, w jej kolorach zapowiedź
  następnej krainy.
- **Prowadzenie wzroku do bramy:** ścieżka jaśniejsza od gruntu z ciemniejszym obrzeżem, przy niej rytm lampionów /
  słupków / kęp (okruszki), łuki i bramy jako ramy kadru z landmarkiem w środku, proporczyki i latawce nad ścieżką.
  Ruch (latawce, ptaki, ruchome efekty) w stronę bramy też ciągnie wzrok.
- **Trzy plany, każdy innym językiem:**
  - przód (pole gry + skraj kulis): najwięcej detalu, ciepłe, nasycone pastele, małe rzeczy w skali gracza;
  - środek (drugi rząd kulis): średnie bryły, mniej drobiazgu, sylwetki wyraźne;
  - tło (|v| 66–80 i dalekie tło): same sylwetki, jaśniejsze i mniej nasycone (perspektywa powietrzna: `mgla(s, kolor, t≈0,3)` z `swiat/pustynia_pas/struktury.py` — `ton` przyciemnia, nie rozjaśnia),
    bez cienia i kolizji.
- **Rytm gęsto–pusto.** Na każde 2–3 gęste miejsca jedno „oddechowe” (czysty grunt, nisko). Pusta przestrzeń jest
  częścią kompozycji — bez niej detal się zlewa. Detal skupiaj **przy ścieżce, przejściach i landmarkach**, nie
  równomiernie (równy krok = siatka).
- **Jasność i kolor stref.** Każda strefa ma rozpoznawalny kolor gruntu i 2 dominujące kolory brył; sąsiednie strefy
  różnią się odcieniem albo ΔL* ≥ 5. Ścieżka ↔ grunt ΔL* ≥ 8 (inaczej obrzeże ΔL* ≥ 15 z obu stron) — sprawdź
  `skrypty/kontrast.py`. Najjaśniejsze i najbardziej kontrastowe ma być to, dokąd ma patrzeć gracz, nie grunt.
- **Hierarchia kształtów duży–średni–mały** (≈ 1 : 0,6 : 0,35) w każdej grupie brył; grupy po 3 albo 5, w trójkąt, nie
  w szereg równoległy do Traktu. Unikaj długich prostych linii i kątów 90° w sylwetkach kulis — łuki, uskoki, nawisy.
- **Kształt mówi, co wolno:** okrągłe/miękkie = bezpieczne, ozdobne; kanciaste płaskie = do wejścia (schody, podesty,
  posadzka). Pole walki czyste i płaskie, granica czytelna (obrzeże), nic nie udaje przejścia, którego nie ma.

## 2. Przepisy (skrót — szczegóły i kod w `references/przepisy.md`)

| Struktura | Najważniejsze liczby | Części |
|---|---|---|
| Klocki: fazka (4 kliny + 4 kliny narożne), wspornik pod nawisem (klin `rot=(180,0,0)`), lukier (kula + sopel), pralinki | gzyms 0,4–0,6 grub., +0,45–0,6 nawisu; krople d 0,7–1,4 tylko od strony ścieżki | 1–8 |
| **Piramida schodkowa Candy** | 5 stopni, podest **≥ 0,7 × wys. stopnia**, wys. ≈ 0,75 × bok; gzymsy, schody z balustradą, portal, świątynka-wisienka z 1 Neonem | 60–85 |
| **Łuk skalny z segmentów** | półelipsa, wznios/rozpiętość **0,3–0,5**, 7–11 segmentów wydłużonych na styk o g/2·tg(Δφ/2); grubość stopa → zwornik 3,6 → 2,4; polewa + lukier; stopy wrastają w nierówne filary | ≈ 45 |
| **Mesa / butte / hoodoo** | 5 wariantów: stół (szer ≥ 1,5 × wys, obrys „fasolka”), butte-schodki (ściana–półka), hoodoo-grzyb (czapa ×1,4–1,8, grupy 3–5), mesa rozłupana, skała z nawisem | 4–14 |
| **Zagroda / plac walki** | r 0–12 czysto ≤ 0,35; 12–22 kępy ≤ 1,6; brzeg = 3 krążki schodkowo + pralinki z przerwami na Trakt; poza brzegiem płotek i znak zagrody 5–9 wys. | 60–70 |
| **Brama krainy** | najwyższa w strefie (12–20), pylony z cokołem i głowicą, łuk a 6–8, skrzydła murku, za nią kolory następnej krainy | 60–100 |
| **Posąg** | 2–3 × gracz, cokół 2-stopniowy, 6–12 dużych brył, oczy Neon, twarzą do ścieżki, para nie-kopia | 25–40 |
| **Kępy** | 3 albo 5 sztuk (1 wysoka + średnie + niskie) w trójkąt; przy stykach brył z gruntem i przy ścieżce | 3–8 |

Zasady wspólne: bryły zachodzą na siebie 0,1–0,3 (bez szczelin), różnokolorowe ściany w jednej płaszczyźnie ≥ 0,02 od
siebie, dolna bryła zanurzona 0,4 w grunt + kępa/kamyk przy stopie, duże krążki i walce obrócone 8–80° wokół pionu
(przycinarka ich nie ściska). Kolizja tylko dolnych brył przy polu gry; tło bez kolizji i cienia.

## 3. Antywzorce (widać je w szkicu Pustyni 15.12)

- **Płaskie placki:** zagroda/polanka jako cienki krążek bez grubości krawędzi i bez obrzeża — naklejka na piasku.
- **Identyczne wieże w rzędzie:** ten sam typ mesy co kilka st przez cały pas, wszystkie w osi, cała tęcza warstw
  w każdej. Linia nieba jak grzebień.
- **Łuk-deska:** wznios < 0,2 rozpiętości — z oczu gracza to most, nie łuk.
- **Piramida-wieża:** stopnie wysokie, podesty wąskie — stos pudełek. Albo landmark schowany za kulisami.
- **Biały grunt bez kontrastu:** ścieżka i grunt o ΔL* < 5 (Whirl Flats: `pu_trakt` 95,6 vs `pu_sol` 94,8 → ΔL* 0,8).
- **Za dużo kul:** wszystko z kul (kamyki, korony, kaktusy, krople, czapy) — tracą się kanty, które dają skalę i rytm.
  Kule na akcenty i rośliny, bloki/kliny na skały i architekturę (dziś Pustynia: 3 992 kul, 6 klinów).
- **Detal zasłaniający walkę:** coś wyższego niż 1,6 w r 12 od węzła, na ścieżce (0,6–7), w otwarciu przejścia, na
  torze kamery — `sprawdz.py` to zatrzyma, ale planuj to od początku.
- **Równomierny rozrzut:** drobiazg „co krok” bez skupisk i przerw — szum zamiast kompozycji.
- **Neon wszędzie:** Neon tylko tam, dokąd ma patrzeć gracz (≤ 300 na pas, ok. 2–4 na landmark).

## 4. Budżet na telefon

- **Nasze liczby:** pasy mają 8,6–9,3 tys. części (Pustynia 9 348: kulisy 37 %, ozdoby 19 %, detale 13 %, teren 5 %),
  cel ok. 9 000, twardo 12 000 (`generuj.LIMIT`), po przycinarce w krótkiej mapie ok. 4,9–5,2 tys. Społeczność Roblox
  podaje 10–13 tys. części jako próg ostrożności dla słabych telefonów — liczy się też pamięć i trójkąty, nie tylko liczba.
- **Na jedną strefę** (przegroda z kojcami ≈ 130–200 st) ok. 1 200–1 600 części; landmark 40–120; zagroda 60–70; odcinek
  kulis 64 st (obie strony) dziś ok. 240, sufit ok. 300. Gdy coś dodajesz, zdejmij gdzie indziej (najpierw drobiazg w kulisach daleko
  od ścieżki).
- **Kule:** sufit Pustyni 4 500 — wydajność na telefonie **niezmierzona**; w tle i drugim rzędzie zamieniaj kule na walce
  i bloki. Półprzezroczyste ≤ 30 (nakładanie przezroczystości jest drogie), Neon ≤ 300.
- **Streaming:** kulisy i tło w grupach co 64 st (`Kulisy/<Strona>/O_nn`) — jeden Model = jedna jednostka streamingu,
  nie mieszaj w grupie rzeczy z odległych miejsc. Obecnie `LevelOfDetail = StreamingMesh`; Roblox zaleca dziś **SLIM**
  w miejsce StreamingMesh (wymaga `StreamingEnabled`) — do decyzji przy budowie, nie zmieniaj sam w Studio.
- **Taniej, nie biedniej:** ten sam kształt i materiał w różnych rozmiarach/obrotach/kolorach renderuje się tanio
  (instancing); materiał `SmoothPlastic`; `cien=False` na płaskich łatach, tle i drobiazgu.

## 5. Jak sprawdzać

1. `python -B swiat/<pas>/generuj.py` → `python -B swiat/<pas>/sprawdz.py` (0 błędów, budżet, zasady pasa).
2. **Zbliżenie struktury** z oczu gracza i z ukosa (rysunek Pillow, nie wygląd z Roblox; walce rysuje jako wielokąty):
   `python -B .claude/skills/budowanie-map/skrypty/zblizenie.py --pas pustynia_pas --u 3262 --cel 3330 --wyj <scratchpad>/luk.jpg`
   (z ukosa: `--wys 30 --v -20 --cel-v -62`). Patrz: czy sylwetka czyta się w małym obrazku, czy jest okno na landmark.
3. **Kontrast:** `python -B .claude/skills/budowanie-map/skrypty/kontrast.py --paleta swiat.pustynia_pas.kontekst:KOLORY_PUSTYNI pu_trakt:pu_sol`.
4. **Plansza:** `python -B swiat/<pas>/podglad.py` (rzut z góry + 6 ujęć → `podglad/plansza.jpg`) — jedna plansza na
   poprawkę, obejrzana raz; porównanie przed/po na jednej planszy.
5. Po budowie w Studio: zrzuty z tych samych kamer `python tools/studio_zrzuty.py swiat/<pas>/ujecia_swiat.json --wyj <folder>`
   (prawdziwe światło, cienie, gładkie kule) i raport w panelu (skill `panel`). Ocena wydajności tylko na telefonie (F9:
   pamięć), nie w emulatorze Studio.

Lista kontrolna przed oddaniem: landmark widać z wejścia do strefy · ścieżka odcina się od gruntu · żadne dwie sąsiednie
bryły kulis nie są tym samym wariantem · zagrody mają grubą krawędź i obrzeże z przerwami · pole walki czyste ·
budżet strefy dotrzymany · `sprawdz.py` 0 błędów.

## 6. Lekcje z budowy w Studio (Pustynia, 16.12.2026)

- **Pastele z podglądu bieleją w grze.** Oświetlenie miejsca mocno rozjaśnia kolory. Przyjęte krainy mają medianę
  nasycenia ok. 0,6 i jasności ok. 0,75; projekt z 0,37 i 0,96 wyszedł prawie biały. Na końcu generatora puść
  `generuj.kolor_pod_swiatlo` (żółcie słabiej, bo przyciemnione robią się musztardowe) i porównaj zrzut ze Studio.
- **Ścieżka po przycięciu ma schodki**, gdy przesuwa się tylko środek odcinka. Wpisz nazwy jej części w `wstegi`
  (`swiat/biomy/wymiary_pasa.json`), trzymaj stałą szerokość i prowadź ścieżkę w osi na brzegach cięć.
- **Bez dalekiego tła pas wygląda jak makieta na stole.** Wzór: `swiat/pustynia_pas/tlo.py` (ok. 420 części, trzy plany,
  zapowiedź następnej krainy za bramą). Góry za bramą dają cel na końcu ścieżki.
- **Nie stawiaj mapy pod nazwą, której szuka serwer poprzedniej krainy** (`nastepny.mapa`), dopóki nie ma potworów:
  brama sama się na nią otworzy.

- **Migotanie („prześwity”):** dwie płaskie powierzchnie w różnych kolorach muszą się różnić o co najmniej 0,05 st. Skracanie mapy zsuwa warstwy na siebie, więc sprawdzaj krótką mapę: `python -B swiat/biomy/migotanie.py <czesci.json> --lista 20`.
- **Mostek ma być wypukły** i stać nad prawdziwym korytem (płyta gruntu przecięta, dno −0,85 z kolizją). Najazd nie może wejść w koło walki, a ścieżka ma dobijać do mostka w osi.
- **Jedna strefa = jeden pomysł** czytelny bez opisu (pole kryształów). Gdy człowiek pyta „co to jest?”, usuwaj rodzaje ozdób, nie dodawaj nowych.
- **Start krainy obejrzyj też w lewo, w prawo i za siebie.** Widok do przodu nie pokaże pustych boków ani resztek poprzedniej krainy.

## Źródła

- Roblox Creator Hub — Environmental art: greybox (szerokości przejść ≥ 10 st, znaczniki orientacji kolorem, test awatarem):
  https://create.roblox.com/docs/tutorials/curriculums/environmental-art/greybox-your-environment
- Roblox — Construct your world (różnicowanie powtarzalnych elementów, warstwowanie brył, usuwanie niewidocznej geometrii):
  https://create.roblox.com/docs/tutorials/curriculums/environmental-art/construct-your-world
- Roblox — Design for performance (variety z niewielu części przez skalę/obrót/nakładanie, przezroczystość tylko 0/1,
  streaming, test na słabym telefonie): https://create.roblox.com/docs/performance-optimization/design
- Roblox — Instance streaming (ModelStreamingMode, LevelOfDetail): https://create.roblox.com/docs/workspace/streaming ;
  SLIM: https://create.roblox.com/docs/workspace/streaming/slim
- DevForum — Map Design and Scene Building (plan landmarków przed assetami, niskie murki, akcenty koloru, warianty propsów):
  https://devforum.roblox.com/t/topic/709866/1
- DevForum — Building Curvature in Studio (segmenty łuków, sumy kątów, łączenia): https://devforum.roblox.com/t/building-curvature-in-studio/635127
- DevForum — liczba części na telefonie (opinie 10–13 tys.): https://devforum.roblox.com/t/whats-a-good-maximum-part-count-for-low-end-devices/1930430 ,
  https://devforum.roblox.com/t/what-is-a-good-amount-of-parts-for-roblox-game/157614
- DevForum — Part Instancing: https://devforum.roblox.com/t/part-instancing-pre-release-announcement/130333
- Unity — Level design basics (landmarki, leading lines, kontrast, okruszki, ruch): https://unity.com/blog/level-design-basics
- Landmarki: pokaż–schowaj–pokaż, kotwica przestrzenna: https://tancoque.design.blog/
- Frozenbyte wiki — Level Art: Composition (duży–średni–mały, miejsca oddechu, rytm, unikanie siatki i prostych linii):
  https://wiki.frozenbyte.com/index.php/Level_Art:_Composition
- 80.lv — środowiska Sky (sprawdzanie w skali szarości, grupy kolorów stref, detal przy ścieżce):
  https://80.lv/articles/how-to-design-emotional-game-environments-for-sky-children-of-the-light
- 80.lv — Defining environment language (kształt = co wolno, czytelna sylwetka): https://80.lv/articles/defining-environment-language-for-video-games/
- Kontrast i czytelność: https://gamedeveloper.com/design/how-to-reduce-visual-confusion-in-your-game
- Mesa/butte/hoodoo (proporcje, „cliff-and-bench”): https://www.nps.gov/subjects/geology/arid-landforms.htm ,
  https://en.wikipedia.org/wiki/Butte , https://en.wikipedia.org/wiki/Hoodoo_(geology)
