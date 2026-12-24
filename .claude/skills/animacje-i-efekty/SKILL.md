---
name: animacje-i-efekty
description: Animacje i efekty w Roblox w stylu Candy Sky (BLOCKY & CRYCKET) — klipy petów i postaci (zamach, zgniecenie, zawis, mruganie), efekty rzadkości (cząstki, smugi, fale, słup światła, wyrastające kryształy), rytm „zbieranie → szczyt → gaśnięcie”, drabina rzadkości, efekty walki (zamach, pocisk, trafienie, zatrzymanie klatki, drgnięcie kamery), budżet na telefony i podgląd klatka po klatce w Studio bez Play. Użyj ZAWSZE, gdy robisz albo poprawiasz animację, klip, popis, efekt, VFX, szkic efektu, efekt z promptu lub arkusza klatek, ParticleEmitter, Beam, Trail, smugę, bloom, poświatę, falę, wybuch, aurę, efekt epicki lub legendarny, wyklucie, ulepszenie, nagrodę, umiejętność, cios, pocisk, trafienie albo walkę — także gdy ktoś mówi „ożyw to”, „dodaj efekty”, „ma wyglądać mega”, „nudne”, „sztywne”, „pety”, „juice”.
---

# Animacje i efekty (BLOCKY & CRYCKET)

Wypracowane 15.12.2026 na piętnastu petach (polecenia Pawła). Wzorcowe pliki:
- `swiat/postacie/pety_lasu_candy.py`, `pety_bagna_candy.py`, `pety_dzungli_candy.py` — bryły, kości i klipy (jedno źródło);
- `swiat/pety_proba/zrodla/EfektyPetow.luau` — motywy efektów (`swietliki`, `krysztaly`, `ogniki`, `runy`, `przyplyw`, `dzungla`);
- `swiat/pety_proba/podglad_candy.py`, `plansza_klipow.py` — podgląd w Edit; `testy/proba_efektow.py` — próba w Play; `testy/film_petow.py` — filmy petów z Play.

**Walka i umiejętności** (zamach, pocisk, trafienie, zatrzymanie klatki, kamera): [references/walka.md](references/walka.md) — przeczytaj przed każdym efektem walki.
**Płynność, warstwy, smugi, światło i pętla** (założenia Pawła z 24.12.2026): [references/plynny-efekt.md](references/plynny-efekt.md) — przeczytaj przed każdym nowym efektem i przed efektem z promptu albo arkusza klatek.
Przepisy z liczbami: [references/przepisy-roblox.md](references/przepisy-roblox.md). Źródła: [references/zrodla.md](references/zrodla.md).

## Czego chcą ludzie
- **Bez kolczastych gwiazdek i rozbłysków** (Paweł: „zrezygnujmy z tego rozbłysku śmiesznego gwiazdki”). Zamiast nich: miękkie światło, fale, iskry, słup światła, konfetti albo liście od Epic wzwyż.
  Na arkuszu Pawła z 24.12 są za to obrysowane gwiazdki o zaokrąglonych rogach i miękkie światełka. Rób je, gdy pokazuje je arkusz; kolczasty rozbłysk zamiast szczytu dalej odpada.
- **Drabina rzadkości** (Paweł 29.11: „legendarne lepsze, epickie mniejsze, pozostałe tylko niezbędne animacje ruchu”):

| Rzadkość | Ruch | Efekt stały | Popis |
|---|---|---|---|
| Common, Uncommon, Rare | pełny komplet + „psota” (gest z charakterem) | brak | brak |
| Epic | + „popis” | łuna, 1–2 drobne motywy | 1 fala, błysk, rój (do ok. 20 cząstek) |
| Legendary | + „popis” | łuna z pierścieniem, orbity ze wstęgami, ślad w marszu | 2 fale, słup, rzeczy wyrastające z ziemi, konfetti |

- **Efekt opowiada, kim jest pet.** Najpierw jedno zdanie („sowa woła świetliki”, „jelonek budzi las”), potem cząstki. Krąg i kulki w kolorze rzadkości to za mało.

## Jak efekt ma się zachowywać (prompt Pawła, 24.12.2026)
1. **Żyje w każdej klatce.** Każdy element ma własny tor, tempo i chwilę startu. Nic nie stoi i nic nie powtarza się identycznie.
2. **Ruch jest ciągły.** Miękkie przyspieszanie i hamowanie, bez drżenia, migotania i teleportów.
3. **Warstwy mają głębię.** Poświata, kształt główny, linie ruchu, obiekty 3D, iskry, ziemia, światło — każda w innym tempie.
4. **Szybkie rzeczy ciągną miękkie smugi**, które zwężają się i gasną.
5. **Elementy reagują na siebie.** Łuk porywa gwiazdki, wybuch je rozrzuca. Ten sam obiekt przechodzi przez wszystkie fazy.
6. **Światło i bloom idą za energią** i mają szczyt razem z trafieniem.
7. **Pętla nie ma szwu**, a kamera nie udaje ruchu.
8. **Jakość ruchu jest ważniejsza niż liczba cząstek.**

Sposób: cały efekt to funkcja czasu `ustaw(t)`, a nie zmiany dodawane co klatkę. Szczegóły i wzór kodu: [references/plynny-efekt.md](references/plynny-efekt.md).

## Kolejność pracy
1. Zdanie o postaci i jeden kadr szczytu. Wzorem wyglądu jest ikona 2D, którą widzi gracz.
2. **Klip bez efektów.** Jeśli sam ruch nie jest fajny, efekt go nie uratuje.
3. Oś czasu efektu na prostych kształtach: kiedy zbiera, kiedy szczyt, kiedy znika. Chwila szczytu to ułamek klipu i stoi w danych (`uderzenie`).
4. Kolor i tekstura, na końcu dodatki. Potem odejmij jedną rzecz.
5. Podgląd w Edit → poprawki → testy → wdrożenie → próba w Play → raport.

## Rytm efektu
- **Zbieranie** 0,4–0,9 s: smugi lecą do środka, coraz gęściej, orbity się zacieśniają. Ok. 0,15 s **ciszy** tuż przed szczytem.
- **Szczyt** 0,05–0,1 s: błysk, pierwsza fala, wybicie w klipie. Wszystko w tej samej klatce co uderzenie ciała.
- **Gaśnięcie** 0,5–1,8 s: warstwy znikają po kolei (błysk 0,3 s → fala 0,6 s → słup 0,75 s → iskry 1,3 s → kryształy 1,75 s → liście 2 s).
- Nigdy liniowo. Rozszerzanie: `1-(1-x)^4`. Znikanie: `x^3`. Wyrastanie: z przestrzeleniem (`sprezyscie`). Druga fala 0,12 s po pierwszej.
- Efekt stały pulsuje wolniej niż 60 razy na minutę, szybciej wygląda nerwowo.

## Ruch postaci
- Zamach w przeciwną stronę → szybkie wybicie → **zawis** na szczycie (dwa klucze blisko siebie) → szybki spadek → wgniecenie → odbicie → spokój.
- **Nasz rig nie ma skali w klipach.** Zgniecenie robi się przez nakładanie kości: głowa wjeżdża w tułów, ręce na boki. Nie opuszczaj i nie pochylaj mocno tułowia ze stopami, bo stopy wejdą w ziemię.
- Pet, który siedzi w spoczynku, musi w marszu wstać: samo machanie łapami wygląda jak jazda na siedząco (lis, 15.12). Sposób: kość `Zad` z bryłą schowaną w tułowiu, w klipie `chod` cofnięta razem z tylnymi łapami i ogonem. Marsz oglądaj z boku.
- Części luźne (uszy, kapelusz, latarenka, ogon, peleryna) spóźniają się o 2–4 klatki i przechodzą poza cel.
- **Mruganie** ożywia najtaniej: kość `Powieki` schowana w głowie wyjeżdża o `MRUG` wzdłuż Z. Pozycję schowaną licz od **zamkniętego** oka minus `MRUG` w Z, nie wzdłuż normalnej (inaczej powieka trafia obok oka).
- Pętla: całkowita liczba cykli, pierwsza klatka równa ostatniej. Pełny obrót kończ na 360°.
- Ta sama sztuczka działa dla otwartej paszczy (jaguarek: kość `Paszcza`), a odwrócona dla śpiocha (leniwiec: powieki w spoczynku zamknięte, klip je cofa).
- Najmocniejsze gesty biorą się z rekwizytu postaci: dach latarni odlatuje, okulary zjeżdżają, posążek rozpada się na kości. Daj rekwizytowi własną kość.
- Na szczycie popisu twarz ma być przodem i odsłonięta: obrót rób po szczycie, a ręce prowadź obok głowy.
- Klip dla niskich rzadkości nazywaj `psota`, nie `popis`: scenka jajka traktuje `popis` jako znak rzadkiego peta.

## Pułapki, które już nas kosztowały
- **Wybielanie.** W jasnym dniu `LightEmission = 1` zamienia każdy kolor w biel. Używaj nasyconych barw i emisji ok. 0,1; pełne 1 tylko dla krótkiego błysku. Neon na jasnym tle też wychodzi biały: na kryształy lepszy `SmoothPlastic` w dwóch odcieniach.
- **Blade kolory modelu.** Światło gry rozjaśnia wszystko, więc barwy brył bierz ciemniejsze i bardziej nasycone niż na ikonie. Oczy bez odblasku (`polysk` odbija niebo i robi szum).
- **Fala na ziemi:** nie cząstka, tylko płytka z `Decal` na górnej ścianie. Cząstka leżąca płasko miała limit rozmiaru i była ledwo widoczna.
- **Smuga wzdłuż lotu:** `Orientation = VelocityParallel` i **ujemny** `Squash` (−1). Dodatni spłaszcza w poprzek.
- **Błysk ze środka:** emiter na `Attachment`. Emiter na części losuje miejsce w jej objętości.
- **Podgląd w Edit kłamie w dwóch sprawach:** nie pokazał emiterów ciągłych (`Rate`), a cząstki były mniejsze niż w Play. Rozmiar cząstek zatwierdzaj dopiero w Play.
- **Napis nad postacią rób w `ScreenGui`**, z pozycją liczoną co klatkę ze świata (wzór: `przyklej` w `src/client/AwansEfekt.luau`). `BillboardGui` nie wychodzi na zrzutach ani filmach z Play, więc test przechodzi, a napisu nikt nie widział. W próbie sprawdzaj rozmiar i miejsce napisu na ekranie, nie samo istnienie (awans, 23.12).
- **Wydanie w toku.** Gdy `Workspace/PetyProba` ma atrybut `Publikacja`, ktoś właśnie publikuje grę. Nie wgrywaj skryptów prób i od razu usuń swój podgląd z `Workspace`, bo poszedłby do graczy. Poczekaj na powrót wersji do prób (`tools/publikacja_bc.py --stan`).
- **Krata i łuski z płaskich bloków** odstają rogami na małej kuli. Bok poletka do ok. 1/5 średnicy, więcej rzędów, `wysun` −0,1.
- **Tło efektu w barwach mapy znika.** Zielone drzewo w Lesie i piaskowa piramida na Pustyni były w Play niewidoczne, choć na podglądzie wyglądały dobrze. Weź barwę, której w tej krainie nie ma (różowe drzewo, niebieska piramida).
- **Przygaszanie świata filtrem** (`ColorCorrectionEffect`) do 70% robi szarą mgłę także na efekcie. Zostaw ok. 80% i podnieś `Saturation` i `Contrast` do 0,1–0,2. Złota łuna przed tłem też działa jak mgła — daj ją za tło.
- **Kolor rzadkości mieszany z barwą dopełniającą** (złoto na błękicie, złoto na fiolecie) daje szarość albo brąz. Zmieniaj wybrane bryły w całości, nie wszystkie po trochu.
- **`Beam` widać w Edit, a w Play znika.** `SetTextureOffset` ginie po ponownym włączeniu `Enabled`: ustawiaj go przy każdym włączeniu. Bloom w Play też jest mocniejszy (szkic ataku, 24.12).
- **Efekt zasłania postać.** Na szczycie sylwetka ma być czytelna. Liście i błysk trzeba było zmniejszyć o połowę.

## Budżet (telefony)
- Stale do ok. 10 cząstek/s na peta, popis do ok. 60 cząstek naraz, najwyżej 1–2 lampki bez cieni, pet do 150 części.
- Wszystko u klienta, części zakotwiczone, bez kolizji i zapytań. Pula części budowana raz, w ruchu tylko `CFrame`, `Size` i przezroczystość. Nie zmieniaj właściwości emitera co klatkę.
- Dalej niż `zasieg` (110 studów) efekt się wyłącza.
- Grafiki: najpierw wbudowane `rbxasset://textures/particles/…` i już wgrane z `assets/manifest.json`. Nowe wgranie wymaga „tak” człowieka.

## Nowy motyw peta
1. Napisz funkcję motywu w `EfektyPetow.luau` (`podstawa(...)` daje łunę, dwie fale, błysk i zbieranie) i dopisz ją do `MOTYWY`.
2. W `ustawienia.json` → `efekty_rzadkosci.pety.<id>`: `motyw` i `uderzenie` (klatka uderzenia / długość klipu).
3. Sprawdź:
```
python -B swiat/pety_proba/dane_petow.py
python -B swiat/pety_proba/podglad_candy.py --jajko bagno                    # piątka jednego jajka: las | bagno | dzungla
python -B swiat/pety_proba/podglad_candy.py --pasek <id>:popis                # klip, 8 klatek
python -B swiat/pety_proba/podglad_candy.py --efekt <id>:popis --odstep 10    # efekt w kilku chwilach
python -B swiat/pety_proba/zbuduj.py --sucho && python -B swiat/pety_proba/testy/test_petow.py
python -B swiat/pety_proba/zbuduj.py --skrypty                                # Studio w Edit
python -B swiat/pety_proba/testy/proba_efektow.py <folder poza repo> bagno    # Play: tylko gdy nikt nie gra
python -B swiat/pety_proba/testy/film_petow.py <folder poza repo> bagno       # filmy; okno Studio w tle daje ok. 15 kl./s
python -B swiat/pety_proba/podglad_candy.py --usun                            # podgląd nie może zostać w Workspace
```
Luau musi przejść nasz parser: bez `...` na poziomie pliku i bez rzutowania `::`.

## Zanim powiesz „gotowe”
- [ ] Sam klip, bez efektu, ma zamach, zawis i lądowanie.
- [ ] Na szczycie widać twarz postaci.
- [ ] Kolory są widoczne na trawie **i** na jasnym bruku.
- [ ] Legendarny jest wyraźnie mocniejszy od epickiego.
- [ ] Żaden element nie stoi, nie skacze i nie pojawia się nagle; szew pętli sprawdzony.
- [ ] Obejrzane w Play: stanie, popis, marsz. Konsola bez błędów.
- [ ] Wiadomo, jak to cofnąć.
