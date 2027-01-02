---
status: kanon
tags: [produkcja, decyzje]
---
# Rejestr decyzji

Tylko decyzje **✅ zatwierdzone** są obowiązujące. Zatwierdzonej decyzji się nie przepisuje: dodaje się nową, która ją **zastępuje**, i zostawia ślad.

Statusy: ✅ zatwierdzona · 🕓 do decyzji · 💡 propozycja · ❌ odrzucona · ♻️ zastąpiona · 🗃️ nieaktualna (zdjęta z kolejki: nie obowiązuje i nie czeka na drugi podpis)

Zatwierdza Karol albo Paweł — wystarczy decyzja jednego (D-030). Wiersz statusu niesie podpis `zdecydował: <imię> <data>`, a ślad trafia też do [[Dziennik zmian]].

---

### D-001 Obowiązkowy prefiks Style Lock
♻️ zastąpiona · styl · źródło: dokumentacja · zastąpiona przez D-027 (2026-11-13)
Każdy prompt 2D/UI zaczyna się od prefiksu z [[Style Lock]].

### D-002 Hybryda trzech estetyk
✅ zatwierdzona · styl · źródło: dokumentacja
Komiks/pop-art Shakes & Fidget + Roblox voxel/low-poly + pixel-art ikon. Zob. [[Kierunek artystyczny]].
Od 2026-11-13 część o pixel-arcie ikon i płaskim interfejsie zastępuje D-027; komiks/pop-art i voxel/low-poly obowiązują dalej.

### D-003 Projekty głównych postaci
✅ zatwierdzona · styl · źródło: dokumentacja
[[Rycerz]], [[Kot-Mag]], [[Pety]] (pies, slime, smok).

### D-004 Aktywna rozgrywka zamiast pasków czasu
✅ zatwierdzona · game design · źródło: dokumentacja
Misje w instancjonowanych mini-dungeonach (walka 3D lub clicker), bez biernego czekania.

### D-005 Priorytet: Faza 1 — Frontend
✅ zatwierdzona · roadmapa · źródło: dokumentacja
Najpierw logika UI, ViewportFrame postaci, ożywienie HUD. Bez restartu projektu i bez przeprojektowywania zatwierdzonych elementów.

### D-006 Mapowanie Rojo z `$ignoreUnknownInstances`
✅ zatwierdzona · technika · zaproponował: Claude Code · zdecydował: Karol 2026-11-13
Zob. [[Rojo i struktura projektu]]. Dotychczasowa zawartość `.rbxl` jest bezpieczna.
Uzasadnienie — Karol, 2026-11-13: zgoda w rozmowie z Claude Code po wyjaśnieniu, że to zasada techniczna (Rojo wgrywa kod z plików i nie kasuje w Studio tego, czego w plikach nie ma) i w kanonie gry nic nie zmienia.

### D-007 GUI z Figmy jako pliki `.model.json`
✅ zatwierdzona · technika · zaproponował: Claude Code · zdecydował: Karol Balucki 2026-11-13
Jedna ramka Figmy to jeden ScreenGui w `src/gui`, a logika w `src/client`. Zob. [[Pipeline Figma → Roblox]].

### D-008 Sejf Obsidian `B&C` jest mózgiem projektu
✅ zatwierdzona · narzędzia · 2026-11-11 · zdecydował: Game Director
Cała wiedza o projekcie żyje w tym sejfie. Pomysł dashboardu z agentami AI został porzucony. Zob. [[Jak prowadzimy sejf]].

### D-009 Karczma — poziomy misji i Energia
❌ odrzucona · game design · źródło: wcześniejsza specyfikacja · zdecydował: Karol Balucki 2026-11-13
Trzy misje: Łatwa / Średnia / Epicki Boss. Misje zużywają Energię odnawianą napitkiem. Kanon mówi tylko o trzech misjach. Zob. [[Karczma (Questy)]].
Uzasadnienie — Karol Balucki, 2026-11-13: Nie - będzie to duzo bardziej rozwinięte. Zostawiamy ten temat i dajemy go do omówienia na sesji długiej

### D-010 Fazy roadmapy 2–6
✅ zatwierdzona · roadmapa · źródło: master prompt · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-15
Zob. [[Roadmapa]].

### D-011 Pipeline assetów `/asset` i moduł `AssetIds`
✅ zatwierdzona · technika / grafika · 2026-11-12 · źródło: paczka `blocky-asset-pipeline` · zdecydował: Karol Balucki 2026-11-13
Nowe grafiki powstają przez skill `/asset`: Higgsfield → obróbka → Figma → akceptacja Game Directora → upload przez Roblox Open Cloud → wpis w manifeście. Zasady paczki: asset ID w kodzie gry tylko przez moduł `AssetIds` (nie wpisane na sztywno), zero tekstu w grafikach AI (napisy natywnie). Obecny [[HUD]] i [[Ekran ładowania]] mają ID wpisane na sztywno, a przyciski HUD mają wypalone napisy, więc przyjęcie decyzji oznacza ich przepięcie. Zob. [[Pipeline assetów]].
Powiązane: [[Narzędzia]], [[Style Lock]]

### D-012 Panel zespołu jako okno na sejf
✅ zatwierdzona · narzędzia · 2026-11-12 · zaproponował: Karol (przez Claude Code) · zdecydował: Karol Balucki 2026-11-13
Lokalny panel `panel/` pokazuje sejf (decyzje, zadania, roadmapę), raporty z wdrożeń z akceptacją, podgląd 3D mapy i agenta na subskrypcji Claude Code. Nie trzyma własnej kopii wiedzy, więc nie narusza D-008 — uściśla jej zdanie o porzuconym dashboardzie. Zob. [[Panel zespołu]], [[Pytania otwarte]] #11.

### D-013 Pętla bez czekania: walka od razu, liczniki tylko równolegle
❌ odrzucona · game design · 2026-11-12 · źródło: rozmowa 12.11 i rekomendacja Claude Code · zdecydował: Karol Balucki 2026-11-13
Quest zaczyna się walką (8–15 s), a rozgłos strefy podnosi nagrody. Długie liczniki (jajko, wyprawa najemnika, budowa) działają tylko w slotach równoległych. Rozwija D-004, nie zastępuje jej. Zob. [[Propozycje z rozmowy 2026-11-12]], [[Pytania otwarte]] #7.
Uzasadnienie — Karol Balucki, 2026-11-13: Dłuższa rozmowa

### D-014 MVP jednej pętli i test popytu przed rozbudową
❌ odrzucona · roadmapa · 2026-11-12 · źródło: [[Ocena potencjału gry]] · zdecydował: Karol Balucki 2026-11-13
Cztery tygodnie: plac → karczma → walka → łup → statystyki, jeden loch, pierwszy pet, pierwszy budynek twierdzy; publikacja i decyzja na podstawie danych (powroty następnego dnia 15–20%). Pełna twierdza, arena i gildie dopiero po tej bramce.
Uzasadnienie — Karol Balucki, 2026-11-13: Chcemy mieć zaimplemenotwane od razu przed pierwszym wypuszczeniem dużo więcej logik i połączeń

### D-015 Monetyzacja bez płatnej losowości
✅ zatwierdzona · monetyzacja · 2026-11-12 · źródło: [[Retencja i monetyzacja — co wolno i co działa]] · zdecydował: Karol Balucki 2026-11-13
Za Robuxy sprzedajemy wygodę, sloty, kosmetykę i VIP. Losowania (sklep, koło, jajka) tylko za walutę i tokeny zdobywane w grze. Bez symulowanego hazardu i bez cudzych marek w nazwach. Zob. [[Pytania otwarte]] #12.
Uzasadnienie — Karol Balucki, 2026-11-13: Okej, bez hazadu symulowanego. Docelowo chcemy żeby ta gra była dostępna dla najszerszego grona ludzi więc musimy się pozbyć wszelkich takich problemów regulacyjnych

### D-016 Hub na 16–20 graczy, walki liczone na serwerze
✅ zatwierdzona · technika · 2026-11-12 · źródło: [[Technika gry — serwery, światy, walki]] · zdecydował: Karol Balucki 2026-11-13
Serwer huba na 16–20 osób; wydarzenia „dla wszystkich” przez wspólny stan serwerów. Każdą walkę liczy serwer, a klient ją odtwarza (ekran 2D albo cutscenka 3D — po teście).
Od 2026-12-25 liczbę osób na serwerze (16–20) zastępuje D-351: najwyżej 10. Walki liczone na serwerze obowiązują dalej.
Uzasadnienie — Karol Balucki, 2026-11-13: Tak, ale decyzja definitywna padnie, że wszystlie walki będą 3D tak jak widzę w Roblox Studio po wciśnięciu "E" na arenie

### D-017 Mapy z klocków: jeden plik `czesci.json` dla Blendera, Studio i panelu
✅ zatwierdzona · technika / 3D · 2026-11-12 · zaproponował: Claude Code · zdecydował: Karol Balucki 2026-11-13
Zob. [[Klocki — Blender i Roblox]]. Demo: `Workspace/DemoLesnaBaza`.
Uzasadnienie — Karol Balucki, 2026-11-13: Odpowaiadałem już na to pytanie, gdy porównywaliśmy Blendera i Robloxa

### D-018 Styl UI: „bubbly cartoon” zamiast pixel-artu
❌ odrzucona · styl · 2026-11-12 · źródło: [[Styl UI gier Roblox]] · zdecydował: Karol Balucki 2026-11-13
Wdrożone grafiki HUD pasują do standardu Roblox, a przeczą zapisom o pixel-arcie i płaskim designie w [[Kierunek artystyczny]] i [[Style Lock]]. Propozycja: zaktualizować kanon do wdrożonego stylu, a napisy przenieść z grafik do tekstu. Dotyka D-001 i D-002, więc wymaga nowej decyzji, która je zastąpi. Zob. [[Pytania otwarte]] #10.
Uzasadnienie — Karol Balucki, 2026-11-13: Potrzebuje zobaczyć oba te style miasta jako zdjęcie na zywo. Nie jestem w stanie tak od razu odpowiedzieć któy styl będzie tym finalnym

### D-019 Myśl przewodnia v2: „krzywy montaż”
❌ odrzucona · game design · 2026-11-13 · źródło: [[Diagnoza pomysłu 2026-11-13]] i panel koncepcji (Claude Code u Karola) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Gra opisana jednym zdaniem o czynności — „Rozbij potwora na klocki, a kot złoży go krzywo, z błędem, który daje moc” — zamiast porównania do gry-inspiracji i listy czterech gatunków. Duet z logo staje się maskotkami (Crycket — kot składający potwory, Blocky — strażnik placu), a gracz gra własnym awatarem. Zmieniałaby [[Koncepcja i Core Loop]] i role z D-003 (wygląd postaci bez zmian). Zob. [[Myśl przewodnia v2]], [[Pytania otwarte]] #16.
Uzasadnienie — Karol Balucki, 2026-11-14: NIEAKTUALNE

### D-020 Pętla v2: BONK, banda i Album; dwa etapy z bramkami pomiaru
❌ odrzucona · game design / roadmapa · 2026-11-13 · źródło: [[Systemy gry v2]] · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Rdzeń: jeden przycisk BONK w otwartej strefie (wybity potwór przewraca stado), banda dobija, Finał, Album z jawnymi progami zamiast losowania; mini-dungeon z D-004 jako „Spiżarnia”. Budowa w dwóch etapach (A: rdzeń i pierwsze 10 minut, B: wersja do uczciwego pomiaru) z bramkami B0–B4. Rozwija D-013, zastępowałaby D-014. Zob. [[Karta ocen v2 i plan sprawdzenia]], [[Specyfikacja v2.1 — Krzywa Banda]].
Uzasadnienie — Karol Balucki, 2026-11-14: NIEAKTUALNE

### D-021 Gra bez alkoholu, bez losowych nagród i bez waluty za Robuxy
❌ odrzucona · zgodność / monetyzacja · 2026-11-13 · źródło: [[Diagnoza pomysłu 2026-11-13]] · zdecydował: Karol Balucki 2026-11-13
Roblox dopuszcza odniesienia do alkoholu tylko w grach 18+, więc karczma zostaje jadłodajnią („Zupa u Chochli”), a kufel — także w ikonie HUD i żartach ekranu ładowania — zastępuje kociołek. Żadnej losowej nagrody (także darmowej) i żadnej waluty kupowanej za Robuxy; waluty to Złoto i Magiczne Kryształy, Diamenty znikają. Zaostrza D-015; dotyczy pytań #6, #8, #12 i #19. Zob. [[Psychologia gracza v2]].
Uzasadnienie — Karol Balucki, 2026-11-13: Absolutnie, aż tak to nie. Musimy pozwalac kupować walutę w grze za Robuxy. Musimy my też jako twórcy na tym zarabiać. Musi być tutaj pewien kompromis

### D-022 Publiczność startowa 16+ i miękka premiera
❌ odrzucona · rynek / roadmapa · 2026-11-13 · źródło: [[Diagnoza pomysłu 2026-11-13]] · zdecydował: Karol Balucki 2026-11-13
Nową grę widzą najpierw tylko gracze 16+ ze sprawdzonym wiekiem, a młodsi dopiero po progu odtworzeń. Haczyk, miniatury i pierwszy test popytu projektujemy więc pod starszych graczy; grudzień to miękka premiera bez decyzji „zakończyć”, a decyzje zapadają na dwóch ważnych kohortach po Etapie B. Zob. [[Karta ocen v2 i plan sprawdzenia]], [[Pytania otwarte]] #18.
Uzasadnienie — Karol Balucki, 2026-11-13: NIE. Grę będą musieli zobaczyć wszyscy, nawet najmłodsi, dlatego staramy się tak, aby na przykład w karczmach nie było piwa, tylko sok itd

### D-023 Telemetria gry i jej odczyt w panelu
✅ zatwierdzona · technika · 2026-11-13 · zaproponował: Karol (przez Claude Code) · zdecydował: Karol Balucki 2026-11-13
Moduł `src/server/Telemetria` (bezwładny do czasu włączenia, bez danych osobowych: sesje, gracze naraz, wydane Robuxy, błędy, serwery) i sekcja „Telemetria gry” w Analityce panelu. Włączenie wymaga skryptu startowego w grze, publikacji i klucza Open Cloud tylko do odczytu, trzymanego lokalnie. Zob. [[Telemetria gry]], [[Pytania otwarte]] #13 i #20.

### D-024 Walka 3D w każdej potyczce, w trzech długościach
❌ odrzucona · game design / technika · 2026-11-13 · źródło: test w Roblox (`swiat/test_walki_roblox/`) · zmieniona wieczorem 2026-11-13 · zdecydował: Karol Balucki 2026-11-13
Test w samym Roblox (kontener `Workspace/TestWalki`, 9 sekund, serwer liczy — klient odtwarza) pokazał, że cutscenka jest wykonalna i tania dla procesora na komputerze (telefon niezmierzony). Poranna wersja tej propozycji („cutscenka jako nagroda, nie jako rdzeń”) zostawiała ją tylko przy bossie, bo diagnoza przewidywała, że oglądanie walki nie wytrzyma powtórek. To było przewidywanie, nie pomiar. Wieczorem Karol obejrzał test w Studio i ocenił walkę jako bardzo wciągającą mimo drobnych błędów, więc propozycja brzmi teraz tak: zwykła potyczka trwa 3–4 s (dwie–trzy wymiany losowane z wyniku serwera: cios, blok, unik, krytyk; „POMIŃ” od pierwszej sekundy), a pełna wersja 9–12 s z pracą kamery zostaje na pierwsze spotkanie z nowym potworem, bossa i arenę. Różnorodność ma wynikać z postępu gracza: nowa broń daje nowy cios, a pet dokłada swój atak. Powtarzalność sprawdzamy pomiarem — licznik pominięć na numer walki. Stanowisko Karola z panelu (13.11): „cutscenka powinna być przy każdej walce z każdym potworem czy bossem”; z decyzją czeka na Pawła. Prototyp trzeba usunąć ze wspólnego miejsca przed publikacją (`python swiat/test_walki_roblox/zbuduj.py --usun`). Dotyczy D-016 i pętli z D-020.
Uzasadnienie — Karol Balucki, 2026-11-13: To pytanie będzie głębsze i będzie wymagało dyskusji na głos z Pawłem do transkrypcji

### D-025 Mapy v2: biblioteka krzywych brył i „Krzywe Miasteczko”
✅ zatwierdzona · technika / 3D · 2026-11-13 · zaproponował: Karol (przez Claude Code) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
`swiat/biblioteka/` (układy lokalne do pochylonych brył, obrys „tuszem”, podgląd w Blenderze) i mapa `swiat/krzywe_miasteczko/` w stylu komiksowym. Według propozycji v2 miasteczko-hub wchodzi do gry dopiero po bramce D7 — do tego czasu to demo stylu i poligon narzędzi. Rozwija D-017. Zob. [[Klocki — Blender i Roblox]].

### D-026 Łańcuch narzędzi: Rokit z przypiętym Rojo 7.6.1
✅ zatwierdzona · narzędzia · 2026-11-13 · źródło: [[Narzędzia i skille do Roblox]] · zdecydował: Karol Balucki 2026-11-13
Plik `rokit.toml` w repozytorium przypina Rojo 7.6.1 (wersja z kanonu). Rokit instaluje każda osoba u siebie; podniesienie Rojo do 7.7.1 robimy u obu osób naraz, razem z pluginem w Studio.

### D-027 Instrukcja promptów „Glossy Ink” zastępuje prefiks Style Lock
✅ zatwierdzona · styl / grafika · 2026-11-13 · źródło: dokument Game Directora przekazany przez Karola · zdecydował: Karol 2026-11-13
Każdy prompt graficzny składa się ze stałego początku „Glossy Ink” (odwołanie do własnego obrazu referencyjnego, bez cudzej nazwy), zmiennego środka, stałego końca i osobnego negative promptu; do tego zasady zamkniętych krawędzi, pustych kontenerów, okien ze statystykami i map izometrycznych. Zastępuje prefiks z D-001 oraz zapisy o pixel-arcie ikon i płaskim interfejsie z D-002; reszta D-002 obowiązuje dalej. Jest zgodna z propozycją D-018, ale jej nie zatwierdza. Zob. [[Instrukcja promptów — Glossy Ink]], [[Pytania otwarte]] #22.

### D-028 Panel jako miejsce pracy: zapis do sejfu z panelu i klucz Game Directora
✅ zatwierdzona · narzędzia · 2026-11-13 · zaproponował: Karol (przez Claude Code) · zdecydował: Karol 2026-11-13
Z panelu da się odpowiadać na pytania otwarte, odhaczać i dodawać zadania oraz zatwierdzać i odrzucać decyzje. Panel zapisuje zmiany do tych samych plików sejfu (małe, czytelne wiersze, ślad w dzienniku), więc D-008 zostaje w mocy: sejf jest jedynym źródłem prawdy, a panel staje się wygodnym miejscem pracy na nim. Zapis jest włączony od 13.11.2026 na komputerze Karola, bez dodatkowych ograniczeń dla wejść z kodem dostępu, bo dostęp do panelu mają tylko Karol i Paweł. Odpowiedzi gości są oznaczane „gość panelu”. Zmiana statusu decyzji wymaga klucza lokalnego albo klucza zatwierdzania i jest podpisywana imieniem i datą (D-030). Rozwija D-012. Zob. [[Panel zespołu]], [[Pytania otwarte]] #23.

### D-029 Postacie, pety i ekwipunek z kodu; w Roblox najpierw postacie z klocków
✅ zatwierdzona · technika / grafika 3D · 2026-11-13 · zaproponował: Karol (przez Claude Code) · zdecydował: Karol Balucki 2026-11-13
Postacie, pety i ekwipunek opisujemy kodem (jeden plik na postać), a z tego opisu powstają siatki z animacjami w Blenderze oraz postacie z części Roblox ze stawami, które da się postawić w Studio bez wgrywania zasobów. Propozycja: na start NPC i pety stawiać w grze jako postacie z klocków, a import siatek zostawić jako drugą drogę do sprawdzenia. Dziś postacie stoją tylko w Studio jako próba (animacje i skrypty działają wyłącznie w Studio). Import siatki sprawdzono 13.11.2026 wieczorem na Rycerzu: wyszła poprawna postać R15 z 15 części, więc obie drogi są do wyboru. Rozwija D-017. Wygląd postaci i sloty ekwipunku pozostają do decyzji Karola albo Pawła. Zob. [[Postacie 3D — Blender i Roblox]], [[Pytania otwarte]] #24.
Uzasadnienie — Karol Balucki, 2026-11-13: Okej. Pokaż mi dokładnie w raporcie porównanie Stylu Robloxowego do stylu blenderowego. Może tak na prawdę nie potrzebujemy Blendera?

### D-030 Decyzje zatwierdza Karol albo Paweł; każda zostaje w logach
✅ zatwierdzona · zasady pracy · 2026-11-13 · zdecydował: Karol 2026-11-13
**Zdecydował Karol; potwierdzenie Pawła czeka w [[Pytania otwarte]] #27.** Do tego czasu decyzje zatwierdzone tylko przez Karola mają jego podpis, a Paweł może je cofnąć. Obaj mają takie same prawa do zatwierdzania decyzji i nadawania notatkom statusu `kanon`. Wystarczy decyzja jednej osoby, bo ustalenia i tak omawiają na bieżąco. Każda decyzja zostaje w logach: w tym rejestrze (podpis `zdecydował: <imię> <data>`) i w [[Dziennik zmian]]. Zastępuje zasadę jednego zatwierdzającego Game Directora z [[Jak prowadzimy sejf]] i z `CLAUDE.md`. W panelu zmiana statusu decyzji wymaga klucza lokalnego (osoba przy komputerze z panelem) albo klucza zatwierdzania; wpis oznaczony „gość panelu” decyzją nie jest. Gdy obaj się różnią, spór trafia do [[Pytania otwarte]] i nic nie jest nadpisywane. Odpowiedź na [[Pytania otwarte]] #15. Zob. [[Panel zespołu]].

### D-031 Waluta premium: Magiczne Kryształy (w HUD „Diamenty”) w roli grzybków z S&F
✅ zatwierdzona · game design / monetyzacja · 2026-11-14 · źródło: pytanie Pawła w panelu („jaką walutę premium moglibyśmy zastąpić grzybki”) · zaproponował: Claude Code (u Karola) · zdecydował: Karol Balucki 2026-11-14
Grzybki w *Shakes & Fidget* to waluta premium, której symbolu nie kopiujemy ([[Shakes & Fidget — rozbiór mechanik]]). Ich rolę przejmują **Magiczne Kryształy**, które kanon już zna ([[Twierdza (Tycoon)]]); ikona diamentu z HUD zostaje jako ich obraz (w kodzie dalej `Gems`). Odpowiada to na [[Pytania otwarte]] #6: Diamenty i Magiczne Kryształy to jedna waluta. Zdobywa się ją w grze (bossowie, pierwsze zadanie dnia, kamienie milowe, wyczyny; droppery Twierdzy dawałyby tylko Złoto albo bardzo mało Kryształów — do spięcia z #9) **i** kupuje za Robuxy w stałych paczkach, z ceną w R$ widoczną na przycisku. Za Kryształy kupujemy wyłącznie rzeczy pewne, zgodnie z D-015: wygodę (wierzchowce, sloty ekwipunku, przyspieszenie budowy twierdzy), kosmetykę i VIP. Nigdy koła, jajek ani odświeżenia sklepu, bo waluta kupiona za R$ wydana na los jest płatnym przedmiotem losowym — losowania zostają za Złoto i tokeny z gry. Paczki dopasowane do cen przedmiotów, bez „resztek” i bez presji na kupno nadmiaru (zasady CPC w [[Retencja i monetyzacja — co wolno i co działa]]). Rozważone i odłożone nazwy: „Żetony” (z rozbioru S&F) odpada przez skojarzenie z kasynem; „Klocki” są zajęte przez propozycję v2 (klocki nigdy na sprzedaż, D-020); „Złote Rybki” (smakołyk Crycketa) to zabawny odpowiednik grzybka, gdyby zespół wolał humor zamiast klejnotu — wtedy nowa ikona. Zmienia opis dropperów w [[Twierdza (Tycoon)]] i etykietę licznika w [[HUD]]; stoi w sprzeczności ze zdaniem „Diamenty znikają” z propozycji v2 ([[Systemy gry v2]]), która nie jest kanonem. Zob. [[Pytania otwarte]] #6, #9, #12.

### D-032 Poziomy trudności zadań lokalne dla biomu
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 1) · zdecydował: Karol Balucki 2026-11-14
Każde zadanie z karczmy ma trzy poziomy: łatwy / średni / trudny, ale skala jest lokalna dla biomu — łatwe zadanie w biomie kryształowym jest trudniejsze niż trudne zadanie w lesie, bo przeciwnicy mają tam wyższy poziom. Biomy odblokowują się poziomem gracza (las od początku, kolejne wyżej). Z sesji: Karol zaproponował, Paweł się zgodził. Zastępuje część odrzuconej D-009 o poziomach misji; Energia z D-009 nadal nierozstrzygnięta. Zob. [[Karczma (Questy)]], [[Pytania otwarte]] #8.

### D-033 Cutscenka walki tylko przy bossach, rzadkich przeciwnikach i na koniec zadania
❌ odrzucona · game design / technika · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 2) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Zwykłe potwory w strefie bije się bez cutscenki, z prostą animacją zamachu (miecz, różdżka). Cutscenka 3D jest przy bossach i ważnych przeciwnikach (np. troll jaskiniowy), przy rzadkim przeciwniku, który pojawia się w strefie, i na koniec zadania z karczmy. Walka trwa, aż zdrowie jednej strony spadnie do zera; jej długość wynika z losowości i statystyk, nie ze stałej liczby sekund. Z sesji: Paweł zwrócił uwagę, że cutscenka przy 20 potworach w strefie zmęczy; Karol zmienił swoje stanowisko z 13.11 („cutscenka przy każdej walce”). Zastępuje odrzuconą D-024 i zamyka „po teście” z D-016. Zob. [[Pytania otwarte]] #7.
Uzasadnienie — Karol Balucki, 2026-11-14: Nie, animacja walki przy każdej walce

### D-034 Pętla gry: zadania z karczmy na czas plus zajęcia równoległe, jedna karczma
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 3) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Karczma daje zadania na czas jak w S&F (miejsce, krótki opis, nagroda, czas); licznik zadania widać w HUD. W tym czasie gracz ma co robić: strefy z odradzającymi się potworami (podejście, E, walka), dungeony, sklep, Twierdza, odbieranie nagród — „zawsze coś do zrobienia”. Jedna karczma dla całej gry, nie po jednej na biom. Z sesji: Paweł zaproponował połączenie licznika z farmieniem w strefie (sam licznik zachęcałby do botów), Karol chce gry, od której nie da się oderwać. Zastępuje odrzuconą D-013 i zmienia D-004 w części „bez biernego czekania” (czekanie zostaje, ale równolegle z aktywną grą). Zob. [[Koncepcja i Core Loop]], [[Pytania otwarte]] #7.

### D-035 Zakres pierwszego wydania
✅ zatwierdzona · roadmapa · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 6) · zdecydował: Karol Balucki 2026-11-14
Na premierę: karczma z zadaniami na czas, kilka biomów (lista do ustalenia), strefy z potworami, pierwsze dungeony, sklep z bronią i sklep magiczny, Pety (zamiast wierzchowców), Twierdza w podstawie, kilka potworów (m.in. slime w kolorze biomu, troll) i kilku bossów. Po premierze w aktualizacjach: kolejne biomy i potwory, kowal, podziemia Twierdzy. Sporne: ulepszanie przedmiotów (Karol: może od razu, Paweł: później); gildie nie padły. Progresja ma mieć próg — gry nie da się „zmaksować” w dwa dni, dalsza treść przychodzi aktualizacjami; balans przez playtesty. Zastępuje odrzuconą D-014. Zob. [[Roadmapa]], [[Pytania otwarte]] #32.

### D-036 Monetyzacja: co sprzedajemy za Robuxy
✅ zatwierdzona · monetyzacja · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 7) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Za Robuxy: waluta (Diamenty, Złoto), paczki przedmiotów skalowane z poziomem gracza, paczki czasowe (pominięcie czekania, np. odebranie nagród z 24 godzin zadań karczmy albo budowy), paczki surowców po wejściu Twierdzy, emotki, game passy stałe (np. podwójne doświadczenie, VIP z pokojem VIP; także tanie passy rzędu 10 Robuxów). Nie sprzedajemy skinów postaci, chrom do przedmiotów, tańców ani finisherów (bronie mają je w zestawie); skiny budynków Twierdzy — może później. Z sesji: Karol zaznaczył, że stałe podwójne doświadczenie to „trochę pay-to-win, ale nie za bardzo”. Doprecyzowuje D-015 (wygoda, kosmetyka, VIP) i rozwija odpowiedź Karola przy D-021. Zob. [[Retencja i monetyzacja — co wolno i co działa]], [[Pytania otwarte]] #12.

### D-037 Bilety na rolki za Robuxy i „mistrz gier planszowych”
✅ zatwierdzona · monetyzacja / zgodność · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 5) · zdecydował: Karol Balucki 2026-11-14
Pomysł Pawła: losowania jako „RNG, nie hazard” — rolki z jawnymi szansami i mnożnikiem szczęścia, dzienne rolki u kupca, bilety dokupowane za Robuxy; zamiast hazardzisty mistrz gier planszowych (plansza, kostki, pionek, pole daje nagrodę albo mnożnik; można postawić monety, pole może je pomnożyć albo zabrać połowę). Diamentami też można u niego grać. Karol: dobrze, „jeżeli da się to sprytnie ukryć”; szczegóły to osobne pytania. **Konflikt z zatwierdzoną D-015** (losowania tylko za walutę i tokeny z gry, bez symulowanego hazardu) i z propozycją D-031 (waluta premium nigdy na losowania). Według [[Retencja i monetyzacja — co wolno i co działa]] stawianie waluty, by wygrać więcej, jest w Roblox zakazane, a losowanie za Robuxy (także bilety i waluta kupiona za Robuxy) wymaga jawnych szans. Zatwierdzenie tej propozycji oznacza nową decyzję zastępującą D-015. Zob. [[Pytania otwarte]] #30.

### D-038 Waluty: Złoto i Diamenty (nazwa robocza), konwersja w jedną stronę
✅ zatwierdzona · game design / ekonomia · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 13) · zdecydował: Karol Balucki 2026-11-14
Złoto kupuje przedmioty i tarcze (jak w S&F). Diamenty to waluta premium — kupowana za Robuxy i zdobywana w grze — na ulepszenia (D-039), dopłatę do lepszych przedmiotów (Złoto plus Diamenty) i paczki. Konwersja Diamenty → Złoto tak, Złoto → Diamenty nie (Karol, wzór z grzybków S&F; Paweł niepewny). Nazwa „Diamenty” jest tymczasowa — Paweł chce nazwy tematycznej, agent ma zaproponować. O Magicznych Kryształach z kanonu ([[Twierdza (Tycoon)]], [[HUD]]) na sesji nikt nie wspomniał. Równoległa propozycja D-031 (z pytania Pawła w panelu, tego samego dnia) nazywa tę walutę Magiczne Kryształy, przewiduje stałe paczki za Robuxy i wyklucza wydawanie jej na losowania — obie propozycje trzeba rozstrzygnąć razem; w sprzecznych punktach (nazwa, losowania u mistrza gier) obowiązuje ta zatwierdzona. Zob. [[Pytania otwarte]] #6.
Uzasadnienie — Karol Balucki, 2026-11-14: Tak, ale powiedzieliśmy również o walucie tokenów dla petów specjalnych, oraz waluta game passowa

### D-039 Drzewka umiejętności za Diamenty: postaci, Twierdzy i każdego peta
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 13) · zdecydował: Karol Balucki 2026-11-14
Paweł: Diamenty wydaje się głównie na ulepszenia w drzewkach — drzewko postaci (bonus do doświadczenia, większe szczęście do rolek) i drzewko Twierdzy (np. szybsze kopanie); prędkość ruchu — Karol: nieistotna. Karol: każdy pet ma własne, unikalne drzewko. Zob. [[System RPG]], [[Pety]], [[Twierdza (Tycoon)]].

### D-040 Trzecia waluta na game passy i osobna waluta petów
✅ zatwierdzona · game design / monetyzacja · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (tematy 7 i 13) · zdecydował: Karol Balucki 2026-11-14
Paweł: trzecia, trudna do zdobycia waluta (robocza nazwa „chrupki Crycketa”), za którą można kupić game passy bez Robuxów (np. VIP za 100) — gracz może je wygrać graniem. Karol: zgoda (wzór: The Finals). Do tego osobna waluta petów (robocze „petcoiny”) zdobywana na wyprawach i w walkach petów, wydawana na drzewka petów (D-039). Zob. [[Pety]].
Uzasadnienie — Karol Balucki, 2026-11-14: Tak ale ta waluta na game passy będzie też mogła być zakupiona przez Roblox walute, a ta waluta game passowa może być wykożystana do innych zakupów ulepszających i pomagających przyspieszyć gre

### D-041 Styl świata: Krzywe Miasteczko jako styl oficjalny — kreskówka z ciemną kreską, nie pixel-art
✅ zatwierdzona · styl / 3D · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 10) · zdecydował: Karol Balucki 2026-11-14
Paweł obejrzał raport-porównanie dwóch stylów mapy i podgląd 3D; obaj wybrali Krzywe Miasteczko. Kierunek świata 3D: kreskówkowy z wyraźną ciemną kreską (obrys „tuszem”), nie pixel-art. Karol: „coś poprawiamy w kolorystyce” — co, do ustalenia; Paweł nie rozpoznał sklepu z Petami i wejścia do dungeonu, więc czytelność modeli do poprawy. Zastępuje odrzuconą D-018 w części „pixel-art czy cartoon” (zatwierdzenie oznacza aktualizację [[Kierunek artystyczny]]); przyjmuje mapę z D-025 jako wzorzec stylu (D-025 zostaje osobną propozycją o narzędziach). Ramki, nachylone przyciski i dymki z D-002 — bez zmian do pytania #25. Zob. [[Klocki — Blender i Roblox]], [[Pytania otwarte]] #10, #33.

### D-042 Wejście do dungeonów: wrota z kłódką i hala portali
✅ zatwierdzona · game design / świat · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 10) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Pomysł Pawła: w miasteczku stoją wrota z kłódką; po osiągnięciu wymaganego poziomu gracz widzi animację (kłódka spada, wrota się otwierają), a za nimi jest hala z portalami do dungeonów. Stan blokady jest widoczny osobno dla każdego gracza (gracz 8. poziomu widzi zamknięte, gracz 50. — otwarte). Karol: podoba mu się. Zob. [[Koncepcja i Core Loop]].
Uzasadnienie — Karol Balucki, 2026-11-14: Tak, ale w momencie odblokowania daneonu przez gracza to odpala mu się dokładniej mówią Cut scenka, a nie koniecznie animacja

### D-043 Decyzja jednej osoby plus potwierdzenie drugiej po alercie
♻️ zastąpiona · zasady pracy · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 9) · zdecydował: Karol Balucki 2026-11-14 · zastąpiona przez D-248 (Karol 2026-12-07)
Jedna osoba nie zatwierdza decyzji bez wiedzy drugiej (Paweł: „moim zdaniem nie”). Model: osoba podejmuje decyzję w panelu, druga dostaje automatyczny alert na telefon z wyborem „zgódź się / nie zgódź się / przedyskutuj”; Paweł woli bota Telegram niż osobną aplikację. Zastępowałaby D-030 (wystarczy decyzja jednego). Do czasu zatwierdzenia obowiązuje D-030, a decyzje zatwierdzone tylko przez Karola Paweł może cofnąć. Jak to zrobić technicznie i czy komputer musi być włączony: [[Pytania otwarte]] #29. Zob. [[Jak prowadzimy sejf]], [[Panel zespołu]].

### D-044 Własność: jedna gra w grupie Roblox i prywatne repozytorium
✅ zatwierdzona · organizacja · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 12) · zdecydował: Karol Balucki 2026-11-14
Zamiast dwóch kopii gry (projekt Pawła i jego kopia u Karola) jedna gra w grupie Roblox, w której obaj są współpracownikami; grupa kosztuje ok. 100 Robuxów (Karol: „możemy zainwestować”). Repozytorium GitHub ma być prywatne — przełącza właściciel (Paweł) w ustawieniach repozytorium. Nie padło: kto zakłada grupę i jest właścicielem, podział wypłat, kto trzyma klucz Open Cloud, czy przenieść istniejącą grę czy założyć nową ([[Pytania otwarte]] #31). Odpowiada na pytania #13 i #14. Zob. [[Workflow i Git]], [[Pipeline assetów]].

### D-045 Język gry: angielski jako podstawa, z tłumaczeniami
✅ zatwierdzona · UI / lokalizacja · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 — zapis ustaleń]] (temat 14) · zdecydował: Karol Balucki 2026-11-14
Teksty w grze po angielsku, z tłumaczeniami (gracz z polskim ustawieniem widzi polski) — Paweł, Karol zgadza się. Rozstrzyga język nazw z pytań #5 i #28; lista lokacji mapy teleportacji i zestaw przycisków HUD zostają otwarte. Wymaga napisów natywnych, nie wypalonych w grafikach (zgodnie z D-011). Zob. [[HUD]], [[Mapa teleportacji]].

### D-046 Nazwy: trzecia waluta „Chrupki”, waluta petów „Łapki”, koło „Krzywe Koło”
❌ odrzucona · game design / nazwy · 2026-11-14 · zaproponował: Claude Code (na prośbę Karola i Pawła z sesji 14.11) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Na sesji padła prośba o nazwy. Waluta premium ma już nazwę z D-031 (Magiczne Kryształy). Propozycje dla reszty: trzecia waluta z D-040, zdobywana graniem i wydawana na game passy — **Chrupki** (pomysł Pawła: przysmak Crycketa; po angielsku „Crunchies”); waluta petów z D-040 — **Łapki** („Paws”); koło fortuny zamiast nazwy z cudzą marką — **Krzywe Koło** („Wonky Wheel”), pasuje do Krzywego Miasteczka (D-041). Każdą nazwę można przyjąć osobno. Zob. [[Sesja główna 2026-11-14 — zapis ustaleń]], [[Pytania otwarte]] #12.
Uzasadnienie — Karol Balucki, 2026-11-14: Nowa waluta to Rybki. Pety nie mają swojej waluty, tylko shardy o których mówiliśmy. Shardy podczas scrapowania lub manualnego zabijania potworów. Krzywe Koło jest okej

### D-047 Drzewko umiejętności postaci: trzy gałęzie i pień, piętra za poziom, pierwsza ranga za punkt talentu, kolejne za Diamenty
❌ odrzucona · game design / monetyzacja · 2026-11-14 · źródło: pytanie Pawła w panelu („jak rozplanować skill tree postaci”) · zaproponował: Claude Code (u Karola) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Rozwija zatwierdzoną D-039 (drzewko postaci za Diamenty). Drzewko jest trzecią warstwą siły postaci obok statystyk i ekwipunku: daje premie procentowe (EXP, Złoto, obrażenia, szczęście) i wygodę, nie surowe statystyki, więc mnoży to, co gracz już wygrał, a nie zastępuje przedmiotów. Kształt: trzy gałęzie — **Walka, Wyprawa, Fortuna** — i wspólny pień; pięć pięter otwieranych poziomem postaci (robocze 1/10/25/40/60) i dwoma węzłami piętra niżej, żeby Diamenty nie przeskakiwały pięter (próg progresji z D-035). Każdy węzeł ma trzy rangi: **pierwszą kupuje punkt talentu (jeden co poziom), drugą i trzecią Diamenty** — „punkt otwiera, Diamenty pogłębiają”; szerokość drzewka jest darmowa, głębia jest ujściem Diamentów. Jedno drzewko wspólne dla klas na premierę, klasa daje jedną stałą cechę startową; osobne drzewka na klasę jako aktualizacja. Przestawienie: pierwsze darmowe, kolejne za Złoto, nic nie przepada. Węzły Fortuny zmieniające szanse rolek kupowanych za Diamenty lub Robuxy muszą być widoczne w panelu szans (zasada paid random items, [[Retencja i monetyzacja — co wolno i co działa]]). Okno: zakładka TALENTS w [[Okno ekwipunku]]. Liczby są hipotezą do kalkulatora balansu. Zmiana wobec D-039: dokłada punkty talentu jako darmową ścieżkę — wymaga zgody; odrzucenie oznacza drzewko tylko za Diamenty. Zob. [[Drzewko umiejętności postaci]], [[Pytania otwarte]] #34, [[System RPG]].
Uzasadnienie — Karol Balucki, 2026-11-14: Tak, ale płącimy jedynie dimaetnami za drzewko.

### D-048 Rezygnacja z Energii w karczmie
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (2) — zapis ustaleń]] (temat 1) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Zadania z karczmy nie zużywają Energii. Tempo gry wyznaczają czas zadania (D-034), poziomy trudności lokalne dla biomu (D-032) i poziom gracza. Z sesji: Karol rozważał Energię rosnącą z trudnością zadania i poziomem biomu, z limitem rosnącym z poziomem postaci; Paweł pytał, czy farmienie stref też ją zużywa (nie) i jak ją odnawiać (przedmiot za Robuxy albo z misji, bez klikacza). Obaj uznali, że gracz bez Energii musiałby przestać grać — Karol zaproponował rezygnację, Paweł się zgodził. Zamyka część „Energia” z odrzuconej D-009. Skutek dla interfejsu: kanoniczny niebieski pasek „Many/Energii” w [[HUD]] zostaje paskiem Many (do potwierdzenia). Zob. [[Karczma (Questy)]], [[Pytania otwarte]] #8.

### D-049 Twierdza: zamek z mini-budynkami i lista budynków
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (2) — zapis ustaleń]] (temat 2) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Twierdza to działka z zamkiem jako sercem i osobnymi mini-budynkami; poziom zamku odblokowuje ulepszenia budynków. Budynki (lista robocza, obaj zgodni): kopalnia złota, kopalnia diamentów, pozyskiwanie drewna i kamienia (surowce na kolejne budynki), budynek pasywnego doświadczenia (odbiór po powrocie do gry), Training Center (D-050), budynek gildyjny (tu gracz dołącza do gildii), kowal (D-051); kopalnia kryształów na wyższych poziomach — Karol: kryształ odblokowuje „technologie”. Twierdza „chodzi sama”, bez stałej uwagi gracza (Karol); Training Center i kowal są aktywne. Nie kopiujemy budynków S&F (Karol). Odłożone: łowisko dające Złote Rybki (Paweł; Karol nie chce opierać wszystkiego na rybce). Odrzucone w rozmowie: napady na twierdze innych graczy z kradzieżą surowców (Paweł; Karol: niesprawiedliwe, niezbalansowane). Nie padło: od którego poziomu działka (Paweł chce Training Center od początku za grosze; 12.11 mówiono o ok. 25. poziomie), podziemia. Konflikty do rozstrzygnięcia: kopalnia diamentów produkuje walutę premium, a zatwierdzona D-031 przewiduje, że droppery dają tylko Złoto albo bardzo mało Kryształów (pytanie 6); kowal jest na liście, a D-035 odkłada go na po premierze (pytanie 32); kanon [[Twierdza (Tycoon)]] buduje droppery za surowce z misji, tu surowce powstają w Twierdzy. Zob. [[Pytania otwarte]] #9.

### D-050 Training Center: statystyki z mini-gier 3D, grind bez limitu, tryb AFK
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (2) — zapis ustaleń]] (temat 2) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Pomysł Pawła: w Twierdzy stoi Training Center ze strefą mini-gry na każdą statystykę (sześć statystyk → sześć stref). Przykład: postać rzuca w gracza przedmiotami, gracz ciacha je mieczem (góra / prawo / dół); każde trafienie daje +1 do statystyki, seria trafień daje combo i większy przyrost; ulepszone centrum daje więcej za trafienie. Grindu nie ograniczamy (Paweł: „w Robloxie chodzi o to, że można spamić”; Karol odstąpił od pomysłu tokenów i limitów czasowych) — zamiast tego tryb AFK: auto-trening daje przyrost na sekundę, ale bez mnożników z combo. Dostępne od początku i tanie (Paweł). Podział źródeł (Paweł): potwory i zadania dają Złoto, przedmioty i czasem walutę premium, nie statystyki; statystyki rosną z Training Center, z przedmiotów (ograniczone) i za Złoto (coraz drożej). Karol: „fajne”, ale pytał, czy nie opłaci się siedzieć tylko na mini-grach — „to musimy przegadać” (pytanie 36). Zmienia [[System RPG]] (nowe źródło statystyk; 12.11 głównym źródłem miały być przedmioty) i zakłada, że punkty statystyk zostają (pytanie 17). Spójne z D-047 w podziale ról: drzewko daje procenty, trening surowe punkty. Miejsce (na działce czy obok) nie padło wprost. Zob. [[Twierdza (Tycoon)]], [[Pytania otwarte]] #36.
Uzasadnienie — Karol Balucki, 2026-11-14: Nie ma trybu AFK - na razie.

### D-051 Kowal ulepsza przedmioty, zaklinacz w biomie dodaje pasywki
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (2) — zapis ustaleń]] (temat 2) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Paweł: kowal w Twierdzy (D-049) rozbiera zbędne przedmioty na materiały, a za materiały ulepsza inne — podnosi statystyki przedmiotu. Zaklinanie osobno, u postaci spotykanej w biomie: pasywki na broń (trucizna, podpalenie — dodatkowe obrażenia widoczne w animacji trafienia). Karol: „makes sense”. Tiery przedmiotów (np. drewniany miecz) — Paweł: „nie teraz”. Łączy się ze sporem o ulepszanie na premierę (D-035, pytanie 32). Zob. [[Okno ekwipunku]].

### D-052 Pety: stajnia w mieście, jajka za Złoto w każdej strefie, karmienie petów
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (2) — zapis ustaleń]] (temat 2) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Stajnia (sklep z Petami) stoi w mieście, nie na działce Twierdzy (obaj). Pety wykluwają się z jajek kupowanych za Złoto; każda strefa ma własny zestaw jajek — w pierwszym mieście np. trzy podstawowe, najdroższe ok. 10 tys. Złota z ok. 1% szansy na legendarnego peta; lepsze pety w dalszych biomach (Paweł). Bardzo rzadko jajka wypadają też z potworów (Karol). Karmienie: słabszym petem karmi się lepszego, przekazując część jego doświadczenia — nie 1:1, przeliczone przez rzadkość zjadanego (Karol; Paweł: standard w grach Roblox). Od kiedy: Paweł — podstawowe jajka od początku; Karol pamiętał odblokowanie petów w drzewku i nie potwierdził wprost. Zgodne z kanonem [[Pety]] (jajka) i z D-015 (losowanie za walutę z gry), ale: skoro Diamenty kupione za Robuxy zamienia się na Złoto (D-038), jajka za Złoto podpadają pod zasady płatnych przedmiotów losowych — lista petów i szanse widoczne przed zakupem ([[Retencja i monetyzacja — co wolno i co działa]]). Drzewka i waluta petów: D-039, D-040. Zob. [[Pytania otwarte]] #38.

### D-053 Mistrz gier planszowych: plansza i kostka bez stawek, płatne rzuty i darmowy rzut na czas
✅ zatwierdzona · game design / zgodność · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (2) — zapis ustaleń]] (temat 3) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Doprecyzowuje zatwierdzoną D-037 i zmienia ją w jednym punkcie: **bez stawiania monet i bez utraty połowy**. Mistrz gier siedzi w karczmie; podejście odpala cutscenkę. Gracz rzuca kostką sześcienną, pionek idzie po polach, każde pole ma stałą, zawsze dodatnią nagrodę — im dalej, tym lepszą; szanse są jawne, bo to kostka (Paweł: „żeby uniknąć gamble”). Rzut co jakiś czas darmowy (Paweł), każdy kolejny kosztuje Złoto i gracz decyduje, czy iść dalej (Karol); cena rzutów rośnie. Plansza ma np. 100 pól; po przejściu pojawia się nowa, lepsza (pierwsze pole nowej lepsze od ostatniego starej — „jak biomy”); planszę da się też ominąć płacąc. Karol woli osobne plansze (zmiana widoczna w 3D) od pętli z ulepszającymi się polami (pomysł Pawła). Na premierę tylko plansza, inne gry u mistrza później (Karol). Nagroda zawsze dodatnia, więc zgodne z D-015 i zasadami Roblox z pytania 30; Złoto jest wymienialne z Diamentów (D-038), więc nagrody pól muszą być widoczne przed rzutem. Bilety za Robuxy z D-037 nie padły. Zob. [[Karczma (Questy)]], [[Pytania otwarte]] #37.
Zmiana 27.12.2026: płatne rzuty usunięte, zostaje darmowy rzut co 15 minut — D-361.

### D-054 Klasy postaci: Wojownik, Zwiadowca, Mag; specjalizacje jako rozgałęzienia drzewka
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (2) — zapis ustaleń]] (temat 4) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Paweł: trzy klasy podstawowe — Wojownik, Zwiadowca, Mag; w pewnym miejscu drzewka umiejętności gracz wybiera specjalizację (np. Wojownik → Berserker albo Paladyn; Mag → mroczny czarownik). Karol: ok. Wcześniej w tej samej rozmowie Paweł wolał brak sztywnych klas i podział tylko po rodzaju broni — nie rozstrzygnięto, czy klasa wiąże się z bronią. Powstało na prośbę Karola o osobne pytanie o klasach (pytanie 35). Dotyka D-003 ([[Rycerz]] i [[Kot-Mag]] jako główne postacie — wzór dla Wojownika i Maga?) oraz propozycji [[Selektor bohatera]] (rasa + klasa); D-047 zakłada jedno drzewko dla klas z jedną cechą klasy. Zob. [[System RPG]], [[Pytania otwarte]] #35.

### D-055 Drzewko umiejętności: osobne na klasę, pasywki procentowe, 0–3 sloty umiejętności, jedno okno przy ekwipunku
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (2) — zapis ustaleń]] (temat 4) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Wariant z sesji, inny niż D-047: każda klasa ma własne drzewko (Karol), a w nim specjalizacje z D-054. Węzły dają stałe bonusy procentowe (siła, kondycja i życie, szczęście — także do zdarzeń losowych — oraz zniżki w sklepach, np. −2%) i umiejętności aktywne do walki (np. cięcie Wojownika za 200% obrażeń, uderzenie z góry z szansą na krytyk, cios spowalniający i zdzierający pancerz); gracz dobiera je pod swój build. Sloty umiejętności odblokowuje drzewko: na start 0, potem 1 i 2, maksymalnie 3 (Karol; Paweł: jedna na walkę). Okno: jeden przycisk przy bohaterze, koło zakładki ekwipunku, z sekcjami gracz / pety / karczma / Twierdza (Paweł; Karol zgadza się). Nie padło: za co kupuje się węzły (D-039: Diamenty; D-047: punkt talentu + Diamenty), piętra i poziomy, jak umiejętności działają w walce liczonej automatycznie (D-016). Odpowiada wariantowi (c) z pytania 34; rozstrzygnąć razem z D-047. Zob. [[Drzewko umiejętności postaci]], [[Pytania otwarte]] #34.

### D-056 Drzewka umiejętności: trzy sekcje — gracz, pety (jedno ogólne), Twierdza; bez karczmy
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (temat 1) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Okno drzewek ma trzy sekcje: **gracz** (procentowe premie do statystyk, pasywny dochód Złota i doświadczenia, szczęście — także do dropu przedmiotów i zadań — oraz umiejętności z D-055), **pety** (jedno wspólne drzewko: szybkość wyklucia, szczęście do jajek, otwieranie kilku jajek naraz, więcej petów przy graczu, +% do statystyk wszystkich petów) i **Twierdza** (procent wydajności konkretnego budynku — kopalnie, drwal, kamień — oraz większe przyrosty z Training Center i +% generowanego doświadczenia; budynek daje bazę, drzewko ją mnoży). Sekcja karczmy z D-055 odpada (Paweł; Karol zgodził się). Z sesji: Karol — „wcześniej mówiliśmy, że każdy pet ma swoje drzewko, ale z tego zrezygnowaliśmy”; Paweł — osobne drzewko na peta to za dużo. Karol o drzewku Twierdzy: „tu będzie musiała wejść matematyka”, żeby mnożnik z drzewka razy ulepszenie budynku nie wymknął się z balansu — liczby do kalkulatora. Zmienia zatwierdzoną D-039 w punkcie „każdy pet ma własne drzewko” (zatwierdzenie oznacza nową decyzję zastępującą ten punkt) i zatwierdzoną z dwoma podpisami D-055 w liczbie sekcji okna (cztery → trzy). Zob. [[Drzewko umiejętności postaci]], [[Pety]], [[Twierdza (Tycoon)]], [[Pytania otwarte]] #34.

### D-057 Węzły drzewek za Gemy (walutę premium), bez punktów talentu; poziom daje sklep, punkty statystyk i strefy
✅ zatwierdzona · game design / monetyzacja · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (temat 1) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Węzły drzewek kupuje się za walutę premium (w rozmowie „Gemy” — to samo, co Diamenty z D-038 i Magiczne Kryształy z D-031; nazwa: pytanie 6), **bez punktów talentu** (Paweł: „bez skill pointów”; Karol: „za Gemy”). Gemy rzadko wypadają też z potworów (Karol, jak w grach Roblox). Poziom postaci (EXP) daje coś innego: dostęp do lepszych przedmiotów w sklepie, stały przyrost statystyk co poziom, podstawowe punkty statystyk do rozdania i dostęp do stref od poziomu (Paweł; Karol: „procenty to drzewko, punkty to statystyki”). Zgodne z tym, co stało się po sesji w panelu: D-047 odrzucona z dopiskiem Karola „płacimy jedynie Diamentami za drzewko” (Paweł potwierdził), D-055 (drzewko na klasę) zatwierdzona z dwoma podpisami — D-057 dopisuje do tego źródło Gemów i rolę poziomu. Gałęzie i piętra z D-047 przepadają razem z nią, chyba że wrócą osobną propozycją. Skutek: drzewko jest ujściem waluty premium w całości, więc tempo zdobywania Gemów w grze decyduje, czy gracz bez płacenia ma do niego dostęp (D-035: próg progresji; D-036: „trochę pay-to-win”). Zob. [[Drzewko umiejętności postaci]], [[Pytania otwarte]] #34, #6.

### D-058 Pety: jeden stały skill, poziom i ewolucja za shardy peta, Shard Ewolucji i tokeny krainy
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (temat 2) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Każdy typ peta ma **jedną stałą umiejętność** (piesek — ugryzienie; legendarny pet — np. wzmocnienie obrażeń na kilka tur); bez losowania skilli, bez puli skilli na rzadkość i bez przenoszenia skilli między petami (Karol; Paweł zrezygnował ze swoich wariantów). Pet ma poziom (Karol: robocze maks. 30) zdobywany karmieniem (D-052); poziom otwiera **ewolucje** — pet zmienia wygląd i wzmacnia skill (Karol: piesek na maksymalnej ewolucji staje się Cerberem). Ewolucja kosztuje: **shardy tego peta** (skrapowanie kopii — jedna kopia daje jeden shard), **Shard Ewolucji** (jeden na ewolucję; rzadki drop ze strażnika biomu, z szansą) i **tokeny krainy**, z której pet pochodzi (ręczne zabijanie potworów w krainie; mniej z walk petów). Dzięki temu duplikaty z jajek się nie marnują (obaj). Nierozstrzygnięte: ewolucje dla wszystkich petów (Karol) czy tylko dla lepszych (Paweł); liczby. Zmienia zatwierdzoną D-040 w części „osobna waluta petów na drzewka petów” (teraz tokeny krain i shardy na ewolucje) i D-039 (drzewko każdego peta — razem z D-056); nazwa „Łapki” z D-046 traci przedmiot albo może nazwać tokeny. Uzupełnia zatwierdzoną D-052 (karmienie). Zob. [[Pety]], [[Pytania otwarte]] #41.

### D-059 Pety nie walczą z graczem: pasywne premie dla gracza i własne strefy walk petów; ok. 10 petów na biom
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (tematy 2 i 3) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Pety chodzą za graczem i dają mu **bazowe, pasywne premie do statystyk**, ale nie biorą udziału w jego walce (Paweł; Karol myślał, że biją się razem z graczem, przyjął model Pawła). Pety mają **własne środowiska walk** — strefy z przeciwnikami-petami (wejście koło portali do dungeonów albo wydzielone miejsce w biomie); pokonany pet daje jedzenie (karmienie → poziom), tokeny krainy i doświadczenie peta. Każdy biom ma własne pety: ok. **10 na biom** (Karol chciał 20, Paweł: 10–11 to już dużo modeli), np. dwa jajka po 5–6 petów; z jednego jajka wykluwa się jeden pet, losowany z puli jajka z jawnymi szansami. Zgodne z kanonem [[Pety]] (towarzyszą, modyfikują statystyki, pasywne ekspedycje). Dla walki liczonej na serwerze (D-016) oznacza, że pet jest tylko mnożnikiem statystyk gracza. Zob. [[Pety]], [[Pytania otwarte]] #41.

### D-060 Jajka: inkubatory w każdym biomie, wyklucie od razu z animacją, bez jajek z potworów — do playtestu
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (temat 4) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Jajka stoją w inkubatorach w wyznaczonym miejscu każdego biomu; gracz podchodzi, płaci Złotem, klika kilka razy i po animacji rozbijania (bazowo 3–10 s, skracanej drzewkiem petów z D-056) od razu dostaje peta. **Jajka nie wypadają z potworów** i nie wykluwają się na czas (model Pawła z gier Roblox; Karol wolał rzadki drop i wyklucie 10–15 minut, ale: „zdam się na ciebie, na razie zostajemy przy twoim”). Playtest przed premierą rozstrzygnie, czy dodać drop z potworów. **Zmienia zatwierdzoną z dwoma podpisami D-052** w punkcie „bardzo rzadko jajka wypadają też z potworów” — zatwierdzenie oznacza nową decyzję zastępującą ten punkt; reszta D-052 (zestawy jajek na strefę, ceny, karmienie) bez zmian, a „stajnia w mieście” z D-052 staje się inkubatorami pierwszego biomu. Wylęgarnia na czas z rozmowy 12.11 jest nieaktualna. Szanse z jajek jawne przed zakupem (D-052). Zob. [[Pety]], [[Pytania otwarte]] #42.
Uzasadnienie — Karol Balucki, 2026-11-14: Tak. Dodatkowe w bundlach też dajemy oferty na jajka

### D-061 Biomy: osiem na start — las, bagno, dżungla, pustynia, góry z tundrą, lodowiec, wulkaniczny, kryształowy
✅ zatwierdzona · game design / świat · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (temat 3) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Kolejność odblokowania poziomem: **las → bagno → dżungla → pustynia → góry z tundrą (jeden biom) → lodowiec → wulkaniczny → kryształowy** (ostatni; odblokowuje kopalnie kryształów w Twierdzy z D-049). Paweł: „na początek osiem by pykło”; od prostych biomów do coraz bardziej fantastycznych. Dziewiąty, ciemny kryształ / obsydian — pod znakiem zapytania; dalsze biomy po premierze (inspiracje z rozmowy: kryształowe jaskinie, kaniony, czerwona pustynia, cmentarzysko, bioluminescencyjna dżungla). Każdy biom ma własnych przeciwników, **strażnika biomu** (specjalny przeciwnik; drop Shardu Ewolucji z D-058) i inkubatory z petami tego biomu (ok. 10, D-059). Zaklinacz z D-051 stoi na pustyni, żeby ulepszanie odblokowało się przed ostatnim biomem (Karol). Wypełnia „kilka biomów (lista do ustalenia)” z zatwierdzonej D-035; osiem biomów na premierę to dużo treści — do zestawienia z planem produkcji ([[Roadmapa]]). Zob. [[Pytania otwarte]] #32, [[Mapa teleportacji]].

### D-062 Model statystyk: Pancerz punktowy, Inteligencja jako moc umiejętności i odporność na magię, Zręczność jako unik z limitem klasy, blok z tarczy
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (temat 6) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Sześć statystyk jak w [[System RPG]] i w kodzie: **Siła** — obrażenia zwykłych ciosów; **Kondycja (Życie)** — pula zdrowia; **Inteligencja** — moc umiejętności (umiejętności skalują się z Inteligencji, nie z Siły — Paweł) **i** odporność na magię (Karol, wzór z LoL: przeciw magom nie liczy się Pancerz; Paweł: „ile masz Inteligencji, tyle mniej mag bije”), dzięki czemu Wojownik też ma powód ją rozwijać; **Zręczność** — szansa na unik z limitem zależnym od klasy (Zwiadowca od 25% do maks. 50%, inne klasy od 0 i niżej — Paweł, Karol: „ok”); **Szczęście** — szansa na krytyk; **Pancerz** — **wartość punktowa odejmowana od zwykłego ciosu**, nie procent (Karol: procent z limitem „będzie zbroken” i zabija poczucie postępu, procenty są w drzewku; Paweł chciał limit 25–50%, przyjął przykład: 1000 Pancerza odejmuje 1000 z 10 000 obrażeń). **Blok** to cecha tarczy jako przedmiotu ze stałą szansą; slot tarczy ma tylko Wojownik (Paweł, wzór z S&F; Karol: „fajne”). Nierozstrzygnięte: czy Wojownik z tarczą i unikiem nie jest za mocny (Paweł) — Karol proponuje osłabienie w drzewku Wojownika albo o połowę mniejszy przyrost z Zręczności, Paweł: ograniczać drzewka nie ma sensu, skoro Zręczność trenuje się za monety (pytanie 40); czy rozdzielać Pancerz i Obronę oraz dodawać Przebicie i Odporność magiczną — Karol sam zwątpił, bo prowadzi to do kontrowania klas (pytanie 39). Paweł zauważył ryzyko buildu „Wojownik z samą Inteligencją bijący tylko umiejętnościami”. Dotyczy walki liczonej na serwerze (D-016) i klas z kanonu D-054. Zob. [[System RPG]], [[Pytania otwarte]] #17, #39, #40.

### D-063 Training Center: jeden budynek z wyborem mini-gry, od pierwszego poziomu razem z działką
✅ zatwierdzona · game design · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (temat 6) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Doprecyzowuje zatwierdzoną z dwoma podpisami D-050: zamiast sześciu stref — **jeden budynek** Training Center, w którym okno wyboru statystyki przenosi gracza do odpowiedniej mini-gry (Paweł; Karol: ok). Działka Twierdzy i Training Center są dostępne **od pierwszego poziomu** (Karol stwierdził, Paweł potwierdził Training Center od razu) — odpowiada na pierwszą część pytania 9 (12.11 mówiono o ok. 25. poziomie). Mini-gry 3D, interaktywne, nie za trudne, logicznie związane ze statystyką (wzór: Swords & Souls; przykład Pawła: rozbijanie mieczem rzucanych przedmiotów klikaniem strzałek w kierunku przedmiotu — Siła). **Nierozstrzygnięte: pięć czy sześć mini-gier** — Paweł: bez Pancerza (daje go ekwipunek, pełny zestaw i tak dobija limit); Karol: Pancerz też trenujemy, tak jak Siłę mimo broni (pytanie 39). Zatwierdzenie w części „jeden budynek” zastępuje „sześć stref” z D-050; „bez trybu AFK — na razie” z uzasadnienia Karola przy D-050 zostaje. Zob. [[Twierdza (Tycoon)]], [[System RPG]], [[Pytania otwarte]] #9, #39.

### D-064 Mapa teleportacji: widok z lotu ptaka z pinami dostępnych lokacji
🗃️ nieaktualna · UI / świat · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (temat 8) · oznaczył: Karol Balucki 2026-11-16
Po kliknięciu Teleport w [[HUD]] kamera odjeżdża zza pleców gracza i pokazuje miasto z lotu ptaka (krótki przelot); na widoku są piny przypięte do konkretnych lokacji (karczma, sklepy, Twierdza…), tylko dostępne dla tego gracza; klik pina teleportuje (Paweł; Karol: „jak w GTA V”). Zastępuje w [[Mapa teleportacji]] wygenerowaną grafikę mapy z ramką i siedmioma pinami widokiem z prawdziwej kamery na zbudowane miasteczko (D-041) — bez promptów Higgsfield na mapę, piny mogą zostać jako ikony. Lista lokacji nadal otwarta (pytania 5 i 28); przy ośmiu biomach (D-061) mapa musi też obsłużyć wejścia do biomów. Do sprawdzenia: wydajność i czytelność przelotu na telefonie. Zob. [[Mapa teleportacji]], [[Pytania otwarte]] #5, #28.

### D-065 Postacie i pety projektuje Karol w Blenderze
✅ zatwierdzona · 3D / pipeline · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (temat 10) · zdecydował: Karol Balucki 2026-11-14 · potwierdził: Paweł 2026-11-14
Paweł: „Blender, zdecydowanie — ładniejszy był ten ludek”; Karol: projekty postaci i petów robi on w Blenderze (ma Blendera), Paweł podrzuca pomysły; „postawiliśmy raczej na Blendera, bo ładnie wyglądało”. **Sprzeczne z odpowiedzią Karola na pytanie 24 z tego samego dnia** (11:52, akceptacja raportu „Rycerz w trzech wersjach”: klocki Roblox główną drogą, siatki z Blendera tylko tam, gdzie pomiar na telefonie pokaże potrzebę) i z zatwierdzoną D-029 („w Roblox najpierw postacie z klocków”). Zatwierdzenie oznacza: siatki z Blendera (import FBX sprawdzony 13.11 na Rycerzu) jako główna droga dla postaci i petów; miasteczko i mapy z klocków (D-017, D-025) bez zmian — na sesji o nich nie mówiono. Kto publikuje siatki i animacje: grupa Roblox (D-044). Zob. [[Postacie 3D — Blender i Roblox]], [[Pytania otwarte]] #24.
Uzasadnienie — Karol Balucki, 2026-11-14: Tak to ja (Karol) Pomyliłem twoją próbkę z Blendera vs Rolbox - Blender wyglądał bardziej dopracowany

### D-066 Sklep za Robuxy: paczki jajek i skrzynki z jawnymi szansami, game passy, darmowy pet
❌ odrzucona · monetyzacja / zgodność · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (temat 5) · zdecydował: Karol Balucki 2026-11-15 · potwierdził: Paweł 2026-11-16
Karol: sklep za Robuxy „takim samym modelem”, jak w dochodowych grach Roblox, które pokazał Paweł. Paweł wylicza: paczki jajek (np. 10 jajek za ok. 800 Robuxów z jawną szansą, np. 10%, na najlepszego peta), waluta, lepsze przedmioty, game passy (podwójna waluta, podwójna moc treningu), darmowy pet do odebrania; możliwa skrzynka (lootbox) z jawnymi szansami. Obaj uznali losowania z jawnymi szansami za dopuszczalne, powołując się na wyjaśnienie agenta (pytanie 30). **Konflikt z zatwierdzoną D-031** („nigdy koła, jajek ani odświeżenia sklepu” za walutę premium; losowania tylko za Złoto i tokeny) — zatwierdzenie oznacza nową decyzję zastępującą ten punkt D-031; spójne z D-036 (game passy, paczki) i D-037 (bilety za Robuxy). Warunki Roblox dla płatnych przedmiotów losowych (lista nagród i dokładne szanse przed zakupem, `PolicyService`, zmienione szanse przy ulepszeniach szczęścia) z pytania 30 obowiązują. Karol: „zostajemy przy koncepcji” złożonej gry mimo sukcesu prostych; Paweł: po premierze ocena, ewentualnie drugi, prostszy projekt. Zob. [[Retencja i monetyzacja — co wolno i co działa]], [[Pytania otwarte]] #43, #12.
Uzasadnienie — Karol Balucki, 2026-11-15: Za Robuxy waluta oraz bundle oraz Pass startowe

### D-067 Gildie i wojny gildii po premierze
✅ zatwierdzona · roadmapa · 2026-11-14 · źródło: [[Sesja główna 2026-11-14 (3) — zapis ustaleń]] (temat 7) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Gildii nie ma w pierwszej wersji (Karol: „na razie gildii nie będziemy robić”; Paweł: zostawić na później, nie w podstawowej implementacji). Wojny gildii między światami z rozmowy 12.11 i napady na twierdze (odrzucone na drugiej sesji) — nie na premierę. Doprecyzowuje zatwierdzoną D-035 („gildie nie padły”) i zamyka drugą część pytania 32. Skutek: budynek gildyjny z listy D-049 „do wersji początkowej” też po premierze, a przycisk „Guilds” w wdrożonym [[HUD]] (pytanie 5) nie ma na start treści. Zob. [[Roadmapa]], [[Pytania otwarte]] #32.

### D-068 Walka: długość wyłącznie ze statystyk i losowości
✅ zatwierdzona · game design · 2026-11-14 · źródło: rozmowa Karola z Claude Code 14.11 (korekta zlecenia na silnik walki v2) · zdecydował: Karol Balucki 2026-11-14
Walka trwa, aż życie jednej strony spadnie do zera, a jej długość wynika tylko ze statystyk i losowości. Rodzaj przeciwnika jej nie wyznacza: zwykły potwór, który zrobi dziesięć uników z rzędu, daje długą walkę, a boss, który dostanie potężnego krytyka, może paść od jednego ciosu (Karol: „wszystko zależy od RNG”). Żadnych reguł sztucznie skracających ani wydłużających walkę — prototyp z 13.11 miał sztywne 4–6 wymian i cios rozstrzygający; tego nie przenosimy. Animacja jest przy każdej walce (uzasadnienie odrzucenia D-033). Zgodne z ustaleniem z pierwszej sesji 14.11 (temat 2). Realizuje to silnik walki v2 (`src/server/Walka/`, `tools/walka/`). Zob. [[System RPG]], [[Sesja główna 2026-11-14 — zapis ustaleń]].

### D-069 Klasy zbalansowane, bez kontrowania
✅ zatwierdzona · game design · 2026-11-14 · źródło: rozmowa Karola z Claude Code 14.11 · zdecydował: Karol Balucki 2026-11-14
Nie ma klasy, która z założenia wygrywa z inną (np. Zwiadowca kontrujący Maga). Wojownik, Zwiadowca i Mag (D-054) różnią się stylem gry, nie skutecznością: przy tym samym poziomie i tej samej puli punktów statystyk każda klasa ma podobne wyniki z każdym przeciwnikiem, a pojedynek klasa na klasę wychodzi blisko 50%. Tabela balansu z symulacji silnika ma to wykazać — nie pokazuje, „kto kogo kontruje”. Dotyczy modelu statystyk z D-062 (magia omijająca Pancerz nie może zrobić z Maga kontry na Wojownika) i [[Arena (PvP)]]. Zob. [[System RPG]].

### D-070 Wszystko od razu na GitHub; panel jedynym źródłem prawdy
✅ zatwierdzona · proces · 2026-11-14 · źródło: rozmowa Karola z Claude Code 14.11 · zdecydował: Karol Balucki 2026-11-14
Cokolwiek Karol albo Paweł (albo ich Claude Code) zmienia w grze, sejfie lub kodzie, trafia od razu na GitHub: po każdej skończonej zmianie commit i push na `main`, bez czekania na osobną prośbę — tak, żeby druga osoba widziała to od razu (Karol: „cokolwiek Paweł robi w grze, musi to robić, jednocześnie pushując na GitHuba — i vice versa”). Panel jest jedynym miejscem, w którym obaj oglądają stan pracy (modele, raporty, decyzje), i sam się odświeża: sam pobiera zmiany drugiej osoby i sam wysyła zmiany zrobione w panelu. Zmienia zasadę „commit i push tylko na prośbę” z `CLAUDE.md`. Bez zmian: żadnych sekretów w repozytorium, `python tools/sejf_lint.py` przed commitem zmian w sejfie, nigdy siłowego nadpisania — konflikt rozwiązuje człowiek albo Claude razem z nim. Paweł wchodzi do panelu Karola przez link, więc własnego panelu nie musi uruchamiać. Zob. [[Panel zespołu]], [[Zadania]].

Gra: wspolne

### D-071 Ekwipunek widoczny na modelu postaci; bazowe modele bez stroju
✅ zatwierdzona · 3D / game design · 2026-11-15 · źródło: rozmowa Karola z Claude Code 15.11 · zdecydował: Karol Balucki 2026-11-15
Każdy element ekwipunku — zbroja, miecz, spodnie, czapka albo szata maga, tarcza — jest widoczny na modelu 3D postaci: gracz zakłada przedmiot i widzi go na swojej postaci, także w walce (Karol: „jak ubieram jakiś strój, czy tam tarczę, czy tam zbroję, to widać ją na modelu”; przypomina wcześniejsze ustalenie z rozmów). Dlatego postacie dostają **bazowe („gołe”) modele** bez stroju, a dzisiejszy wygląd Rycerza, Kota-Maga i Zwiadowcy staje się kompletem przedmiotów zakładanych na te modele. **Tarcza jest widoczna tylko wtedy, gdy jest wyekwipowana** — nie należy do stałego wyglądu Rycerza. „Goły” znaczy w prostej bieliźnie albo w samym futrze (zasady Roblox, gra dla wszystkich). Dotyczy slotów z [[Okno ekwipunku]] i klas z D-054; slot tarczy ma tylko Wojownik (D-062). Do ustalenia: czy spodnie to osobny slot, czy część zbroi. Zob. [[Postacie 3D — Blender i Roblox]], [[Rycerz]], [[Kot-Mag]], [[Zwiadowca]].

### D-072 Zadanie wykonuje agent przypisanej osoby, na jej koncie Claude
✅ zatwierdzona · proces / narzędzia · 2026-11-16 · źródło: prośba Karola w panelu 16.11 („nie chcę, żeby to było zależne od osoby, która otwiera panel, tylko od decyzji słownej lub wyboru w panelu”) · zaproponował: Claude Code (u Karola) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Zadanie w [[Zadania]] może mieć pole `· agent: Imię` (przed priorytetem): wtedy robi je agent (Claude Code) tej osoby — na jej koncie Claude i tylko na jej komputerze, bez względu na to, kto otworzył panel. Przypisuje Karol albo Paweł w panelu (Pytania → Plan → Zadania) albo słownie w rozmowie — agent spisujący sesję dopisuje pole tylko po wyraźnej wypowiedzi („to zrobi Claude Pawła”). Zadanie startuje przyciskiem „Uruchom” u przypisanej osoby albo samo, jeśli ta osoba włączy to u siebie (domyślnie wyłączone, bo wydaje jej tokeny). Skutek: żeby zadania Pawła się wykonywały, Paweł uruchamia własny panel (albo prosi swojego Claude Code o zadania z „agent: Paweł”) — to zmienia zdanie z D-070, że własnego panelu nie musi uruchamiać. Zob. [[Panel zespołu]].
Uzasadnienie — Karol Balucki, 2026-11-16: Tak. Agent musi z góry wiedzieć co się czym zajmuje

### D-073 Blok i unik ma każda klasa; tarcza daje Wojownikowi większą szansę na blok
✅ zatwierdzona · game design · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 1) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Każda klasa, także Mag i Zwiadowca, ma szansę na blok i na unik. Klasy różnią się wysokością tych szans, a tarcza (slot ma tylko Wojownik) daje Wojownikowi wyraźnie większą szansę na blok (Karol: „nie musimy kompletnie kopiować S&F”). Przewaga Wojownika jest w procentach, nie w wyłączności, więc tarcza z unikiem nie robią z niego postaci nie do zabicia. Paweł wolał blok tylko z tarczą i Maga bez uniku (w S&F inne klasy mają szansę „malutką”), ale dalej się nie sprzeciwiał. Umiejętności i czary (np. kula ognia Maga) też da się uniknąć i zablokować. Paweł chciał, żeby Wojownik nie blokował czarów, Karol: „nawet uniknąć się da przy dobrym RNG”, Paweł: „może faktycznie nie musimy”. Wybór 3 z raportu o silniku v2 zostaje. **Zmienia zatwierdzoną z dwoma podpisami D-062** w punkcie „blok to cecha tarczy… slot tarczy ma tylko Wojownik”: slot tarczy zostaje tylko u Wojownika, ale blok bez tarczy dostają wszystkie klasy. Zatwierdzenie oznacza nową decyzję zastępującą ten punkt. Wysokość szans i to, ile zatrzymuje blok, ustala balans (pytanie 46 i odpowiedź Karola na pytanie 40). Zob. [[System RPG]], [[Walka v2 — silnik, klasy i umiejętności]], [[Pytania otwarte]] #40, #46.

### D-074 Pancerz trenowany w Training Center: szósta mini-gra, na próbę
✅ zatwierdzona · game design · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 1) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Każda z sześciu statystyk, także Pancerz, ma własną mini-grę w Training Center (Karol: „dopuszczamy mini-grę na Pancerz”; Paweł: „ja dopuszczam”). Przy pytaniu 39 Paweł dodał: „możemy dopuścić… jak zobaczymy, jak działa, to się zastanowimy, czy ma być”, czyli mini-gra jest na próbę, do oceny w grze. Prośba Karola do agenta: zbalansować przyrosty tak, żeby nie opłacało się nadużywać jednej mini-gry. Rozstrzyga spór „pięć czy sześć” z D-063 i pytania 39 (Karol oznaczył je w panelu jako nieaktualne). Zgodne z D-063 (jeden budynek z wyborem mini-gry) i D-050. Zob. [[Twierdza (Tycoon)]], [[System RPG]].

### D-075 Mapa jako wąski, długi pas biomów; Teleport w HUD przenosi między strefami
✅ zatwierdzona · świat / UI · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 3) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Logikę mapy i teleportu przebudowujemy od zera (Karol: „robimy w 100% rebuild logiki mapy i teleportu”). Mapa to prostokąt: bardzo wąski (ok. 4–5 sekund biegu postaci) i bardzo długi. Biomy leżą jeden za drugim w kolejności odblokowania (D-061), a Krzywe Miasteczko jest pierwszym blokiem. Przycisk Teleport w [[HUD]] otwiera mapę stref ułożonych w linii, trochę z lotu ptaka. Strzałką gracz wybiera strefę i się teleportuje, a po teleporcie kamera opada z góry na gracza (pomysł Pawła). Karol: miasto, potem las, potem kolejne biomy. Biomy są małe, żeby gracz nie musiał długo chodzić (Karol: chodzenie nudzi, „maksymalizujemy dopaminę”). Zastępuje zdjętą D-064 (widok miasta z pinami), którą Karol oznaczył jako nieaktualną, bo „lepiej sobie to opowiedzieliśmy”. Zastępuje też dzisiejsze teleporty zastępcze (Karol: „mały placeholder”), w tym teleport do lasu z 15.11 (`Workspace/LasTeleport`), z którym przycisk HUD nie jest połączony. Zmienia [[Mapa teleportacji]] i układ [[Biom Las]] (las z 15.11 to szeroka mapa z 16 strefami). Lista lokacji z pytania 28 w tym układzie to miasto i biomy. Robi Karol (D-093). Do sprawdzenia: płynność na telefonie przy długiej mapie (wczytywanie fragmentów). Zob. D-076, D-077.
Doprecyzowanie Karola (2026-11-16, po sesji, w rozmowie z Claude Code): pod przyciskiem Teleport nie ma okna mapy ani żadnego HUD. Jest przejście „przez chmury”, jak przy zmianie postaci w grach z otwartym światem: kamera wchodzi w chmury, a z chmur wyłania się widziany z góry pas naszych map. Chmury zakrywają to, że lokacje leżą daleko od siebie, więc nie ma płynnego przelotu. Jak gracz wskazuje strefę bez HUD — do ustalenia przy prototypie. Robi agent Karola.

### D-076 Biom: inkubator przy wejściu, zagrody coraz silniejszych potworów, strażnik otwiera następny biom; ok. 15 minut na biom
✅ zatwierdzona · game design / świat · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 3) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Wzór na biomie leśnym (Karol): przy teleporcie stoi jajko (inkubator, D-060). Za nim pierwszy mini-biom, zagroda ze slime'ami poziomów 1–3. W kolejnej przegrodzie lasek muchomorkowy z silniejszymi potworami, potem wilki, a na końcu strażnik (troll albo golem). Pokonanie strażnika odblokowuje następny biom, a na potworach można farmić cały czas. Tempo: statystyki i poziomy liczymy tak, żeby na biom przypadało średnio ok. **15 minut** gry. Gracz ma myśleć o statystykach i buildzie, trenować w Training Center, używać jajek i petów. Gra „nie może być dziecinnie prosta”, ma się dać przegrać. Potwory mają klasy (slime to Zwiadowca, muchomorek Mag, golem Wojownik), a biomy wymagają różnych buildów. Przykłady: przeciwnicy z potężnymi autoatakami każą inwestować w unik albo Pancerz, a biom magów w odporność na magię (Karol). Paweł: mechanika adaptacji do przeciwników. Uwaga: wymagany build nie może stać się wymaganą klasą (D-069). Uzupełnia zatwierdzone D-059, D-060 i D-061 (strażnik biomu). Zmienia dzisiejszy [[Biom Las]]. Liczby: kalkulator balansu. Robi Karol (przebudowa biomu, D-093).
Korekta Karola (2026-11-16, po sesji, w rozmowie z Claude Code): „15 minut na biom nie jest dobre” — pierwsza wersja gry ma dawać ok. **10 godzin** gry, zanim gracz dojdzie do ostatniego biomu. Rozkład na biomy nie padł; roboczo agent liczy czas rosnący z biomem (30 / 45 / 60 / 75 / 95 / 125 / 170 minut na siedem biomów, razem 600) i pokaże też wariant równy (ok. 85 minut na biom) — do decyzji.
Uzasadnienie — Karol Balucki, 2026-11-16: Tak, ale tutaj ostrożnie. Źle podałem 15 min per biom. Biomy są coraz trudniejsze i coraz bardzije wymagające. Myslałem że cały początkowa wersja będzie trwała do przejścia około 10h

### D-077 Cutscenka przelotu przez biom przy pierwszym wejściu
✅ zatwierdzona · świat / kamera · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 3) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Przy pierwszym wejściu do każdego biomu odpala się krótka cutscenka. Kamera przelatuje przez cały biom od przodu i pokazuje mini-biomy i potwory, a na końcu strażnika biomu, który robi emotkę albo krzyczy (Karol). Przy kolejnych wejściach jej nie ma. To część przebudowy biomu (Karol: „to jest jedno zadanie”, robi on, D-093). Pasuje do cutscenki przy odblokowaniu dungeonu z uzasadnienia D-042. Do sprawdzenia: płynność na telefonie. Zob. [[Biom Las]], D-075.

### D-078 Walka z nowym typem potwora bez pomijania; z poznanym można ją pominąć
✅ zatwierdzona · game design / walka · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 11) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Pierwszą walkę z danym typem potwora gracz ogląda w całości: bez pomijania, ale z przyspieszeniem ×1/×2/×4, jak w prototypie walki v2. Walkę z potworem, z którym gracz już walczył, można pominąć (np. spacją), bo inaczej farmienie męczy (pomysł Pawła; Karol: jak w grze Roblox z rzucaniem jedzenia; „super, mamy to”). Uzupełnia D-068 i uzasadnienie odrzucenia D-033 (animacja przy każdej walce): animacja jest zawsze, ale od drugiego spotkania da się ją pominąć. Wynik liczy serwer (D-016), więc pominięcie skraca tylko pokaz. Gra musi pamiętać, z jakimi potworami gracz walczył. Zob. [[Walka v2 — silnik, klasy i umiejętności]].

### D-079 Rasy postaci: sześć ras z pasywną cechą, wybór rasy po klasie
✅ zatwierdzona · game design / UI · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 6) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Pomysł Pawła (jego sesja robi już logikę ras): po wyborze klasy gracz przechodzi do ekranu ras z sześcioma przyciskami: **człowiek, demon, mroczny elf, elf, ork, goblin**. Każda rasa ma pasywną cechę, np. demon ma większe premie do Życia i Siły, a mniejsze do Inteligencji, więc demon-Mag mniej się opłaca. Karol: to może być kompromis, bo ktoś zechce w ten sposób balansować buildy. Model 3D w selektorze zmienia się z rasą. Podstawowy strój to przepaska albo koszulka i spodenki, zgodnie z „gołymi” modelami z D-071. Rozwija propozycję [[Selektor bohatera]] (rasa i klasa). Rasy ze statystykami muszą zachować D-069: żadna para rasa–klasa nie może być obowiązkowa. Ekran ras robi Paweł (2D, D-093), a modele ras: pytanie 49. Zob. D-080, D-081.
Doprecyzowanie Karola (2026-11-16, po sesji, w rozmowie z Claude Code; prośba Pawła przekazana przez Karola): modele ras robi Paweł. Po jego wypchnięciu agent Karola ma lekko poprawić modele i halę wyboru oraz dać im kreskówkowe faktury takie jak w Krzywym Miasteczku, żeby pasowały do postaci.

### D-080 Półbóg: płatna rasa premium z lepszymi statystykami
✅ zatwierdzona · monetyzacja / game design · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 6) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Karol: rasa premium, np. Półbóg, kupowana za Robuxy i z lepszymi statystykami („fajnie byłoby to zrobić”). Model Półboga ma powstać razem z resztą ras. Paweł: „no można, ale…”, „pay to win”. **Sporne.** Dotyka D-036 (Karol: stałe podwójne doświadczenie to „trochę pay-to-win, ale nie za bardzo”) i D-069 (klasy równe). Na tej samej sesji Karol odrzucił czwarty slot umiejętności za Robuxy jako „za bardzo pay-to-win” (D-088). Inne warianty: Półbóg za Robuxy tylko z innym wyglądem albo inną, nie mocniejszą cechą; Półbóg do zdobycia w grze, np. za Rybki (D-086). Zob. [[Retencja i monetyzacja — co wolno i co działa]], [[Pytania otwarte]] #47.
Uzasadnienie — Karol Balucki, 2026-11-16: Tak. Moduluje Pawłek, a jak skończą mu się tokeny to ja.

### D-081 Start gry: ekran ładowania → menu główne → podest wyboru z tłem klasy → gra
✅ zatwierdzona · UI / 3D · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 6) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Gracz przechodzi od ekranu ładowania przez menu główne (z własną muzyką, D-083) do wyboru postaci i od razu do gry (Karol). Wybór postaci to scena 3D z podestem. Przewijanie klas (Wojownik, Zwiadowca, Mag) zmienia tło: Wojownik ma zamek, Zwiadowca las, Mag kryształy, księgi albo bibliotekę (Karol). Po klasie jest ekran ras (D-079). W 3D jest tylko selektor bohatera, a pozostałe okna (sklepy, menu) są 2D (Paweł; Karol: tak). Kto robi: Paweł zaczął podest w Blenderze i wypchnie go jako wzór. Podest przejmuje Karol („podest od razu robimy u mnie”), ale najpierw Paweł sam próbuje poprawić halę z tyłu; jeśli wyjdzie niezadowalająco, przejmuje Karol (obaj, D-093). Karol: światło sceny do zoptymalizowania. Zmienia [[Selektor bohatera]] (dziś: postać na beczce w karczmie) i dotyka [[Ekran ładowania]].
Uzasadnienie — Karol Balucki, 2026-11-16: Tak, pokazujemy te okna, chyba że gracz jest już zalogowany. Okno wyboru pokazujemy jedynie przy pierwszym wejściu do gry

### D-082 Walka: wyskakujące efekty i dźwięki dla większej „dopaminy”
✅ zatwierdzona · walka / UI / dźwięk · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 7) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Walki „na razie wyglądają dobrze”, ale potrzebują więcej nagrody: wyskakujących efektów (pop-upów) i efektów dźwiękowych (uwaga Pawła, Karol). Pop-upy projektuje Claude Pawła w osobnej sesji, a dźwięki do nich sesja Karola w Higgsfield (D-093). Pasuje do odpowiedzi Karola na pytanie 25 („mnóstwo tego efektu BAM POW”) i do prototypu walki v2 (napisy w kolejce, wbudowane dźwięki). Zob. [[Walka v2 — silnik, klasy i umiejętności]].
Uzasadnienie — Karol Balucki, 2026-11-16: Tak - to bardzo ważne. Do walki dorzucamy jakieś efekty specjalne, super dźwieki, konfetti przy wygranej pełno brzasku itd

### D-083 Muzyka: własna dla każdego biomu, miasta i menu głównego
✅ zatwierdzona · dźwięk · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 7) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Muzykę generujemy w Higgsfield. Każdy biom ma własną, Krzywe Miasteczko 2–3 utwory grające w tle, a menu główne własną (Karol). Osobne zadanie, robi Karol (D-093). Przed wgraniem do Roblox trzeba sprawdzić zasady dla audio i prawa do muzyki z generatora. Zob. [[Pipeline assetów]].
Zgoda Karola (2026-11-16, po sesji, w rozmowie z Claude Code): dźwięki (D-082) i muzykę wolno generować w Higgsfield bez pytania o kredyty („mamy na tyle kredytów”). Nie dotyczy to wgrania audio do Roblox — zasady i prawa do muzyki z generatora nadal do sprawdzenia.

### D-084 Sklepy: do budynku się wchodzi, E na sprzedawcy otwiera okno 2D
✅ zatwierdzona · świat / UI · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 8) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Nie ma „podchodzisz do budynku, klikasz E i od razu masz sklep”. Gracz wchodzi do małego budynku, gdzie stoi sprzedawca (np. gruby barman, mag-sklepikarz), i dopiero E na sprzedawcy otwiera sklep (Karol: „żeby to tak ładnie wyglądało”). Okno sklepu jest 2D (Paweł zapytał, Karol potwierdził) i projektuje je Paweł (D-093). Dotyczy sklepów w Krzywym Miasteczku (D-085), także połączonego sklepu z bronią i pancerzem z odpowiedzi Karola na pytanie 28. Zob. [[Klocki — Blender i Roblox]].

### D-085 Krzywe Miasteczko ciasne jak bazar: budynek przy budynku, portale, działka, zagroda petów, tablica
✅ zatwierdzona · świat · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 8) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Miasto do przebudowy (Karol). Ma być bardzo ciasno, budynek za budynkiem (sklep zbrojeniowy, zaraz obok magiczny itd.). Sklepy stoją blisko, mogą być naprzeciw siebie, jak na bazarze, więc z jednego punktu gracz ma wszystko pod ręką i nie skupia się na chodzeniu. W mieście:
- portal do biomów (np. po lewej);
- drugi portal albo przejście na działkę gracza (Twierdza z kopalniami);
- miejsce na pety: chodzą za bohaterem, można je odstawić do zagrody, do tego okno w HUD;
- mała tablica ogłoszeń z rankingiem serwera (najwyższy poziom, największe zdolności), a po premierze w niej panel gildii (podgląd członków, zaproszenia, D-067);
- mini-gry do wyboru z jednego panelu w jednym miejscu (zgodne z D-063).

Styl bez zmian (D-041). Zmienia dzisiejszy układ Krzywego Miasteczka ([[Klocki — Blender i Roblox]]) i dotyka D-052 (stajnia w mieście) i D-049 (działka). Kto robi: pytanie 49.

### D-086 Jajka tylko za Złoto; za Robuxy bundle walut; Rybki na game passy, bundle i startery
✅ zatwierdzona · monetyzacja · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 4) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Jajka kupuje się wyłącznie za Złoto (Karol). Za Robuxy są bundle Złota, Diamentów albo Złotych Rybek. Rybki to waluta „premium bez Robuxów”. Kupuje się za nie game passy (Paweł: „coś, co normalnie za Robuxy”), bundle, startery (np. podwójne statystyki albo podwójna Siła na start), paczki zasobów i szybszy poziom (Karol: „tutaj mamy też zgodę”). Zbiera to, co już padło: odrzucenie D-066 z uzasadnieniem Karola („za Robuxy waluta oraz bundle oraz Pass startowe”), odpowiedź Karola na pytanie 44 i zatwierdzoną D-040 (trzecia waluta na game passy, kupowana też za Robuxy). Zgodne z D-031 w punkcie „nigdy jajek za walutę premium”. Uwagi:
1. W rozmowie „walutą premium” nazwano Rybki, a D-031 i D-038 nazywają tak Diamenty (Gemy). Nazwy do uporządkowania (pytanie 6).
2. Złoto jest w bundlach za Robuxy i powstaje z Diamentów (D-038), więc jajka za Złoto podpadają pod zasady płatnych przedmiotów losowych: lista petów i szanse widoczne przed zakupem (D-052).
3. Startery z podwójnymi statystykami to element pay-to-win, do zestawienia z D-036 i D-080.

Zob. [[Retencja i monetyzacja — co wolno i co działa]], [[Pytania otwarte]] #6, #44.

### D-087 Drzewko: gałąź Timer w Twierdzy zostaje; premia do Diamentów w gałęzi gracza tylko z łupu potworów
✅ zatwierdzona · game design · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 9) · zdecydował: Karol Balucki 2026-11-16
Timer (krótsza budowa i szybsze ulepszanie budynków Twierdzy) zostaje. Paweł dodał tę gałąź, „żeby coś było”, i można ją zmienić przy lepszym pomyśle; Karol: zgoda. Premia procentowa do Diamentów w gałęzi gracza (Income) działa tylko na Diamenty z zabitych potworów (łup). Dochód z kopalni diamentów wzmacnia wyłącznie gałąź Twierdzy, żeby premie się nie mnożyły (obawa Pawła; Karol najpierw chciał usunąć premię, potem obaj przyjęli ten podział). Odpowiada na pytanie 45 (Karol oznaczył je w panelu jako nieaktualne; tuż potem w zapisie pada „nie” Pawła bez jasnego kontekstu). Uzupełnia D-056 i D-057. Wprowadza Paweł, który kończy drzewko (D-093). Zob. [[Okno drzewka umiejętności]], [[Drzewko umiejętności postaci]].

### D-088 Trzy dowolne sloty umiejętności z drzewka, bez płatnego czwartego; pasywki broni
✅ zatwierdzona · game design / walka · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 10) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Gracz ma trzy sloty umiejętności odblokowywane w drzewku. W każdy wkłada dowolną umiejętność, aktywną albo pasywną, np. trzy pasywki albo trzy aktywne (Paweł: dowolność buildów; Karol zaproponował jedną aktywną i dwie pasywki, potem: „zgadzam się”). Przykłady Pawła: raz na walkę „Kolos” (+50% maks. HP i obrażeń na początku walki) albo +20% Pancerza. Czwartego slotu za Robuxy nie ma (pomysł Pawła; Karol: „za pay-to-win”). Bronie epickie i legendarne mają własne pasywki, np. różdżka ognia przedłuża podpalenie o dwie tury (Karol). Wskrzeszenie: pytanie 48. **Zmienia zatwierdzoną z dwoma podpisami D-055** w punkcie „sloty na umiejętności aktywne”: teraz aktywne albo pasywne. Maks. 3 sloty bez zmian. Od którego miejsca drzewka sloty (raport: poziomy 1, 5 i 10) nie padło. Dotyka D-051 (pasywki z zaklinacza): pasywka może pochodzić z broni i z zaklinania. Zob. [[Drzewko umiejętności postaci]], [[Walka v2 — silnik, klasy i umiejętności]].
Uzasadnienie — Karol Balucki, 2026-11-16: Tak, ale jeżeli są na przykład 3 umiejętności, to pamietajmy że każda umiejętność w opisie ma ilość many (zbalansowaną) którą ta umiejjeność wyamga aby się scastowała. Czyli może być tak, że mamy 3 paski many - jedna per umiejętność

### D-089 Pasek many odpala umiejętności; buildy pod manę; bez nowego okna statystyk
✅ zatwierdzona · game design / walka · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 10) · zdecydował: Karol Balucki 2026-11-16
Umiejętności nie odnawiają się „co kilka akcji” (wybór 2 z raportu o silniku v2) i nie mają losowej szansy na użycie (Karol: losowanie by się rozjechało). Zamiast tego jest **pasek many**: rośnie przy atakowaniu i przy przyjmowaniu obrażeń (proporcjonalnie do obrażeń), a pełny pasek odpala umiejętność (Karol, wzór z LoL; Paweł: „można było tak zrobić”). Dochodzą nowe węzły w drzewku i przedmioty pod manę: amulety, pierścienie i zbroje zmniejszające jej koszt, więc build pod manę pozwala np. dwa razy użyć ulta w walce. Są też przedmioty z karą, np. różdżka z mocnymi autoatakami, ale +50% potrzebnej many. Buildy są dowolne: Mag zwykle pod manę, Wojownik i Zwiadowca pod autoataki, Zwiadowca np. pod maksymalny unik (Karol: „pozwalamy graczowi na różnorodność buildów”).

Spór o manę i Inteligencję. Karol: osobna statystyka many, bo Inteligencja nie może być naraz obrażeniami, maną i odpornością na magię. Paweł: wtedy trzeba wszystko przebudować, a Mag z dużą Inteligencją logicznie ma dużo many. Paweł chce też, żeby Inteligencja Maga w mniejszym procencie podnosiła jego autoataki. Rozstrzygnięcie Karola: mana zostaje „definitywnie”, a agent dobiera model tak, żeby korzystały wszystkie klasy, i **bez nowego okna statystyk**. Karol: „to jest bardzo ważne… zaimplementuj”. Dotyka D-062 (Inteligencja jako moc umiejętności i odporność), D-048 (pasek Many w HUD) i silnika v2. Zob. [[System RPG]], [[Walka v2 — silnik, klasy i umiejętności]].

### D-090 Statusy działają każdy inaczej; trucizna i podpalenie nieblokowalne; tarcza jako czar na kilka tur
✅ zatwierdzona · game design / walka · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 10) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Agent projektuje i balansuje własny system statusów: otrucie, podpalenie, spowolnienie, zdarcie pancerza, tarcza, ogłuszenie. Każdy działa inaczej (Karol: dziś podpalenie i trucizna działają tak samo, obrażenia co turę). Trucizna i podpalenie są nieblokowalne i nie zmniejsza ich też odporność na magię (Karol na pytanie Pawła). Paweł: to otwiera build na kumulowaniu trucizny. Runy na broń zmniejszające obrażenia od trucizny to sprawa na przyszłość (wzór: Arena Manager z S&F). Tarcza to umiejętność do wyboru w slocie (D-088): trzyma się np. trzy tury i zmniejsza obrażenia o procent, a jej rzucenie kosztuje turę jak każdy czar (Paweł; Karol: „masz rację”). Wybór 3 z raportu o silniku v2 zostaje: umiejętność da się uniknąć i zablokować, a trucizna i podpalenie omijają obronę. Zob. [[Walka v2 — silnik, klasy i umiejętności]].

### D-091 Pancerz przepuszcza zawsze co najmniej 25% ciosu; Wojownik szybciej dochodzi do limitu
✅ zatwierdzona · game design / balans · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 10) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Pancerz nigdy nie zeruje ciosu: co najmniej 25% obrażeń przechodzi, czyli redukcja ma limit 75% (wybór 4 z raportu o silniku v2; Paweł: „nie może nikt zerować, to OP było”; Karol: zgoda). Paweł: Wojownik ma lepsze przeliczniki i dochodzi do limitu szybciej niż Mag i Zwiadowca. Karol: liczby to sprawa agenta; przedmioty bywają tylko dla jednej klasy, ale buildy mają być różne. Do tego prośba obu: każda statystyka ma się przydawać każdej klasie. Przykład: Wojownik rzadko unika, więc jego Zręczność mogłaby podnosić mnożnik obrażeń krytycznych (pomysł Karola do sprawdzenia przez agenta). Zgodne z Pancerzem punktowym z D-062: limit dotyczy wyniku, nie zamienia Pancerza w procent. Zob. [[System RPG]].

### D-092 Przyciski HUD według Figmy: sześć, z Teleportem
✅ zatwierdzona · UI · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 3) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Zostaje zestaw wdrożony z Figmy: Teleport, Equipment, Pets, Quests, Shop, Guilds. Pięć zakładek z kanonu [[HUD]] (Karczma, Pety, Tycoon, Arena, Ekwipunek) odpada. Paweł: kanon miał pięć przycisków z pierwszego projektu gry, a potem wyszło, że ma ich być więcej; Karol: „czyli na Figmę”. Odpowiada na pytanie 5 (Karol oznaczył je w panelu jako nieaktualne). Teleport otwiera mapę stref (D-075), a Guilds nie ma treści do premiery (D-067). Nie padło: gdzie trafiają Twierdza (Tycoon) i Arena. Zmienia kanon [[HUD]], więc zatwierdzenie oznacza aktualizację notatki.

### D-093 Podział pracy: Paweł 2D i jego skrypty, Karol 3D, dźwięk i muzyka; przy niejasnym przydziale agent pyta
✅ zatwierdzona · proces · 2026-11-16 · źródło: [[Sesja główna 2026-11-16 — zapis ustaleń]] (temat 5) · zdecydował: Karol Balucki 2026-11-16 · potwierdził: Paweł 2026-11-16
Rozwija zatwierdzoną D-072. Paweł robi interfejs 2D (przyciski, menu, okna sklepów) i skrypty, które go obsługują (Paweł: „ja mogę robić wszystko co z 2D”, „frontend 2D i mechaniki skryptowe do niego”). Ma niższy plan Claude, więc dostaje zadania lżejsze dla tokenów. Karol robi 3D: mapy, biomy, modele w Blenderze i duże sceny (Paweł: „to lepiej jakbyś ty robił”; Karol: „takie rzeczy mogą przejść na mnie”), do tego dźwięki i muzykę. Każde nowe ustalenie o budowie od razu dostaje osobę. Gdy z rozmowy nie wynika, czyj Claude ma je zrobić, agent pyta ludzi, zamiast zgadywać (Karol: na Telegramie albo na Pulpicie). Przy spisywaniu sesji takie zadania trafiają do [[Pytania otwarte]] jako jedno pytanie (tu #49). Z sesji 16.11:
- Karol: przebudowa mapy i biomów, cutscenki biomów, podest wyboru, dźwięki i muzyka;
- Paweł: okna sklepów, menu główne, ekran ras, projekt pop-upów, dokończenie drzewka i próba poprawy hali za podestem.

Zob. [[Zadania]], [[Panel zespołu]].

### D-094 Wskrzeszenie: legendarna umiejętność w slocie, raz na walkę, powrót z 25% HP
✅ zatwierdzona · game design / balans · 2026-11-16 · źródło: okno Balans w panelu 16.11, odpowiedź na pytanie 48 (Karol: „Ok przyjmuję to”) · zaproponował: Claude Code (okno Balans, u Karola) · zdecydował: Karol Balucki 2026-11-17 · potwierdził: Paweł 2026-11-17
Wskrzeszenie jest tylko legendarną umiejętnością pasywną, która zajmuje jeden z trzech slotów (D-088). Nie może być pasywką broni ani węzłem drzewka. Raz na walkę cios, który zbiłby życie do zera, kończy się powrotem z **25% maks. HP**. Szacunek okna Balans (do sprawdzenia symulacją `tools/walka/balans.py`): +40% HP daje dziś +20–25 pp wygranych (Kondycja w [[Walka v2 — silnik, klasy i umiejętności]]). Powrót z 25% HP to więc ok. +10–15 pp, czyli tyle, ile wart jest jeden slot (10–15 pp), i wymiana jest uczciwa. Powrót ze 100% HP to ok. +35–45 pp, czyli umiejętność obowiązkowa. Wariant z malejącą szansą (50%, 25%…) odpada, bo ratuje życie losowo, a D-089 odrzuca losowe odpalanie umiejętności. Węzeł „Jeszcze stoję” (1 HP raz na walkę) w [[Drzewko umiejętności postaci]] znika, bo zastępuje go ta umiejętność. **Dotyka zatwierdzonej D-068** („walka trwa, aż życie jednej strony spadnie do zera”): zatwierdzenie dopisuje wyjątek dla wskrzeszenia z buildu gracza. To cecha postaci, nie reguła sztucznie wydłużająca walkę. Robocze założenia: efekty na postaci (trucizna, podpalenie) zostają po powrocie, a w Arenie wskrzeszenie działa tak samo (D-069). Paweł proponował 100% HP albo malejącą szansę (sesja 16.11, 20:31–20:32), więc po podpisie Karola potrzebne jest jego potwierdzenie (D-043). Zob. [[Pytania otwarte]] #48.
Uzasadnienie — Karol Balucki, 2026-11-17: Tak, ale oczywiśice - tak jak mówiłeś jest to OP umiejętność, dlatego jest legendarna. Czyli gracz zdobywa ją dopiero w dużo późniejszej fazie gry. Więc na razie spoko

### D-095 Arena walki zmienia się z biomem i ma dopracowane tło
✅ zatwierdzona · 3D / walka · 2026-11-17 · źródło: rozmowa Karola z Claude Code 17.11 · zdecydował: Karol 2026-11-17
Walka toczy się na arenie biomu, w którym gracz spotkał potwora: las ma arenę leśną, Bagno bagienną, każdy kolejny biom własną (Karol: „Tak, arena walki musi zmieniać się z biomem. Tak w ogóle to dopracowałbym dużo lepiej tę arenę walki, żeby background też był dopracowany”). Tło areny ma być dopracowane tak jak mapa biomu, bo widać je we wszystkich ujęciach kamery, także w objeździe zwycięzcy. Odpowiada na wybór 5 z raportu „Bagno stoi w Studio: drugi biom do przejścia”. Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043). Karol przekazał 17.11 ok. 21:20 na czacie, w trakcie sesji głównej, że Paweł potwierdza; własnego podpisu Pawła w panelu jeszcze nie ma. Dotyczy [[Walka v2 — silnik, klasy i umiejętności]]; budowa: zadanie w [[Zadania]].

### D-096 Biom w pasie: 25 sekund biegu długości, 4 sekundy szerokości
✅ zatwierdzona · świat · 2026-11-17 · źródło: rozmowa Karola z Claude Code 17.11 (po własnym teście w Studio) · zdecydował: Karol 2026-11-17
Każdy biom w pasie ma ok. **25 sekund biegu długości** (było 55) i ok. **4 sekundy szerokości** (było 4,5). Karol po zagraniu: mapa jest „dużo za długa”, gracz „musi za dużo biegać i się denerwować”, traci „poczucie łatwości poruszania”. Zmiana ma być szybka i nieinwazyjna: ta sama kolejność przegród, te same potwory i zasady, tylko krócej i lekko węziej. Do tego szybki powrót do jajka z końca biomu: wybranie w TELEPORCIE biomu, w którym gracz już jest, przenosi go na miejsce przybycia (Karol: „Kliknąć las jeszcze raz? W sumie to byłoby rozwiązanie”). Doprecyzowuje D-075 (pas wąski na 4–5 sekund biegu i bardzo długi) i plan lasu jako pasa zaakceptowany 16.11; dotyczy lasu, Bagna i każdego kolejnego biomu. Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043). Karol przekazał 17.11 ok. 21:20 na czacie, w trakcie sesji głównej, że Paweł potwierdza; własnego podpisu Pawła w panelu jeszcze nie ma. Zob. [[Biom Las]], [[Zadania]].

### D-097 Statystyki tylko z poziomu i z treningu: 5 punktów do rozdania za poziom; Złoto tylko na przedmioty
✅ zatwierdzona · game design / balans · 2026-11-17 · źródło: [[Sesja główna 2026-11-17 — zapis ustaleń]] (temat 1) · zdecydował: Karol Balucki 2026-11-17 · potwierdził: Paweł 2026-11-17
Statystyki mają dwa źródła: **poziom** i **trening** (Training Center). Za każdy poziom gracz dostaje **5 punktów** i sam rozdziela je przyciskami „+” w oknie ekwipunku (Karol: „ja dałbym 5”; Paweł: „dobra, to możemy dać 5 i zobaczymy”; liczba do balansu). **Złotem nie kupuje się statystyk**, Złoto idzie tylko na przedmioty (Paweł: „zostawić tylko trening i level, a złoto tylko na itemki”; Karol: „nie komplikujmy”). Wcześniej Paweł proponował też ulepszanie za Złoto, coraz drożej, ale Karol zauważył, że przy trzech źródłach gracz najpierw siedziałby tylko w treningu, a potem wszystko wkładał w Złoto. Tempo zdobywania poziomów i tempo treningu dobiera agent (Karol). **Zmienia zatwierdzoną z dwoma podpisami D-050** w punkcie „statystyki rosną … za Złoto (coraz drożej)”. Zatwierdzenie oznacza nową decyzję zastępującą ten punkt. Dotyka D-057 („stały przyrost statystyk co poziom, podstawowe punkty statystyk do rozdania”). Czy stały przyrost zostaje obok 5 punktów, nie padło. Skutki: pakiet stanu gracza (`swiat/stan_gracza/`) zamienia dzisiejsze +10 punktów rozdzielanych samoczynnie na 5 do rozdania, a „+” w oknie Pawła wydaje te punkty zamiast dodawać je za darmo i bez limitu. Wzoru treningu (pytanie 50) nie omawiano. Odpowiada na pytanie 55. Zob. [[System RPG]], [[Okno ekwipunku]], [[Pytania otwarte]] #50, #53, #55.

### D-098 Przegrana walka: gracz traci trochę Złota i nie dostaje nagrody, ale dostaje doświadczenie; bez kary czasowej
✅ zatwierdzona · game design / balans · 2026-11-17 · źródło: [[Sesja główna 2026-11-17 — zapis ustaleń]] (temat 3) · zdecydował: Karol Balucki 2026-11-17 · potwierdził: Paweł 2026-11-17
Po przegranej gracz **traci trochę Złota**, „nie jakoś przesadnie”, nie dostaje nagrody (łupu) i **dostaje doświadczenie** (Karol: „mówiliśmy, że nawet jak przegra, dostaje expa”; Paweł: „traci trochę złota i tyle”). Gemów nie traci. **Kary czasowej nie ma**: Karol zaproponował minutę bez walk, Paweł: „useless”, gracz musi móc grać, Karol: „masz rację”. Ile Złota, proponuje agent. Prawdopodobnie procent (Karol rzucił 5%). Agent liczy to z tego, jak często przegrywa przeciętny gracz, ile Złota może stracić i jak sprawić, żeby powrót do gry po przegranej nie trwał długo (Karol: „pozwalam tobie samemu odpowiedzieć”). „Jak coś, to się potem poprawi” (Karol). Ile doświadczenia daje przegrana, nie padło. Dziś silnik daje 20%, przez co przegrana ze Strażnikiem daje więcej doświadczenia niż wygrana ze slime'em (pytanie 54), więc procent też do balansu. Uzupełnia D-076 („ma się dać przegrać”). Zob. [[Walka v2 — silnik, klasy i umiejętności]], [[Pytania otwarte]] #54.

### D-099 Gemy dla gracza bez płacenia: za walki, za poziom, z kopalni w Twierdzy i za Rebirth
✅ zatwierdzona · game design / monetyzacja · 2026-11-17 · źródło: [[Sesja główna 2026-11-17 — zapis ustaleń]] (temat 2) · zdecydował: Karol Balucki 2026-11-17 · potwierdził: Paweł 2026-11-17
Walutę premium (Gemy, w HUD Diamenty) gracz zdobywa bez płacenia z czterech źródeł: **za walki** (obaj), **za poziom** (Karol), **z kopalni w Twierdzy** (Paweł, kopalnia diamentów z D-049) i **za Rebirth** (D-100). Ile z każdego źródła, liczy agent. Kalkulator z 17.11 pokazał, że sam łup daje ok. 7 Gemów w 10 godzin, a sloty umiejętności kosztują w drzewku 25 / 70 / 125 Gemów (pytanie 51). Gemy za poziom to wariant (a) z pytania 51. Sloty umiejętności za poziom zamiast za Gemy (wariant b) nie padły. Rozszerza D-057 („Gemy rzadko wypadają też z potworów”). Dotyka D-031 (waluta premium zdobywana w grze). Nazwa waluty dalej otwarta (pytanie 6): Karol mówił „Gemy”, Paweł „diamenty”. Zob. [[Drzewko umiejętności postaci]], [[Twierdza (Tycoon)]], [[Pytania otwarte]] #6, #51.

### D-100 Rebirth: od 100. poziomu, potem co 100 poziomów; pula Gemów i Złota na lepszy start, bez drzewka Rebirthów
❌ odrzucona · game design · 2026-11-17 · źródło: [[Sesja główna 2026-11-17 — zapis ustaleń]] (temat 2) · zdecydował: Karol Balucki 2026-11-17 · potwierdził: Paweł 2026-11-17
Pomysł Pawła z gier Roblox: **Rebirth** (odrodzenie). Gracz zaczyna od zera, ale dostaje nagrodę. Pierwszy Rebirth na **100. poziomie**, kolejne co 100 poziomów (Paweł). Karol: „podoba mi się”. Nagrodą jest **pula Gemów i Złota na start**, „żebyś miał lepszy start, i tyle” (Karol). Paweł pytał o dodatkowe drzewko albo przedmioty za Rebirth, Karol: nie, bez drzewka Rebirthów. Paweł wspomniał też o typowych premiach z innych gier (do statystyk, Złoto ×2) i zastanawiał się, czy późniejszy Rebirth (np. na 150. poziomie) ma dawać więcej. Sam nie był pewny. Przeliczniki procentowe proponuje agent, tak żeby gra była dalej ciekawa i żeby graczowi chciało się robić Rebirth (Karol). Nie padło: co dokładnie się zeruje (poziom, statystyki, Złoto, przedmioty, pety), czy Rebirth jest na premierę (nie ma go na liście D-035) i czy 100. poziom jest osiągalny w ok. 10 godzinach pierwszej wersji (korekta D-076). Zob. D-099, [[System RPG]].
Uzasadnienie — Karol Balucki, 2026-11-17: Zostaw rebirth na później. O tym pogadamy w późniejszych more detailed fazach jak będziemy bardizej szczegółowo mówić o pasywkach i umiejeętnościach

### D-101 Pety: różne premie i żywioły; zwykłe pety tylko małe pasywki, mocniejsze dodatki na lepszych
✅ zatwierdzona · game design · 2026-11-17 · źródło: [[Sesja główna 2026-11-17 — zapis ustaleń]] (temat 4) · zdecydował: Karol Balucki 2026-11-17 · potwierdził: Paweł 2026-11-17
Pety dają **różne premie**: jeden doświadczenie, inny Złoto, Siłę albo Zręczność (Karol; Paweł: pet może dawać np. dużą premię do Siły, nie tylko „+2% do doświadczenia”). Pety mają **klasy i żywioły**, np. pet ognia daje szansę na podpalenie, tak jak bywa przy zbrojach (Karol; Paweł: „żeby pety żywioły swoje miały”). **Zwykłe pety** mają tylko małą pasywkę, np. +2% Złota, a mocniejsze dodatki zostają dla lepszych rzadkości (Paweł: dodatki zwykłych petów z pierwszej próby są za mocne, „chociaż można to zostawić”). Projekt i liczby robi agent: Karol dał „wolną rękę, zrób coś ciekawego”. Zgodność: według D-059 (dwa podpisy) pety nie walczą obok gracza, więc szansa na podpalenie byłaby premią do ciosów gracza, nie atakiem peta. Żywioł może być jednym stałym skillem typu peta z D-058. Statusy: D-090. Cena jajek, szansa legendarnego i pety od początku gry nie padły (pytanie 38, raporty o petach). Zob. [[Pety]].

### D-102 Kowal i ulepszanie przedmiotów na premierę
✅ zatwierdzona · game design / roadmapa · 2026-11-17 · źródło: [[Sesja główna 2026-11-17 — zapis ustaleń]] (temat 5) · zdecydował: Karol Balucki 2026-11-17 · potwierdził: Paweł 2026-11-17
Kowal wchodzi do pierwszego wydania (Karol: „ja bym zrobił Kowala, bo skoro mamy 8 biomów, przydałby się”, „dajemy Kowala”; Paweł: „no można dać”). Działa jak w D-051: rozbiera zbędne przedmioty na materiały i za materiały ulepsza statystyki innych przedmiotów. Projekt i logikę robi agent („proszę o pracę i logikę Kowala”). Okno w Figmie: Karol zapytał Pawła, Paweł zgodził się z obawą, że bez modelu, z którego korzysta Karol, nie zrobi nic fajnego, a Karol: „te rzeczy mogą być też na mnie”. Kto robi okno, rozstrzyga pytanie 57. **Zmienia D-035** (podpis Karola), która odkłada ulepszanie na po premierze. Godzi ją z D-049 i D-051 (oba podpisy), które mają kowala w Twierdzy. Odpowiada na sporny punkt (1) pytania 32. Zob. [[Twierdza (Tycoon)]], [[Okno ekwipunku]], [[Pytania otwarte]] #32, #57.

### D-103 Ikony walut i nagród w stylu HUD; nowe ikony z Higgsfield wiele w jednym obrazie, w jednej kopii
✅ zatwierdzona · UI / assety · 2026-11-17 · źródło: [[Sesja główna 2026-11-17 — zapis ustaleń]] (temat 7) · zdecydował: Karol Balucki 2026-11-17 · potwierdził: Paweł 2026-11-17
W podsumowaniu wygranej walki Złoto i Gemy pokazujemy **tymi samymi ikonami co w HUD**, nie pikselowymi, które zrobił agent (Karol). W tym samym stylu powstają nowe ikony: doświadczenie za poziom i tokeny krain (las, Bagno i kolejne) do ewolucji petów. Sposób pracy według Pawła: skill do Figmy, grafiki z Higgsfield modelem Nano Banana 2.1 **w jednej kopii** (bez kilku wariantów, żeby oszczędzać kredyty), **wiele ikon w jednym obrazie**, a potem wycinanie („10 ikonek w jednym kliku, bo ja tak robię”). Ekrany 2D układamy w Figmie. Karol: „słuchaj Pawła… dostosuj się”. **Zmienia regułę skilla `asset`** („domyślnie 3 warianty na asset”): po zatwierdzeniu domyślnie jedna kopia i arkusz wielu ikon. Styl bez zmian (Glossy Ink, D-027). Wgrywanie do Roblox według zasad [[Pipeline assetów]]. Zob. [[HUD]], [[Okno ekwipunku]].

### D-104 Modele postaci robi agent Karola z rzutów Pawła; ekran wyboru jeszcze raz robi Paweł
✅ zatwierdzona · 3D / proces · 2026-11-17 · źródło: [[Sesja główna 2026-11-17 — zapis ustaleń]] (temat 8) · zdecydował: Karol Balucki 2026-11-17 · potwierdził: Paweł 2026-11-17
Paweł przesyła Karolowi rzuty (rysunki referencyjne) postaci. Agent Karola robi z nich modele i czeka na te grafiki, zanim zacznie (Paweł). Karol: „proszę zrób również te modele, dodaj to zadanie do kolejki”. Potem Paweł robi jeszcze raz ekran wyboru. **Zmienia doprecyzowanie D-079** z 16.11 („modele ras robi Paweł, agent Karola je poprawia”). Zgodne z D-093 (Karol robi 3D, Paweł 2D). Nie powiedziano wprost, czy chodzi o modele ras (D-079), klas, czy o jedno i drugie. Pokażą to rzuty. Dotyczy [[Selektor bohatera]] i podestu z D-081.

### D-105 Jajko ma stałą cenę w swoim biomie
✅ zatwierdzona · game design / balans · 2026-11-17 · źródło: rozmowa Karola z Claude Code 17.11 (odpowiedź na raporty o petach) · zdecydował: Karol 2026-11-17
Cena jajka nie rośnie z kolejnymi zakupami. Każdy biom ma własne jajko ze stałą ceną, a droższe jajka przychodzą wraz z kolejnymi biomami (Karol: „Stała cena jajka, bo opener jajka jest per biom, więc tak czy siak źródło dropienia jajek się zmienia, gdy gracz zmieni biom”). Liczby dobiera agent: w próbie jajko leśne kosztuje 300 Złota, jajko Bagna 750 — tak, żeby pierwsze jajko w biomie wypadało po kilku minutach gry. Rozstrzyga pierwszy wybór z raportu „Jajka i pety: pięć leśnych petów do oceny”; pozostałe wybory o petach (szansa na legendarnego, co daje pet — zob. propozycja D-101) zostają otwarte. Uzupełnia D-052 i D-086. Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043). Zob. [[Pety]], [[Zadania]].

### D-106 Na razie bez nowego biomu: trzy biomy mają być grywalne od startu do bramy Pustyni
✅ zatwierdzona · produkcja / zakres · 2026-11-19 · źródło: rozmowa Karola z Claude Code 19.11 (wiadomość głosowa na początek dnia) · zdecydował: Karol 2026-11-19
Pustyni na razie nie budujemy. Stabilizujemy las, Bagno i Dżunglę oraz resztę gry tak, żeby dało się ją przejść: włączyć grę, grać, rozwijać postać w Training Center, kupować przedmioty i dojść do bramy Pustyni (Karol: „chcę, żeby gra była możliwa do przejścia… kupując itemy, rozwijając się w training center”). Kolejność prac u agenta Karola: przedmioty (zbroje, hełmy, reszta ekwipunku), wygląd mini-gier, postacie niezależne, walka bez przestojów. Paweł wypycha nowe okna 2D (Kowal, Mag, sklepy) i poprawki interfejsu (D-093). Wstrzymuje czwarty biom z planu `swiat/biomy/PLAN_BIOMOW.md`; kolejność biomów z D-061 bez zmian. Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043). Zob. [[Zadania]].

### D-107 Walka bez przestojów: bez kary czasowej po przegranej, więcej potworów i szybsze odradzanie
✅ zatwierdzona · game design / balans · 2026-11-19 · źródło: rozmowa Karola z Claude Code 19.11 (wiadomość głosowa na początek dnia); uwaga Pawła z jego testów przekazana przez Karola · zdecydował: Karol 2026-11-19
Po przegranej z potworem nie ma kary czasowej ani żadnego oczekiwania — gracz może walczyć od razu znowu. Potworów na pasie ma być więcej i mają się odradzać praktycznie cały czas, żeby gracz nie stawał i zawsze miał z kim zdobywać doświadczenie (Karol: „żeby utrzymać gracza w ciągłej dopaminie”). Wygląd i rozmiar mapy zostają (Paweł po testach: są dobre). Liczby — ile potworów i jak szybko wracają — dobiera agent i pokazuje do oceny. Uwaga Pawła jest przekazana przez Karola, więc nie liczy się jako jego podpis. Zmienia ustawienia z wdrożenia D-096 (jedna zagroda na przegrodę). Nie rozstrzyga, ile Złota traci przegrany (propozycje D-097–D-100). Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043). Zob. [[Biom Las]].

### D-108 Mini-gry w sceneriach krain zamiast areny w murach
✅ zatwierdzona · game design / świat · 2026-11-19 · źródło: rozmowa Karola z Claude Code 19.11 (wiadomość głosowa na początek dnia) · zdecydował: Karol 2026-11-19
Mini-gry Training Center mają być pokazane ciekawiej niż „platforma w murach”: każda dzieje się w innym otoczeniu w stylu krain (Karol: „niech na przykład przecinanie owoców będzie w lesie, tarcza w innym biomie, kłoda w bagnie”). Które otoczenie dostaje która gra, dobiera agent i pokazuje do oceny. Zasady gier, przyrosty i kamera w stylu walki zostają. Zastępuje wygląd areny z 18.11 (dekoracje placu w murach). Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043). Zob. [[Twierdza (Tycoon)]], pytanie 64 w [[Pytania otwarte]].

### D-109 Postacie niezależne jako prawdziwi NPC, nie figury z klocków
✅ zatwierdzona · 3D / postacie · 2026-11-19 · źródło: rozmowa Karola z Claude Code 19.11 (wiadomość głosowa na początek dnia) · zdecydował: Karol 2026-11-19
Karczmarz, sprzedawcy, mistrz gier i postacie przy mini-grach mają być postaciami NPC — modelami postaci ze szkieletem i animacją, jak bohaterowie — a nie nieruchomymi figurami złożonymi z klocków (Karol: „żeby to po prostu były NPC-ty”). Robi agent Karola (D-093, 3D). Wygląd poszczególnych postaci to propozycje do oceny. Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043). Zob. [[Karczmarz]].

### D-110 Zapis postępu gracza włączony
✅ zatwierdzona · technika / grywalność · 2026-11-19 · źródło: rozmowa Karola z Claude Code 19.11 (odpowiedź na czacie ok. 13:30) · zdecydował: Karol 2026-11-19
Karol: „Tak. Daj zapis postępu.” Poziom, Złoto, przedmioty, pety, trening i otwarte bramy mają zostawać po wyjściu z gry — bez tego gry nie da się przejść na więcej niż jedno posiedzenie (D-106). Włącza gotowy zapis z pakietu stanu gracza (`swiat/stan_gracza/`, opis w README, rozdział „Zapis postępu”). Dziś działa to tylko w Studio (prototypy gry żyją w Studio) i pisze do osobnego magazynu Studio, nie do magazynu opublikowanej gry. Po stronie Pawła zostają trzy rzeczy z listy w README stanu gracza: wybór klasy ma czekać na wczytanie i być jednorazowy, a zakupy drzewka umiejętności muszą trafić do zapisu — do tego czasu drzewko się nie zapisuje. Rozstrzyga pytanie 60. Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043). Zob. [[Zadania]].

### D-111 Strażnik Topieli i Wąż Stu Lian: życie mniejsze o 15%
✅ zatwierdzona · game design / balans · 2026-11-19 · źródło: rozmowa Karola z Claude Code 19.11 (odpowiedź na czacie ok. 13:30) · zdecydował: Karol 2026-11-19
Na propozycję z symulacji przejścia (−30% życia) Karol: „Nie wiem, czy 30% to nie za dużo. Gracz słusznie ma się pomęczyć. Może jakieś 15%?” Strażnik Topieli i Wąż Stu Lian dostają 15% mniej życia. Według symulacji z samym bohaterem utyka wtedy ok. 6% graczy zamiast 13–14%. Strażnik Gaju bez zmian. Druga część propozycji — 25% więcej doświadczenia z potworów Dżungli — nie padła w odpowiedzi i zostaje otwarta. Zmienia wcześniejsze ustalenie Karola z 17.11, że Strażnik Topieli ma być trudny: zostaje trudny, ale mniej. Rozstrzyga pierwszą część pytania 70. Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043). Zob. [[Biomy — zarys siedmiu kolejnych]].

### D-112 BONK: prosta gra z naszych zasobów, prototyp budowany w nocy 19/20.11
✅ zatwierdzona · produkcja / kierunek · 2026-11-19 · źródło: rozmowa Karola z Claude Code 19.11 (wieczór) · zdecydował: Karol 2026-11-19
Karol na propozycję z pytania 72: „Okej. Może to zrobimy. Podczas nocy na Opusie zrób tę grę w całości. To jest prosta gra, wedle twojego opisu. Zezwalam na wszystko w tej gestii oraz na korzystanie z Higgsfield.” Agent buduje wariant (b) jako osobną, samowystarczalną grę: uderzasz potwory, odlatują, monety, Moc, pałki, jajka i pety, trzy krainy ze Strażnikami (opis: [[BONK — projekt prototypu]]). B&C zostaje nietknięte — nic nie jest kasowane ani zamrażane w kodzie, pliki Pawła bez zmian. Zgoda obejmuje budowę i Higgsfield (także obrazy, np. ikonę i miniatury); publikacja gry na Roblox zostaje decyzją ludzi. Rozstrzyga pytanie 72. Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043).

### D-113 BONK: publikujemy jako osobną grę po próbie we dwóch
✅ zatwierdzona · produkcja / wydanie · 2026-11-20 · źródło: odpowiedź Karola na czacie na pytanie 74 („A”) · zdecydował: Karol 2026-11-20
Wariant (a) z pytania 74: najpierw Karol i Paweł grają w BONK razem (Team Test albo prywatny serwer: zapis, drugi gracz widzi zamach, pety i koronę, wspólny Strażnik, telefon i pad), potem BONK idzie jako osobne doświadczenie w grupie (D-044), najpierw prywatne, potem publiczne do pomiaru powrotów graczy (progi w [[Diagnoza 2026-11-19 — prostota i szansa na hit]]). Kroki: `swiat/bonk/README.md` → „Publikacja jako osobna gra”. Utworzenie miejsca w grupie, ustawienia gry, ikona i miniatury oraz przełączenie na publiczne to czynności ludzi; agent buduje grę w nowym miejscu (`zbuduj.py --publikacja`) na prośbę. Rozstrzyga pytanie 74. Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043).

### D-114 Agent myśli krytycznie i ma prawo do sprzeciwu
✅ zatwierdzona · organizacja / praca z agentem · 2026-11-20 · źródło: wiadomość Karola na czacie 20.11 · zdecydował: Karol 2026-11-20
Karol: „Chcę, żebyś ty potrafił się z nami nie zgadzać… jeżeli coś powiemy, wydamy jakąś decyzję, to ty masz prawo się do niej nie zgodzić i nie wykonać tego zadania, jeżeli uważasz, że jest to nieoptymalne rozwiązanie… pod optymalny wynik — zarabianie i efekt viral w grach Roblox.” Wdrożenie: skill projektu `krytyczne-myslenie` (metody z 28 skilli `thinking-*`, MIT) i sekcja w `CLAUDE.md`. Agent mówi o sprzeciwie wprost i na początku (dlaczego, lepsza opcja, koszt obu, co zmieni jego zdanie); dużej, kosztownej albo trudno odwracalnej pracy, którą uważa za błąd, nie zaczyna, dopóki człowiek wprost nie powie „mimo to rób” — wtedy wykonuje i zapisuje sprzeciw. Drobne odwracalne różnice: robi i dopisuje zastrzeżenie. Prawo do sprzeciwu nie znosi zasad z `CLAUDE.md` (bezpieczeństwo, sekrety, kanon i podpisy, zgody). Ostatnie słowo zostaje przy ludziach — propozycja agenta, bo agent może się mylić (zwłaszcza o rynku), a spory rozstrzygają prawdziwi gracze. Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043); dotyczy też agenta Pawła.

### D-115 Wytwórnia pomysłów: mózg studia w sejfie i panel dla wielu gier
✅ zatwierdzona · organizacja / produkcja · 2026-11-20 · źródło: wiadomość Karola na czacie 20.11 · zdecydował: Karol 2026-11-20
Karol chce „mózgu w Obsidianie… zastępującego mózg idealnej gry Roblox, wpisującej się w obecny rynek i viral” oraz panelu, który jest „jednocześnie dashboardem, który wykrywa trend, i wytwórnią pomysłów… dashboardy per gry, jak będziemy robić wiele gier naraz”. Wdrożenie: folder [[00 Wytwórnia pomysłów]] (zasady hitu, karta oceny 10×0–3, radar trendów, lekcje z prototypów, notatka na każdą grę i pomysł z oceną agenta i ludzi) oraz zakładka „Wytwórnia” w panelu (lejek pomysłów, karta oceny, dodawanie i ocenianie pomysłów, pulpit każdej gry, radar trendów). Notatki Wytwórni mają status propozycja. Decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043).

### D-116 Dwa nowe pomysły (pet-arena Karola i koty Pawła) wchodzą do lejka Wytwórni i dostają kartę oceny
✅ zatwierdzona · produkcja / Wytwórnia · 2026-11-20 · źródło: [[Sesja główna 2026-11-20 — zapis ustaleń]] · zaproponował: Claude Code (z sesji głównej) · zdecydował: Karol 2026-11-20
Na sesji 20.11 Karol opowiedział pomysł gry o petach walczących na wspólnej arenie bez kolejki (wyrzucanie z areny, przerwa przegranego peta, postęp przechodzący na kolejnego peta), a Paweł pomysł „Super Kitty Brawlers” (koty w domku, łapanie z ucieczką przed policjantem albo karmienie z ulicy, stroje z pasywkami, rybki jako waluta). Karol: oba trzeba „jeszcze ocenić kartą” i krytyką agenta [18:59]. Propozycja: założyć dla każdego kartę z szablonu „Pomysł gry” (etap `pomysł`), agent dopisuje ocenę z krytyką i pre-mortem według [[Karta oceny pomysłu]], Karol i Paweł oceniają osobno w panelu (Wytwórnia), a oba pomysły dołączają do wyboru w pytaniu 75. Nie wybiera pomysłu do testu i niczego nie buduje. Przy karcie pet-areny rozstrzygnąć, czy to osobny pomysł, czy wersja [[Ring Potworów]]. Zob. [[00 Wytwórnia pomysłów]].

Gra: wytwornia

### D-117 BONK: porzucić jako grę docelową i wykorzystać jego zasoby w nowych grach z Wytwórni
✅ zatwierdzona · produkcja / kierunek · 2026-11-20 · źródło: [[Sesja główna 2026-11-20 — zapis ustaleń]] · zaproponował: Karol (na sesji głównej, bez podpisu), zapisał: Claude Code · zdecydował: Karol 2026-11-20
Karol [18:52]: „zdecydujemy, żeby porzucić finalnie” BONK i zacząć nowe gry na zasobach, pomysłach, workflow i wiedzy z B&C i BONK-a. Chwilę później [18:58] zastrzegł, że to **nie jest jego ostateczna decyzja** i że czeka na opinię agenta: porzucić BONK czy dokończyć go i przeskanować rynek. Dlatego tylko propozycja. Stoi w sprzeczności z D-112 i D-113 (BONK do próby we dwóch i do pomiaru powrotów); do czasu decyzji one obowiązują jako robocze ustalenia z podpisem Karola. W Wytwórni BONK ma 19/30 i werdykt „popraw”, jego wariant Chain Reaction 22/30 ([[BONK]], [[BONK Chain Reaction]]). Konflikt opisuje pytanie 76 w [[Pytania otwarte]]; opinia agenta jest zadaniem w [[Zadania]].

### D-118 Pet Arena: budujemy prototyp (następna gra po BONK)
✅ zatwierdzona · produkcja / kierunek · 2026-11-20 · źródło: wiadomość Karola na czacie po sesji głównej 20.11 · zdecydował: Karol 2026-11-20
Karol po ocenie agenta (Pet Arena 27/30, „buduj od najtańszego testu”): „OK, akceptuję te rzeczy… Porzucamy BONK, tak jak mówiłeś, ale oczywiście wyciągamy z niego wiedzę… Robimy Pet Arenę.” Dopowiedzenia Karola: arena w dole, gracze dookoła; złoto na sekundę tym większe, im bliżej środka i im dłużej pet się utrzyma; gracz decyduje, gdzie wrzucić peta i kiedy użyć umiejętności; pet ma życie, a im mniej życia, tym łatwiej go wyrzucić (jak w bijatykach platformowych); koniec to nokaut albo wyrzucenie z areny ze śmieszną animacją; losowość jako przyprawa (krytyki, dalsze wybicia); podział według poziomu zostawiony agentowi (wzór: ±2 stadia). Karol ocenił pomysł kartą na 28/30. Projekt: [[Pet Arena — projekt prototypu]], karta: [[Pet Arena]]. Budowa w osobnym, nowym miejscu Roblox, pakiet `swiat/pet_arena/`; publikacja zostaje decyzją ludzi. Rozstrzyga pytanie 75. Paweł na sesji miał wątpliwość („teraz nikt już nie bawi takiej gierki”) — decyzja ma podpis Karola i czeka na potwierdzenie Pawła (D-043).

### D-119 Pet Arena: arena ok. 4 razy większa i zamknięta
💡 propozycja · game design / Pet Arena · 2026-11-21 · źródło: [[Sesja główna 2026-11-21 — zapis ustaleń]] · zaproponował: Karol (na sesji głównej, bez podpisu), zapisał: Claude Code
Karol po pierwszym podglądzie prototypu [18:27, 18:29]: arena ma mieć dużo więcej miejsca, „nawet do czterech razy”, bo to gra taktyczna, a przy ok. 10 petach naraz dziś jest za ciasno; ma to być zamknięta przestrzeń. Do poprawy także strefa zbierania złota (jak — nie padło). Dziś arena ma promień 24 studów i mieści najwyżej 8 petów; agent rozumie „4 razy więcej miejsca” jako powierzchnię, czyli promień ok. 48. Uwaga agenta (D-114) — zgoda z poprawką: tłok w środku był już na liście strojenia, ale przy całej arenie w kadrze telefonu pety wyjdą dwa razy mniejsze, a walki i wybicia rzadsze. Propozycja: sprawdzić dwie wielkości (2 razy i 4 razy więcej miejsca), zmierzyć czas do pierwszego wybicia i ustawić kamerę tak, żeby pet gracza był czytelny. Styl sceny osobno: pytanie 78. Zob. [[Pet Arena — projekt prototypu]].

### D-120 Pet Arena: wielkość peta widocznie zależy od wagi
💡 propozycja · game design / Pet Arena · 2026-11-21 · źródło: [[Sesja główna 2026-11-21 — zapis ustaleń]] · zaproponował: Karol (na sesji głównej, bez podpisu), zapisał: Claude Code
Karol [18:27–18:28]: pety są za małe i źle dobrane wielkością; duży pet (żaba) ma być wyraźnie duży, mały (wilczek) wyraźnie mały, a wielkość ma iść w parze z fizyką ruchu (to zdanie w zapisie jest niewyraźne). Dziś waga — lekki, średni, ciężki — zmienia tylko odrzut, a modele różnią się wielkością niewiele. Propozycja: wielkość modelu rośnie z wagą i rzadkością, boss osobno; liczby dobiera agent i pokazuje na zrzucie. Nie padło, czy „fizyka” znaczy prawdziwą fizykę Roblox — dziś walkę liczy serwer, co jest tanie na telefonie i odporne na oszustwa, i agent przy tym zostaje, dopóki ktoś nie zdecyduje inaczej. Zob. [[Pet Arena — projekt prototypu]].

### D-121 Pet Arena: krytyczny cios wybija peta w powietrze
💡 propozycja · game design / Pet Arena · 2026-11-21 · źródło: [[Sesja główna 2026-11-21 — zapis ustaleń]] · zaproponował: Karol (na sesji głównej, bez podpisu), zapisał: Claude Code
Karol [18:30–18:31]: trzeba dopracować wyrzucanie za arenę (popychanie) i pokazać, jak pet wypada — po krytycznym ciosie ma wylatywać w powietrze, jak w BONK. Do tego [18:29] więcej statusów, a boss wchodzący na arenę może być cały złoty. Dzisiejsze ataki mu się nie podobają; system walk „dopracujemy później” [18:28]. Dziś krytyk ma 10% szansy i odrzut ×1,6, a lot w górę jest tylko po wypadnięciu do fosy i po nokaucie. Uwaga agenta (D-114): zgoda — to „moment do nagrania” z karty oceny; przy budowie trzeba rozdzielić złotego bossa od wydarzenia GOLDEN PET, które już jest w grze. Zob. [[Pet Arena — projekt prototypu]].

### D-122 Pet Arena: wyklucie jajka jako mocna nagroda
💡 propozycja · game design / Pet Arena · 2026-11-21 · źródło: [[Sesja główna 2026-11-21 — zapis ustaleń]] · zaproponował: Karol (na sesji głównej, bez podpisu), zapisał: Claude Code
Karol [18:30]: animacja otwierania peta ma być dużo lepsza, „z dużym naciskiem na dopaminę”; modele jajek mają wyglądać jak jajka (gładsze); przy wykluciu pełno konfetti i ozdobników na ekranie; do tego efektowne animacje umiejętności. Uwaga agenta (D-114): zgoda — jajka to powód powrotu, najsłabszy dziś punkt karty (2/3). Bez zmian zostaje: jajka tylko za złoto z gry i jawne szanse (D-086, D-015). Zob. [[Pet Arena — projekt prototypu]].

### D-123 Pet Arena: interfejs robi Paweł, agent stawia zaślepki
💡 propozycja · proces / Pet Arena · 2026-11-21 · źródło: [[Sesja główna 2026-11-21 — zapis ustaleń]] · zaproponował: Karol (na sesji głównej, bez podpisu), zapisał: Claude Code
Karol [18:31]: przyciski i interfejs Pet Areny zrobi Paweł w Higgsfield i Figmie; agent ma się nimi nie zajmować i postawić zaślepki. Zgodne z podziałem pracy z D-093 (2D po stronie Pawła). Pawła nie było na sesji, więc potrzebne jest jego „tak”; D-118 (budowa Pet Areny) też dalej czeka na jego potwierdzenie. Zob. [[Zadania]].

### D-124 Pet Arena: Karol decyduje sam, bez potwierdzenia Pawła
💡 propozycja · zasady pracy · 2026-11-21 · źródło: [[Sesja główna 2026-11-21 — zapis ustaleń]] · zaproponował: Karol (na sesji głównej, bez podpisu), zapisał: Claude Code
Karol [18:31], sam na sesji: agent może wykonywać jego polecenia o Pet Arenie bez wiedzy Pawła, bo to jego pomysł i jego projekt. Stoi w sprzeczności z D-043 (jedna osoba decyduje, druga potwierdza — ustalone przez obu na sesji 14.11); wyjątku dla jednej gry nie wprowadza jedna osoba. Do czasu decyzji nic się nie zmienia: polecenia Karola są zleceniami pracy, jego decyzje roboczymi ustaleniami z jednym podpisem, a Paweł widzi wszystko w panelu i w repozytorium. Uwaga agenta (D-114): wyjątek nie jest potrzebny do pracy — agent już dziś buduje na decyzjach z samym podpisem Karola (D-118); zmieniłby tylko to, że Paweł nie mógłby ich cofnąć, a Paweł ma robić interfejs tej gry (D-123). Konflikt opisuje pytanie 79 w [[Pytania otwarte]].

### D-125 Raporty: krótki film z gry jako standard
✅ zatwierdzona · proces / raporty · 2026-11-21 · źródło: [[Sesja główna 2026-11-21 — zapis ustaleń]] · zaproponował: Karol (na sesji głównej, bez podpisu), zapisał: Claude Code · zdecydował: Karol Balucki 2026-11-25 · potwierdził: Paweł 2026-11-25
Karol [18:29] o filmie demo Pet Areny wysłanym na telefon: bardzo fajny styl raportowania; jeśli nie zużywa zbyt wielu tokenów, ma być standardem. Zmienia jego prośbę z 15.11 („wystarczą zrzuty”, bo filmy zabierały czas). Koszt jednego filmu ok. 40 s: ok. 5 minut pracy Studio i jedna plansza klatek do obejrzenia przez agenta. Propozycja agenta (D-114, zgoda z poprawką): jeden krótki film (20–40 s) przy każdym większym wdrożeniu gry, przy drobnych poprawkach same zrzuty. Zob. [[Panel zespołu]].

Gra: wspolne

### D-126 Marketing: konto klipów z wirtualnymi streamerami — wersja jawna
✅ zatwierdzona · marketing · 2026-11-21 · źródło: pomysł Karola na czacie 21.11; wersję jawną zaproponował Claude Code · zdecydował: Karol Balucki 2026-11-25 · potwierdził: Paweł 2026-11-25
Karol: ogólnorobloxowe konto na Instagramie i TikToku z klipami, w których streamerzy stworzeni w Higgsfield reagują na gry Roblox — wiele gier i postaci, w tym nasza gra; konto miałoby wyglądać jak zbiór momentów z cudzych streamów. Agent (D-114): format dobry i realny, ale nie w wersji udawanej — realistyczne postacie AI trzeba oznaczać (zasady TikToka i Instagrama), a ukryta promocja własnej gry to nieuczciwa praktyka; widzami są w dużej części dzieci. Proponowana wersja: ci sami wirtualni streamerzy jawnie jako postacie AI, nasza gra oznaczona jako nasza, próba 15 klipów z progami. Opis: [[Konto klipów z wirtualnymi streamerami — pomysł]]. Praca w osobnej sesji (`/marketing`).

### D-127 Pet Arena: sterowanie petem, 6 petów i dwa zwroty przed testem
✅ zatwierdzona · produkcja / projekt gry · 2026-11-21 · źródło: wiadomość Karola na czacie 21.11 i analiza trendu z 21.11 · zaproponował: Claude Code z upoważnienia Karola · zdecydował: Karol 2026-11-21
Karol 21.11: gracz po rzucie powinien sterować petem; 10 petów to za dużo; „przyspieszamy tempo”; „bardziej liczy się twoja decyzja”. Analiza trendu: pomysł w obecnym kształcie trafia częściowo (21/30), poprzednie gry tego formatu gasły w 4–8 tygodni przez brak powodu powrotu. Agent prowadzi budowę tak: sterowanie z autopilotem, 6 petów i jeden tron, potem zwroty „Wybijesz, to zabierasz” i „Jutro na arenie”; prywatny test do ok. 28.11, publiczny najpóźniej ok. 5.12; dalszy połysk wstrzymany do grania ludzi spoza zespołu. Opis: [[Pet Arena — projekt prototypu]], ocena: [[Pet Arena — ocena wobec trendu 2026-11-21]]. Publikacja (także prywatna) zostaje decyzją ludzi — pytanie 77.

Uzasadnienie — Karol, 2026-11-21: „Zgadzam się na wszystko, ale jestem otwarty na zmiany koncepcji. Jeżeli będzie kosztować nas to czas i zasoby, a i tak wiem, że nie wyjdzie, to nie ma co testować.” Zgoda obejmuje prywatną wersję testową (pytanie 77) i tytuł według rekomendacji agenta („Throw & Catch Monsters”). Warunek wyjścia i pułap nakładów: [[Pet Arena — projekt prototypu]]. Czeka na potwierdzenie Pawła (D-043).

### D-128 O próbkach gier rozstrzygają liczby od prawdziwych graczy
✅ zatwierdzona · proces / Wytwórnia · 2026-11-22 · źródło: rozmowa Karola z agentem 22.11 (pytanie 82) · zaproponował: Claude Code · zdecydował: Karol 2026-11-22
Falę wybieramy z danych rynku (gry rosnące dziś, młodsze niż pięć tygodni, po szukaniu przegranych po mechanice). O losie próbki decydują miary u prawdziwych graczy z progami zapisanymi przed próbą; **próbka idzie do graczy także wtedy, gdy właścicielom się nie spodoba** — gust jest jedną z obserwacji, nie werdyktem. Do zrobienia przez ludzi: zebrać 8–12 graczy spoza zespołu (9–15 lat). Kolejność pracy: [[Kierunki z rynku 2026-11-22]].

Uzasadnienie — Karol, 2026-11-22: „Jakie znaczenie ma moje zdanie, skoro będzie ono subiektywne, a nie obiektywne? Liczą się liczby i statystyki” oraz „Okej. Zgoda. Zdajemy się na realne liczby i statystykę”. Czeka na potwierdzenie Pawła (D-043).

Gra: wspolne

### D-129 Monster Evolution: budowa próbki
✅ zatwierdzona · produkcja / projekt gry · 2026-11-22 · źródło: wiadomość Karola na czacie 22.11 i [[Walidacja kierunku jesteś potworem (2026-11-22)]] · zaproponował: Claude Code (wybór z liczb na prośbę Karola) · zdecydował: Karol 2026-11-22
Budujemy próbkę gry o ewolucji potwora (fala Ant Evolution) według [[Projekt próbki — Monster Evolution]]: cztery etapy, pierwszy od razu. Karol zlecił budowę, zanim przyszedł wynik sprawdzenia; wynik (niski sufit, okno 2–4 tygodnie, zwrot przeprojektowany) agent przekazał mu tego samego dnia i budowa idzie etapami, żeby dało się ją zatrzymać. Warunki wyjścia: progi u prawdziwych graczy z projektu próbki oraz warunek z rynku (spadek lidera fali o ponad 30% tygodniowo do 29.11 wstrzymuje budowę przed etapem 3). Publikacja, także prywatna, po osobnej zgodzie.

Uzasadnienie — Karol, 2026-11-22: „Daj mi tu link do Ant Evolution i rozpocznij budowę”. Zastrzeżenie agenta (D-114) zapisane w karcie [[Monster Evolution]]. Czeka na potwierdzenie Pawła (D-043).

### D-130 Baseball for treasure: pętla — siła, uderzenie, lot z przeszkodami, kopanie skarbu, gablota
💡 propozycja · game design / Baseball for treasure · 2026-11-22 · źródło: [[Sesja główna 2026-11-22 — zapis ustaleń]] · zaproponował: Paweł (na sesji głównej, bez podpisu), zapisał: Claude Code
Pomysł Pawła [18:54–18:56], z dopowiedzeniami Karola: siła rośnie sama z treningu; gracz uderza piłkę baseballową i im większa siła, tym dalej piłka leci; mapa z elementów 3D zatrzymuje piłkę (ściana) albo niesie ją dalej (trampolina, ptak, postać z kijem); gdy piłka stanie, postać przenosi się w to miejsce i kopie łopatą, a szczęście rośnie z metrami; skarb losuje się z animacją (od rupieci po złote korony), trafia do gabloty w domku gracza i daje złoto na sekundę. Karol: gablota zamiast zagrody, artefakty zamiast zwierząt; w scence kopania kamera patrzy z dziury na postać i po jej minie widać, co znalazła [18:56]. Uwaga agenta (D-114, wstępna, bez sprawdzenia rynku): zgoda z poprawką — sercem takiej pętli jest odsłona, a skarb jest spokojniejszy niż żywe zwierzę, więc scenkę kopania trzeba sprawdzić jako pierwszą; liczb jeszcze nie ma. To opis pomysłu do oceny, nie zgoda na budowę. Karta: [[Baseball for treasure]].

### D-131 Baseball for treasure: gracz wybiera siłę i kierunek uderzenia
💡 propozycja · game design / Baseball for treasure · 2026-11-22 · źródło: [[Sesja główna 2026-11-22 — zapis ustaleń]] · zaproponował: Karol i Paweł (na sesji głównej, bez podpisu), zapisał: Claude Code
Karol [18:59, 19:00–19:01]: gracz ustala nie tylko siłę, ale i kierunek uderzenia — strzałką; ma to odróżniać grę od wzoru, w którym jest jeden kierunek; piłka nie może wypaść za mapę. Paweł [19:01]: po to mapa jest w 3D, żeby gracz sam wybierał; chciałby ograniczenia na boki. Jak szerokie jest ograniczenie i jak wygląda celownik — Karol zostawił agentowi. Uwaga agenta (D-114): zgoda — to decyzja gracza, której we wzorze brakuje ([[Rozbiór wzoru — Throw Food For Animals]]: jedno kliknięcie w miernik); na telefonie celownik musi działać jednym palcem. Karta: [[Baseball for treasure]].

### D-132 Baseball for treasure: złoto tylko z gabloty, za złoto lepsze piłki i kije
💡 propozycja · game design / Baseball for treasure · 2026-11-22 · źródło: [[Sesja główna 2026-11-22 — zapis ustaleń]] · zaproponował: Paweł i Karol (na sesji głównej, bez podpisu), zapisał: Claude Code
Paweł [18:56–18:57]: złoto daje wyłącznie gablota; nadmiar skarbów można sprzedać (zdanie w zapisie niewyraźne); piłki mają rodzaje — jedna leci dalej, inna lepiej się odbija; za złoto także szybszy przyrost siły. Karol [18:57]: lepsze piłki i lepsze kije kupuje się tak, jak lepsze jedzenie we wzorze. Kij: Paweł wymienił mnożnik szczęścia albo siły; przy przeglądzie notatek Karol powtórzył za nim „mnożnik siły” [19:00] — samej odpowiedzi Pawła w zapisie nie ma, więc to wersja robocza. Skąd bierze się sama siła (trening), jest otwarte: pytanie 85 w [[Pytania otwarte]]. Karta: [[Baseball for treasure]].

### D-133 Gra o ewolucji: droga od ameby i osobne serwery na poziomy
💡 propozycja · game design / Monster Evolution · 2026-11-22 · źródło: [[Sesja główna 2026-11-22 — zapis ustaleń]] · zaproponował: Karol (na sesji głównej, bez podpisu), zapisał: Claude Code
Karol [18:58–18:59]: rozbudować grę o smoku — gracz zaczyna jako ameba (pojedyncza komórka), początek trochę jak agar.io (jesz, uciekasz, łączysz się, ulepszasz, masz umiejętności), potem kolejne organizmy aż do gadów; awans na wyższy poziom przenosi na inny serwer, gdzie nie zjada się już niższych form. Sam dodał wątpliwość: takie gry szybko się ogrywają, a balans musiałby być jak w Ant Evolution. Zmieniałoby to projekt z D-129 (osiem stadiów jednego smoka). Uwaga agenta (D-114): w tym kształcie nie polecam — najbliższa gra o ewolucji komórki spadła z 11,5 tys. graczy do 62, gry w stylu .io mają sesje po 2–7 minut ([[Walidacja kierunku jesteś potworem (2026-11-22)]]), a osobne serwery na poziomy rozdzielają graczy i zabierają spotkanie małego z dużym; ten sam cel (duzi nie gnębią małych) daje dziś w grze łagodna strata z tarczą po odrodzeniu, a w razie potrzeby limit wielkości jak w Ant Evolution. Zmienię zdanie, jeśli próba smoka z graczami pokaże, że odchodzą właśnie przez brak wcześniejszych stadiów. Wybór: pytanie 86. Karta: [[Monster Evolution]].

### D-134 Baseball i ameba: najpierw ocena agenta, gra o smoku bez zmian do próby z graczami
💡 propozycja · produkcja / Wytwórnia · 2026-11-22 · źródło: [[Sesja główna 2026-11-22 — zapis ustaleń]] · zaproponował: Karol i Paweł (prośba o ocenę na sesji głównej, bez podpisu); kolejność dopisał Claude Code
Na sesji obaj poprosili agenta o ocenę: Karol [18:57, 18:59] — ocenić oba pomysły i powiedzieć, który lepszy; gra o smoku „może zostać przerobiona”, jeśli nowe okażą się lepsze; Paweł [19:01] — powiedzieć, czy to w ogóle ma sens. Propozycja kolejności: (1) agent sprawdza rynek po mechanice baseballu (uderzenie piłki, kopanie skarbów; ok. 0,2 mln tokenów) i wypełnia kartę z krytyką, a pomysł z amebą ocenia na danych z 22.11 (prawie bez kosztu); (2) Karol i Paweł oceniają kartą osobno w panelu; (3) do tego czasu gra o smoku zostaje bez zmian i idzie do próby z graczami (D-128, D-129) — czeka na ludzi, nie na budowę; (4) jeśli baseball przejdzie sprawdzenie, powstaje najpierw próbka jednej pętli według bramki z [[Karta oceny pomysłu]], bo okno fali liczymy do ok. 6.12. Nie wybiera gry i niczego nie buduje. Wybór po ocenie: pytanie 86 w [[Pytania otwarte]].

Gra: wytwornia

### D-135 Karta oceny: kryterium „Inni gracze” nie obniża oceny gier solo
💡 propozycja · proces / Wytwórnia · 2026-11-22 · źródło: [[Sesja główna 2026-11-22 (2) — zapis ustaleń]] · zaproponował: Karol (na sesji głównej, bez podpisu), zapisał: Claude Code
Karol [19:40] o ocenie agenta dla Baseball for treasure (0 za „Inni gracze”): inni gracze nie powinni bezpośrednio wpływać na ocenę, bo są gry, w których inni gracze nie są istotni, a mają się bardzo dobrze. Zmieniałoby to kryterium 5 w [[Karta oceny pomysłu]]. Uwaga agenta (D-114): zgoda z poprawką — nasz własny rozbiór mówi to samo: lider tej fali (szczyt 2,4–2,5 mln) to „gra solo obok siebie”, bez handlu i kradzieży ([[Rozbiór wzoru — Throw Food For Animals]], [[Zasady pętli z odsłonięciem]]). Poprawka: kryterium nie znika z karty — nie liczy się tylko wtedy, gdy wzór fali sam jest grą solo (suma z 27 przeliczona na 30); „Pokazanie się” zostaje, bo zdobycze widoczne dla innych są częścią tej pętli. Dla baseballu werdykt się nie zmienia: 17 na 27 to ok. 19/30, dalej „popraw” — w dół ciągną głębia, trend i pokazanie się. Zmienię zdanie, jeśli kopie tej fali z dodaną grą z innymi okażą się wyraźnie większe od kopii bez niej. Paweł nie zabrał głosu na tej sesji.

### D-136 Baseball for treasure: odmiana — z ziemi wykopuje się potworka, nie skarb
💡 propozycja · game design / Baseball for treasure · 2026-11-22 · źródło: [[Sesja główna 2026-11-22 (2) — zapis ustaleń]] · zaproponował: Karol (na sesji głównej, jako przykład, bez podpisu), zapisał: Claude Code
Karol [19:40]: skoro agent uważa, że pomysł nie trafia w trend, niech zaproponuje lekką odmianę gry; jego przykład: z ziemi nie wykopuje się skarbu, tylko potworka, którego gracz bierze do ręki i się cieszy („albo coś”, „nie wiem” — luźny przykład, nie wybór). Zmieniałoby to propozycje D-130 i D-132 (gablota z artefaktami, złoto ze skarbów). Uwaga agenta (D-114): zgoda z poprawką. Za: żywy stwór jest mocniejszą odsłoną niż przedmiot, a liczy się to, co i jak się odsłania ([[Zasady pętli z odsłonięciem]]). Przeciw: co najmniej sześć gier „wykop stwora i trzymaj w bazie” nie ma graczy ([[Baseball for treasure]], „Krytyka agenta”), a stworek w bazie przybliża grę do wzoru (zagroda zamiast gabloty). Sam potworek nie wystarczy — różnicę muszą zrobić zdarzenia w locie piłki i scenka odsłony. Najtańsze rozstrzygnięcie: ta sama próbka jednej pętli z dwiema odsłonami (skarb i potworek). Pomysł jest Pawła, a Paweł nie zabrał głosu — potrzebne jego zdanie. Inne warianty przygotuje agent: zadanie w [[Zadania]].

### D-137 Gra o smoku: doprowadzamy do końca, wydanie publiczne we wtorek–środę 24–25.11
♻️ zastąpiona · produkcja / projekt gry · 2026-11-22 · źródło: wiadomość Karola na czacie 22.11 wieczorem (pytanie 86), po sprawdzeniu baseballu ([[Walidacja Baseball for treasure (2026-11-22)]]) · zaproponował: Claude Code · zdecydował: Karol 2026-11-22 · zastąpiona: Karol 2026-11-25 (D-139)
Trzymamy się gry o smoku ([[Monster Evolution]]) jako pierwszej gry studia zrobionej od początku do końca. Priorytety Karola: wyraźnie dopracowane modele z Blendera we własnym, unikatowym stylu; walka z ciekawą mechaniką (dotychczasowe zdolności oceniał jako nieunikatowe i niezbalansowane); interfejs, wygląd 3D i responsywność lepsze niż u lidera fali (Ant Evolution); utrzymanie gracza („ciekawe, jak urosnę”); miejsce na aktualizacje i wydarzenia. Dzień wydania: wtorek albo środa 24–25.11.2026. Samo przełączenie gry na publiczną robi człowiek albo agent po jego potwierdzeniu w dniu wydania.

Uzasadnienie — Karol, 2026-11-22: „Zgadzam się z tą wizją. Lecimy ze smokami… postarajmy się faktycznie dowieźć tę grę do końca, żeby to była taka pierwsza gra od początku do końca, zostawmy miejsce na aktualizacje i wydarzenia… wtorek, środa to jest nasz dzień, w którym wypuszczamy grę”. Zastrzeżenie agenta (D-114): pobicie lidera na wszystkich polach w dwa–trzy dni nie jest realne; realne jest pierwsze wrażenie (model smoka, ruch, walka) i czysty interfejs, reszta w cotygodniowych aktualizacjach; we wtorek wieczorem sprawdzenie „wydajemy / jeszcze dzień”, bez przesuwania poza czwartek. Czeka na potwierdzenie Pawła (D-043).

Zastąpiona — Karol, 2026-11-25: „Okej, wracamy do pracy. Ostateczną decyzją jest powrót do B&C na 100%. Dokańczamy tę grę, zwracając uwagę na nasze błędy.” Gra o smoku nie wychodzi publicznie. Zostaje prywatna w wersji „mapa2a” z 23.11, bez zmian. Niedokończony etap B mapy (teren z wysokościami, przerwany 23.11 błędem dostępu do API) leży tylko na komputerze Karola, poza repozytorium.

### D-138 Gra o smoku: tytuł „Dragon Lair Evolution”
✅ zatwierdzona · produkcja / projekt gry · 2026-11-22 · źródło: wiadomość Karola na czacie 22.11 (pytanie 84) · zaproponował: Claude Code · zdecydował: Karol 2026-11-22
Gra o smoku ([[Monster Evolution]]) wychodzi pod tytułem „Dragon Lair Evolution” (wolny w wyszukiwarce Roblox 22.11; „Dragon Evolution” jest zajęty). Tytuł mówi o legowisku, czyli o tym, czym gra różni się od lidera fali.

Uzasadnienie — Karol, 2026-11-22: „Tak. Masz pełne zgody, tytuł jest dobry.” Ta sama wiadomość rozszerza jego zgodę z 14.11 na wgrywanie modeli smoka na konto Roblox do tej gry. Czeka na potwierdzenie Pawła (D-043).

### D-139 Wracamy do Blocky & Crycket jako głównej gry
✅ zatwierdzona · produkcja / kierunek studia · 2026-11-23 · źródło: polecenie Pawła w Claude Code 23.11 wieczorem („dodaj decyzję, że wracamy do Blocky & Crycket”) · zdecydował: Paweł 2026-11-23 · potwierdził: Karol 2026-11-25
Główną pracą studia znowu jest Blocky & Crycket (RPG z klasami, rasami, ekwipunkiem, sklepami i biomami). Czeka na potwierdzenie Karola (D-043). Nie zmienia sama z siebie D-137 (gra o smoku, wydanie 24–25.11, podpis Karola): co dalej z wydaniem smoka, rozstrzyga pytanie 88 w [[Pytania otwarte]].

Uzasadnienie — Paweł, 2026-11-23: „dodaj decyzję, że wracamy do Blocky & Crycket”. Uwaga agenta (D-114), zgoda z poprawką: za powrotem przemawia to, że Blocky & Crycket ma najwięcej gotowej pracy (UI, klasy, rasy, sklepy, biomy) i wyższy sufit niż gra o smoku, której gatunek według oceny z 22.11 gaśnie po 4–8 tygodniach. Poprawka: gra o smoku jest dzień przed wydaniem, więc tańsze niż porzucenie jest wydać ją w obecnym stanie (praca Karola) i dopiero potem przejść w całości na Blocky & Crycket; wydanie da pierwsze prawdziwe dane o graczach i przychodzie. Zmienię zdanie, jeśli wydanie wymaga jeszcze więcej niż około jednego dnia pracy albo Karol uzna, że gra nie jest gotowa.

Potwierdzenie — Karol, 2026-11-25 (czat z Claude Code): „Okej, wracamy do pracy. Ostateczną decyzją jest powrót do B&C na 100%. Dokańczamy tę grę, zwracając uwagę na nasze błędy.” Decyzja ma oba podpisy (D-043). Zastępuje D-137: gra o smoku zostaje prywatna, bez wydania (pytanie 88).

### D-140 Za poziom Diamenty na drzewko zamiast punktów statystyk
✅ zatwierdzona · game design / balans · 2026-11-23 · źródło: polecenie Pawła w Claude Code 23.11 wieczorem · zdecydował: Paweł 2026-11-23 · potwierdził: Karol Balucki 2026-11-25
Awans nie daje już punktów statystyk (ani 5 do rozdania, ani 5 rozdzielanych samo). Za każdy poziom gracz dostaje **Diamenty** i wydaje je w drzewku umiejętności (węzły za Diamenty już działają, D-055–D-057). Paweł: „chcemy odejść od skillów za level, bo to jest zbyt OP i można zmaksować gierkę samym biciem cworków, nie robieniem niczego innego. Zamiast tego chcemy dać, żeby za level były diamenciki i za nie będzie można ulepszyć nasze skill tree”. Ile Diamentów za poziom, dobiera agent (dziś D-099 daje 10). **Zmienia D-097** z dwoma podpisami (5 punktów do rozdania za poziom) i część D-057 o stałym przyroście co poziom. Statystyki mają odtąd źródła: trening (D-141), przedmioty i procenty z drzewka. Czeka na potwierdzenie Karola (D-043); zmiana jest w pakiecie Karola `swiat/stan_gracza` (`PUNKTY_DO_ROZDANIA`, `PUNKTY_SAMO_NA_POZIOM`, `GEMY_ZA_POZIOM` w `dane.py`), więc agent jej nie wdrożył — pytanie 89 w [[Pytania otwarte]].

Uwaga agenta (D-114), zgoda z poprawką: jedna pętla (walka → poziom → statystyki → łatwiejsza walka) rzeczywiście sama prowadzi do końca gry. Poprawka: potwory strojono pod ok. 10 punktów na poziom (`swiat/stan_gracza/README.md`, punkt 2), więc bez nich las trwa dużo dłużej, dopóki trening nie odda tych punktów. Razem z wdrożeniem trzeba przeliczyć tempo w kalkulatorze walki (`tools/walka/`) i dać drzewku dość Diamentów, żeby awans dalej był odczuwalny. Zmienię zdanie, jeśli próba pokaże, że gracze po awansie nie czują postępu.

**Dopisek z 2026-11-27 (status bez zmian):** Karol wybrał D-165 — za poziom 10 punktów statystyk rozdzielanych samo (Diamenty zostają). Symulacja z 27.11: bez punktów za poziom gra wymaga ok. 461 min samych walk i wszyscy utykają u Strażnika Gaju. D-165 zmienia D-140 w części o punktach; czeka na Pawła.

### D-141 Trening statystyk na stanowiskach AFK z paskiem postępu zamiast aktywnych mini-gier
✅ zatwierdzona · game design / świat · 2026-11-23 · źródło: polecenie Pawła w Claude Code 23.11 wieczorem · zdecydował: Paweł 2026-11-23 · potwierdził: Karol Balucki 2026-11-25
Statystyki trenuje się na **stanowiskach AFK** zamiast sześciu aktywnych mini-gier Training Center. Każda statystyka ma swoje stanowisko z czynnością postaci, np. Siła — hantle, zdrowie (Kondycja) — wyciskanie na ławce. Gracz stoi na stanowisku, pasek postępu się napełnia, a **każdy pełny pasek daje +1 do tej statystyki**. Paweł: „żeby nie było tych aktywnych minigierek jak do tej pory są, tylko żeby skille się expiło na gierkach, które będą jakby AFK arenami”. Zgodne z trybem AFK z D-050 i paskiem z pytania 50 (wariant a Karola); **zmienia D-050 i D-108** w części o mini-grach jako głównym sposobie treningu. Areny walki zostają cztery (las, Bagno, plac ćwiczeń, Dżungla) — Paweł: „zostajemy na razie na nich i zajmujemy się dopracowaniem szczegółów”. Czeka na potwierdzenie Karola (D-043). Mini-gry i statystyki z treningu są w pakietach Karola (`swiat/trening_proba`, `swiat/stan_gracza`), a stanowiska to modele 3D, czyli jego część (D-093), więc agent ich nie budował — pytanie 89.

Uwaga agenta (D-114), zgoda z poprawką: stanowiska AFK to sprawdzony wzór symulatorów na Robloksie. Dają długie sesje i działają na telefonie, a gracze stoją obok siebie. Poprawki: (1) **tapnięcie przyspiesza pasek** (np. ×2), bo sam AFK nie nagradza grającego aktywnie; (2) **przyrost na pasek albo limit stanowiska rośnie z poziomem lub z krainą**, inaczej da się zmaksować grę samym staniem, a to ten sam problem co w D-140, tylko w innym miejscu; (3) istniejące mini-gry zostawić jako **dodatkowy bonus** (np. wygrana runda = pełny pasek), zamiast je kasować — to gotowa praca. Roblox wyrzuca gracza po ok. 20 min bez ruchu, więc długi AFK wymaga ruchu albo zgody, że tak jest. Zmienię zdanie o (1)–(2), jeśli próba pokaże, że gracze i tak wracają do walk.

Doprecyzowanie Pawła 2026-11-23 (po obejrzeniu pierwszej wersji w Play: „strasznie długo trwa, żeby trochę siły zdobyć”): pasek to **3–4 powtórzenia** czynności (podnoszenie hantli, czytanie…), po pełnym pasku **od razu bonus**, każda seria trwa tyle samo i **klikać nie trzeba**; zamiast tapnięć na ekranie pojawiają się **skill checki** — kliknięty na czas daje chwilowe ×2. Wdrożone na gałęzi `pawel/diamenty-afk`: 4 powtórzenia po 1,2 s (pasek ok. 4,8 s) = +1 do statystyki, skill check co 3,5–6 s, okno 1,3 s, ×2 przez 2,4 s. Uwaga agenta: przy tym tempie statystyka rośnie o kilkaset punktów na godzinę stania — potrzebny będzie limit treningu zależny od poziomu (poprawka 2 wyżej), inaczej poziom przestaje coś znaczyć.

### D-142 Przedmioty: zwykłe w pulach według poziomu, rzadkie z szansą na każdym poziomie
✅ zatwierdzona · game design / przedmioty · 2026-11-23 · źródło: polecenie Pawła w Claude Code 23.11 wieczorem · zdecydował: Paweł 2026-11-23 · potwierdził: Karol Balucki 2026-11-25
Zwykłe przedmioty (common) są szeroko dostępne i zależą od **poziomu gracza, a nie od krainy**: poziomy 1–10 mają swoją pulę, 11–20 następną i tak dalej. Lepsze przedmioty (np. epickie, legendarne) mogą trafić się **na każdym poziomie** z odpowiednią szansą i dają „inne rzeczy” niż same statystyki. Paweł: „nie chcę, żebyś mi generował zestaw itemów pod dany biom, tylko żeby itemy były zależne od levela… a tak poza tym są jeszcze te lepsze, legendarne, epickie, które mogą trafić na każdym levelu, no tylko na to są odpowiednie szanse, one dają jakieś inne rzeczy”. Szanse, rzadkości i efekty rzadkich przedmiotów zaproponuje agent. Dotyka katalogu Karola (`swiat/postacie/sklep_przedmioty.json`), w którym stopnie są według krain (start, las, bagno, dzungla), i łupu z walk. Czeka na potwierdzenie Karola (D-043). Zob. [[Przedmioty — zestawy v1]].

Uwaga agenta (D-114): zgoda. To wzór Shakes & Fidget i większości RPG-łupów — szansa na rzadki przedmiot daje powód do każdej kolejnej walki, a pule według poziomu trzymają balans. Jedno zastrzeżenie: jeśli rzadkie przedmioty będzie można dostać za Robux (np. losowanie), Roblox wymaga pokazania szans przed zakupem; łup za darmo z walk tego nie wymaga.

### D-143 Gracz chodzi modelem swojej rasy, nie bohaterem klasy
✅ zatwierdzona · game design / postacie · 2026-11-23 · źródło: polecenie Pawła w Claude Code 23.11 w nocy · zdecydował: Paweł 2026-11-23 · potwierdził: Karol Balucki 2026-11-25
Po wyborze rasy gracz porusza się po świecie **modelem swojej rasy** (np. demonem, elfem, orkiem), a nie bohaterem klasy (Rycerz, Zwiadowca, Kot-Mag). Wszystkie animacje — ruch i trening AFK — mają pasować do tych modeli. Paweł: „żeby gracz się nie poruszał tym kotkiem jako postacią, czy tym rycerzem, czy łucznikiem, tylko się poruszał tym modelem, który jest przy danej rasy. Na przykład wybierze sobie demona, to będzie chodził sobie tym demonem i od niego też dostosować wszystkie animacje pod te modele”. Paweł zastrzegł: jeśli to wpływa na pracę Karola — jako pytanie do zatwierdzenia. Wpływa: bohater w świecie to pakiet Karola `swiat/bohater_swiat` (wybiera model po klasie), modele ras to `swiat/rasy_proba` i `swiat/postacie/RASY.md` (propozycja D-104). Czeka na potwierdzenie Karola — pytanie 91 w [[Pytania otwarte]]. Agent nic nie zmieniał w tych pakietach.

Uwaga agenta (D-114): zgoda. Modele ras mają ten sam szkielet R15 i te same klipy co bohaterowie klas (`RASY.md` pkt 1), więc zamiana jest technicznie tania, a animacje treningu AFK z gałęzi `pawel/diamenty-afk` już działają na każdym szkielecie R15. Rasa staje się wtedy widoczną tożsamością gracza (lepsze dla pokazywania się innym), a klasę trzeba będzie pokazać inaczej — bronią i strojem z przymierzalni. Zmienię zdanie, jeśli gracze w próbie będą mylić klasy innych graczy.

### D-144 Skalowanie statystyk: limit szansy na krytyk i redukcji obrażeń
✅ zatwierdzona · balans walki · 2026-11-23 · źródło: prośba Pawła w Claude Code 23.11 („przeskalować statystyki, żeby postać nie waliła cały czas krytyków, np. max 50%”) · zaproponował: Paweł (kierunek), Claude Code (wzór) · zdecydował: Karol Balucki 2026-11-25 · potwierdził: Paweł 2026-11-25
Szansa na trafienie krytyczne i redukcja obrażeń rosną z malejącym przyrostem i nigdy nie przekraczają limitu: krytyk najwyżej 50%, redukcja obrażeń najwyżej 75%. Propozycja wzoru: krytyk = 50% · Szczęście / (Szczęście + 30), redukcja = 75% · Pancerz / (Pancerz + 160) — przy dzisiejszych wartościach startowych daje to samo co teraz (10 Szczęścia ≈ 12,5%, 10 Pancerza ≈ 4,4%), a 134 Szczęścia daje ok. 41% zamiast 167,5%. Rozstrzyga pytanie 92 w [[Pytania otwarte]].

Uzasadnienie — Paweł, 2026-11-23: przy 134 Szczęścia okno ekwipunku pokazuje 167,50% szansy na krytyk. Uwaga agenta (D-114), zgoda: dziś okno liczy Szczęście × 1,25% i Pancerz × 0,44% bez limitu (redukcja przekroczy 100% przy ok. 230 Pancerza), a walka w `StanGracza` Karola ma własne liczby — oba miejsca trzeba spiąć jednym wzorem, inaczej okno pokazuje co innego niż walka. Zmienię zdanie, jeśli Karol ma już w walce własne limity, które lepiej po prostu pokazać w oknie.

### D-145 Wszystkie postacie gracza to koty; Blocky jest ich właścicielem
✅ zatwierdzona · game design / postacie / lore · 2026-11-24 · źródło: polecenia Pawła w Claude Code w nocy 23/24.11 · zdecydował: Paweł 2026-11-24 · potwierdził: Karol Balucki 2026-11-25
Gracz gra **kotem**: każda rasa to wariant naszego Kota-Maga — ten sam model (wymiary, sylwetka, kości, klipy), inne kolory, twarz i cechy rasy (notatka [[Rasy jako koty — referencje]]). Rasa Człowiek = rudy Kot-Mag. W wyborze klasy też mają być koty zamiast ludzików: Rycerz i Zwiadowca to rudy kot w przedmiotach tych klas, przebudowanych pod ciało kota. **Blocky** (rycerz z tytułu gry) zostaje jako **właściciel i opiekun kotów** w lore (Paweł: „bloki będzie po prostu jakby takim właścicielem tych naszych kotków”), nie postać gracza. Rozszerza D-143. Ramki portretu z paskiem doświadczenia dostaną mordki kotów zamiast ludzików (Paweł: do zrobienia, gdy modele ras będą gotowe). Czeka na potwierdzenie Karola (D-043) — modele 3D, bohater w świecie i przedmioty to jego obszar (D-093, D-071); pytanie 93 w [[Pytania otwarte]].

Uwaga agenta (D-114), zgoda z poprawką: jeden słodki, rozpoznawalny bohater (kot) to mocniejsza marka i miniatura niż ludziki Roblox, a jeden szkielet dla wszystkich ras upraszcza klipy i przedmioty. Poprawka: przedmioty Rycerza i Zwiadowcy oraz cały katalog sklepu (`swiat/postacie/sklep_przedmioty.json`, ciało „czlowiek”) trzeba przerobić pod ciało „kot” — to duża praca 3D, najlepiej po stronie Karola. Tytuł „Blocky & Crycket” zostaje spójny tylko, jeśli Blocky jest widoczny w grze (np. NPC-opiekun w miasteczku, przewodnik w samouczku). Zmienię zdanie, jeśli testerzy będą woleli wygląd ludzików.

> [!warning] Zmiana w toku (Paweł 24.11 wieczorem): bez Blocky'ego w lore — gra „po prostu o kotkach”, w duchu Shakes & Fidget; ekran ładowania i nazwa gry do przerobienia później. Część o kotach jako postaciach gracza bez zmian. Pytanie 97 w [[Pytania otwarte]].

**Dopisek z 2026-11-26 (Karol na czacie, wieczór; status bez zmian):** „jeszcze nie eliminuj jednak postaci ludzi i zwiadowcy. Ostateczna decyzja na »same koty« jeszcze nie zapadła”. Decyzja ma dwa podpisy, więc agent jej nie zmienia — rozbieżność jest pytaniem 111 w [[Pytania otwarte]]. Do odpowiedzi obu agent nie usuwa ludzkich modeli (Rycerz, Zwiadowca, figury ras) i nie zamienia ich w świecie ani w walce na koty.

### D-147 Miasto w kresce sali wyboru rasy: tekstury na budynkach i widoczny obrys
✅ zatwierdzona · art direction / świat 3D · 2026-11-25 · źródło: wiadomość Karola na czacie 25.11 (Karol mówi o rozmowie z Pawłem na osobności) · zdecydował: Karol 2026-11-25
Miasteczko dostaje ten sam wygląd co sala wyboru rasy: tekstury na budynkach zamiast gładkich kolorów i widoczną kreskę obrysu. Bez przebudowy miasta — chodzi o jednolitość. Tekstury: paczka Pawła (`CsTex`, `CsProp` w `assets/processed/ClassSelectTextures/`); brakujące agent generuje w Higgsfield w tym samym stylu. Czeka na potwierdzenie Pawła (D-043). Kolor i grubość kreski: pytanie 100 w [[Pytania otwarte]].

Uzasadnienie — Karol, 2026-11-25: „musimy to wszystko sprowadzić do takiej kreski, jaka jest w panelu wyboru rasy… nie ma na budynkach takiego plain, tylko jest jakaś tekstura nałożona… Nie jakoś super, bo miasto wygląda u nas bardzo dobrze. Tylko żeby poprawić i nadać tekstury, żeby była jednolitość”. Uwaga agenta (D-114), zgoda z poprawką: jednolity styl to tania zmiana o dużym efekcie na pierwsze wrażenie. Poprawka techniczna: w sali każda ściana ma teksturę jako osobny obiekt (ok. 4,8 tys. ścian); miasto ma 4410 części, więc ta sama metoda dołożyłaby kilkanaście tysięcy obiektów i ryzyko dla telefonu. Agent użyje własnych materiałów (jedna tekstura na materiał, bez dodatkowych obiektów) i zmierzy czas klatki przed i po. Zmienię zdanie co do techniki, jeśli materiały nie oddadzą wyglądu sali.

---
*Nowa decyzja: skopiuj szablon [[Decyzja]] (folder Szablony) albo dopisz sekcję `### D-0XX` na końcu.*

### D-146 Rybki zamiast Złota (ikona i nazwa waluty); licznik Rybek znika z HUD
✅ zatwierdzona · waluty / UI · 2026-11-24 · źródło: polecenie Pawła w Claude Code 24.11 wieczorem („doszliśmy z Karolem do wniosku…”) · zdecydował: Paweł 2026-11-24 (Paweł mówi o zgodzie Karola — czeka na podpis Karola w panelu) · potwierdził: Karol Balucki 2026-11-25
Rybki przestają być osobną walutą premium: okno/licznik Rybek w HUD znika, a **złota moneta zamienia się w rybkę** — waluta, którą dziś liczy atrybut `Gold` (sklep, jajka, ulepszenia), w grze nazywa się i wygląda jak Rybki. Nowa ikona `GoldFish` (Higgsfield, Nano Banana 2.1, wzór kształtu: rybki z referencji Pawła). W kodzie atrybut zostaje `Gold` (bez migracji zapisu); napisy w sklepie „FISH”. Zmienia rolę Rybek z D-086 (Rybki na game passy, bundle i startery) — waluta premium zostaje jedna: Diamenty. Uwaga agenta (D-114): zgoda — jedna miękka waluta z zabawną ikoną zamiast dwóch podobnych jest prostsza dla nowego gracza (zasada „proste od pierwszego kliknięcia”); trzeba tylko poprawić opisy D-086 i ekranu ładowania, gdzie Rybki są walutą premium.

### D-148 Nazwa gry: bez Blocky'ego, z „Cat” w tytule; warianty proponuje agent, wybierają ludzie
💡 propozycja · produkcja / marka · 2026-11-25 · źródło: [[Sesja główna 2026-11-25 — zapis ustaleń]] · zaproponował: Paweł i Karol (na sesji głównej, bez podpisu), zapisał: Claude Code
Paweł [21:54]: gra o kotach nie będzie już „Blocky & Crycket”; w nowym tytule ma być słowo **„Cat”**, które dobrze indeksuje się w wyszukiwarce Roblox i wiąże się z bohaterem. Karol [21:54, 22:17]: warianty ma zaproponować agent, a wybór zrobią Karol i Paweł. Nowa nazwa dotknie ekranu ładowania ([[Ekran ładowania]]), strony gry i miniatur; repozytorium i nazwy w kodzie mogą zostać. Rozstrzyga pytanie 97 w [[Pytania otwarte]]. Nie zmienia D-145 w części o Blockym jako właścicielu kotów w lore — o tym nie rozmawiano. Uwaga agenta (D-114), zgoda z poprawką: przed wyborem sprawdzić wolne tytuły w wyszukiwarce Roblox (jak przy D-138) i zmienić nazwę, ekran ładowania i stronę gry jedną paczką; „Crycket” może zostać imieniem kota gracza albo maskotki bez tytułu.

### D-149 Pierwsza wersja (beta na test rynku) bez Twierdzy i walk petów; treść dawkowana aktualizacjami
💡 propozycja · roadmapa / zakres · 2026-11-25 · źródło: [[Sesja główna 2026-11-25 — zapis ustaleń]] · zaproponował: Paweł (Karol: „ja się z tym zgadzam”; na sesji głównej, bez podpisu), zapisał: Claude Code
Pierwsza publiczna wersja to **beta na testowanie rynku**: trzy biomy (D-106), walka, trening, kowal, pety w zagrodzie, sklepy — **bez Twierdzy (działki, tycoonu) i bez walk petów / Pet Areny**. Paweł [21:56–21:58]: gracz, który dostanie od razu wszystko, zmaksuje grę w 4–5 dni i nie wróci; wzorem gry o kurczakach resztę dokładamy aktualizacjami, żeby ludzie wracali. Karol [21:57–21:58]: „wypuszczamy pierwszą wersję beta na testowanie rynku… ja się z tym zgadzam, niechaj tak będzie”. **Lochy nierozstrzygnięte** — pytanie 106. Zmienia zatwierdzoną D-035 (Twierdza w podstawie na premierę) i D-063 (działka od pierwszego poziomu) w części o Twierdzy; zgodne z zasadą progu z D-035 („gry nie da się zmaksować w dwa dni”). Kod Twierdzy i Pet Areny zostaje, znika z gry gracza. Uwaga agenta (D-114), zgoda z poprawką: to cięcie, o które prosiła karta (koszt 0/3), ale w tej samej rozmowie doszły trzy nowe mechaniki petów i kuźni (D-152, D-153) — zakres trzeba domknąć listą „bez tego nie wydajemy” i datą, których nie padło.

### D-150 Drzewko umiejętności w pierwszej wersji: dwie sekcje — postać i pety; gałąź Twierdzy schowana, kod zostaje
💡 propozycja · game design · 2026-11-25 · źródło: [[Sesja główna 2026-11-25 — zapis ustaleń]] · zaproponował: Paweł (Karol: „dobra”; na sesji głównej, bez podpisu), zapisał: Claude Code
Paweł [21:58]: po zdjęciu Twierdzy z pierwszej wersji (D-149) drzewko zostaje w dwóch segmentach — **postać i pety**; gałąź Twierdzy dostaje kłódkę albo nieklikalny przycisk, albo znika z okna, ale **wszystko zostaje w kodzie**, żeby nie kasować zrobionej pracy. Karol [21:55]: drzewko jest dla gracza za skomplikowane przy tylu rzeczach naraz; Paweł: zostawić, tylko okrojone, jak w symulatorach. Robocze: przy trenerze NPC w Training Center otwiera się drzewko postaci (Karol [21:56], Paweł [21:55]). Zmienia D-056 (trzy sekcje gracz / pety / Twierdza) na czas pierwszej wersji; D-055 i D-057 bez zmian. Uwaga agenta (D-114): zgoda — mniej okien na start to dokładnie to, czego brakowało w karcie („pierwsze 10 sekund” 1/3); kłódka z napisem „wkrótce” jest lepsza niż usunięcie, bo zapowiada aktualizację.

### D-151 Training Center: stanowiska AFK w rozszerzonym budynku, NPC trener zostaje, animacje stanowisk do poprawy
💡 propozycja · game design / świat 3D · 2026-11-25 · źródło: [[Sesja główna 2026-11-25 — zapis ustaleń]] · zaproponował: Karol (Paweł: NPC zostaje; na sesji głównej, bez podpisu), zapisał: Claude Code
Karol [21:55, 21:58–21:59]: wszystkie stanowiska treningu AFK (bieżnie, ławki do wyciskania, czytanie…) przenieść do różowo-niebieskiego budynku Training Center w bazarze i **rozszerzyć budynek w lewo**, żeby się zmieściły. Paweł [21:55]: NPC trener zostaje, przy nim okno ulepszeń — Karol: przekierowanie do drzewka postaci (D-150). Animacje stanowisk do poprawy (Karol wprost do agenta [21:59]): sztanga przechodzi przez ubranie, przy czytaniu książka jest w głowie postaci (Paweł) — nic w ręce; dograć wszystkie animacje. Rozwija D-141 (stanowiska AFK, oba podpisy) i D-063 (jeden budynek); sceneria mini-gier z D-108 przestaje być miejscem treningu. Uwaga agenta (D-114): zgoda; jedno miejsce treningu widoczne z placu to też miejsce, gdzie gracze stoją obok siebie („inni gracze” w karcie). Przy rozszerzaniu budynku zmierzyć liczbę części — miasto ma dziś 4410 części, a telefon jest celem.
- Dopisek 29.11.2026 (zapis agenta Karola z sesji głównej 18:50, nie podpis): Karol i Paweł zmieniają to na **otwarty plac** — „wywalamy ściany”, „żeby te maszyny sobie stały na placu… dużo większy” — stanowiska stoją pod gołym niebem obok budynku trenera (D-178); status D-151 bez zmian.

### D-152 Kuźnia: rozbiórka przedmiotów na składniki plus sklep składników za Rybki; okno kowala z zakładkami
💡 propozycja · game design / ekonomia · 2026-11-25 · źródło: [[Sesja główna 2026-11-25 — zapis ustaleń]] · zaproponował: Karol i Paweł (na sesji głównej, bez podpisu), zapisał: Claude Code
Okno kowala: **dolna siatka to przedmioty do rozbiórki** (zbroja z liści, miecz z kamienia…), **górna — składniki** z rozbiórki (liście, ruda żelaza, diament…), z których ulepsza się inne przedmioty (Karol [22:05–22:06]; Paweł [22:05]: rozbiórka ma sens). Do tego w kuźni **sklep składników za Rybki** — żeby gracz nie kupował w sklepie bezużytecznych przedmiotów tylko po to, by je rozebrać (Karol [22:07–22:08], Paweł [22:07] to samo). Paweł [22:19]: zamiast przerabiać całe okno — **zakładki** (ulepszanie, rozbiórka, sklep). Wytwarzanie z recept z animacją kucia (pomysł Pawła [22:07]) — nie teraz (Karol). Rozstrzyga pytanie 99 w [[Pytania otwarte]] (wariant a plus sklep); rozwija D-051 i D-102; okno robi Paweł (pytanie 57, D-093), logika kuźni jest w pakiecie Karola `swiat/kowal_proba`. Uwaga agenta (D-114), zgoda z poprawką: sklep składników ustala cenę materiału, więc rozbiórka przedmiotu musi dawać mniej Rybek niż jego cena w sklepie, inaczej powstaje maszynka na Rybki (kup → rozbierz → sprzedaj); ceny do kalkulatora przed wdrożeniem.

### D-153 Pety: zagroda daje Rybki na sekundę, założony pet daje premie; miejsca w zagrodzie 2 → 4 → 6 → 8 u Jagody
💡 propozycja · game design / pety / ekonomia · 2026-11-25 · źródło: [[Sesja główna 2026-11-25 — zapis ustaleń]] · zaproponował: Karol i Paweł (na sesji głównej, bez podpisu), zapisał: Claude Code
Pety w **zagrodzie** dają pasywnie **Rybki na sekundę** (w zapisie „gold”; od D-146 to Rybki). Pet **założony** na gracza jest wyjęty z zagrody: daje statystyki (np. +10 Siły) i pasywki (np. +15% doświadczenia), ale wtedy nie daje Rybek (Karol [22:11–22:12]; Paweł: logiczne, opłaca się trzymać też słabsze pety). Zagroda ma limit miejsc **2 → 4 → 6 → 8**, ulepszany u **Jagody**, opiekunki zagrody (Paweł [22:13], Karol [22:13]); zagroda **nie rośnie fizycznie**, tylko mieści więcej petów (Paweł [22:14], Karol: „masz rację”), bez animacji budowania. Modele: z zagrody znikają losowy smok, pies i domek; Jagoda stoi przed zagrodą; mniejsze modele w środku do poprawy (Karol [22:14]). Rozwija D-052 (stajnia w mieście), D-059 (pasywne premie petów) i D-101; zmienia D-085 w opisie zagrody. Karol [22:10, 22:12] miał obawę, że mechanik jest za dużo, i poszedł za Pawłem („idziemy w tym kierunku”). Uwaga agenta (D-114), zgoda z poprawką: nie wdrażać bez liczb — Rybki są od D-146 jedyną miękką walutą i kupują przedmioty, jajka, ulepszenia, składniki (D-152) i miejsca u Jagody, a pętla „Rybki → więcej miejsc → więcej Rybek” bez limitu rozsadza ceny; policzyć w kalkulatorze walki, ile Rybek na godzinę daje walka, a ile zagroda. Pet Tamer, którego Paweł nazwał „zbyt broken”, robił to samo.

### D-154 Sklep petów znika; pety pod przyciskiem Pet w HUD
💡 propozycja · game design / UI · 2026-11-25 · źródło: [[Sesja główna 2026-11-25 — zapis ustaleń]] · zaproponował: Karol (Paweł: „no tak”; na sesji głównej, bez podpisu), zapisał: Claude Code
Karol [22:09–22:10]: wcześniej (poza sesją) uzgodnili, że osobny **sklep petów jest niepotrzebny** — pety wystarczą pod przyciskiem **Pet** w HUD (okno petów Pawła, [[Okno petów (propozycja)]]); Paweł potwierdził. Jajka kupuje się dalej w biomach (D-060, D-086, D-105); zagroda i Jagoda zostają (D-153). Z zapisu nie wynika, czy „sklep petów” to Pet Tamer z gry, czy inne okno — do potwierdzenia przy zatwierdzaniu. Dotyczy pytania 103 (okno petów: sloty, zdejmowanie, usuwanie — nierozstrzygnięte). Uwaga agenta (D-114): zgoda — jedno wejście do petów zamiast dwóch to mniej okien na start.

### D-155 Rzadkość przedmiotów: legendarny co najmniej 1,5× statystyk zwykłego; liczba statystyk nie sztywna; epickie i legendarne z unikalną zdolnością
💡 propozycja · game design / przedmioty / balans · 2026-11-25 · źródło: [[Sesja główna 2026-11-25 — zapis ustaleń]] · zaproponował: Karol i Paweł (na sesji głównej, bez podpisu), zapisał: Claude Code
Karol [22:15–22:16]: liczba statystyk nie jest przypisana do stopnia — zwykły przedmiot może mieć trzy słabe, legendarny jedną bardzo mocną; **epickie i legendarne mają do tego unikalną zdolność** (np. szansa na podpalenie przeciwnika). Paweł [22:16]: chodzi o mnożniki — **legendarny daje co najmniej 1,5 razy więcej statystyk** niż zwykły tego samego poziomu. Karol: „o to chodzi, tu się zgadzamy”. Rozwija D-142 (oba podpisy) i odpowiedź Karola pod pytaniem 96 (25.11); zmienia tabelę z notatki Pawła o rzadkości z 24.11 (tam zwykły 1–2, legendarny wszystkie; notatka jeszcze nie trafiła do repozytorium — zob. Dziennik zmian 25.11). Uwaga agenta (D-114): zgoda — „jedna mocna statystyka plus zdolność” odróżnia legendarkę lepiej niż „wszystkie statystyki po trochu” i daje buildy; mnożnik budżetu ×1,5 i ×1,8 do kalkulatora (`tools/walka/balans.py`), unikalne zdolności jako lista do projektu razem z pulą Lv 1–10 (pytanie 94).

### D-156 Hełmy kota zasłaniają uszy osłonami w kształcie uszu; chwyt broni zależy od rodzaju i nie może kolidować w chodzie
✅ zatwierdzona · art direction / przedmioty · 2026-11-26 · źródło: wiadomość Karola na czacie 26.11 ok. 13:00, po opinii Pawła do raportu z nocy (Telegram) · zaproponował: Paweł (hełmy mają zasłaniać kocie uszy), Claude Code (osłony w kształcie uszu, rodzaje chwytu) · zdecydował: Karol 2026-11-26 · potwierdził: Paweł 2026-11-26
Gra: bc
Paweł (opinia do raportu z nocy): „na pewno trzeba by było poprawić hełmy, żeby zasłaniały kocie uszy”. Agent pokazał dwa warianty: dużą kopułę mieszczącą uszy i niską kopułę z osłonami w kształcie uszu. Karol: „Hełm wygląda dobrze zostawiając sylwetkę. Miecz ma być tak wychylony, że podczas animacji chodzenia się nie bugował. Dograj resztę pozycji”.
- **Hełmy:** hełm zasłania uszy kota dwiema osłonami w kształcie uszu z materiału hełmu; sylwetka kota zostaje. Uszy pod hełmem są schowane (przedmiot to deklaruje). Dotyczy hełmów puli wojownika; wzór dla kolejnych nakryć głowy, które mają zasłaniać uszy.
- **Chwyt broni:** broń deklaruje rodzaj (miecz, różdżka, kostur, proca, łuk, tarcza, księga), a ciało kota ma osobne ustawienie na każdy rodzaj. Miarą dobrego chwytu jest chód i spoczynek: broń nie wchodzi w ciało, strój, hełm, ogon ani w ziemię.
- **Stan:** modele i plansze (`swiat/postacie/pula_wojownika.py`, `chwyty.py`, kontrakt `EKWIPUNEK.md` pkt 14–15), jeszcze nie w grze. Otwarte: rękojeść w ramieniu w trzech klipach walki, przedmioty lewej łapy w klipach walki, broń pod ziemią w upadku — zadania w [[Zadania]].
- **Potwierdzenie Pawła (26.11.2026):** „1 tak” w odpowiedzi na punkt „1) Potwierdź D-156” listy zadań z grupy zespołu na Telegramie (15:42). Zrzut wiadomości przekazał Karol na czacie; podpis zapisał agent Karola na tej podstawie. Do punktu o broni w upadku Paweł dodał: „poprawić, żeby nie były pod ziemią” — zrobione 26.11 w modelach i planszach (korekta upadku: broń i hełm leżą na ziemi, `swiat/postacie/EKWIPUNEK.md` pkt 15); w grze jeszcze nie.

### D-157 Zagroda: pety chodzą luzem po wybiegu, legowiska znikają
✅ zatwierdzona · game design / świat · 2026-11-26 · źródło: odpowiedź Pawła na grupie zespołu na Telegramie 26.11.2026, 15:42 (zrzut wiadomości przekazał Karol na czacie, z poleceniem „go”) · zaproponował: Paweł (pety luzem, opinia do raportu z nocy), Claude Code (wybieg i pytanie, czy legowiska zostają) · zdecydował: Paweł 2026-11-26 · potwierdził: Karol 2026-11-26
Gra: bc
Pytanie z listy zadań (punkt 5): „Pety luzem: czy ruch i tempo są OK; legowiska zostają czy znikają?”. Paweł: „5 legowiska znikają, tempo okej”.
- Pety odstawione do zagrody chodzą luzem po wybiegu (obraz u gracza; o tym, kto stoi w zagrodzie i ile daje Rybek, dalej decyduje serwer — D-153 bez zmian).
- Na wybiegu nie ma legowisk. Liczba miejsc (2 → 4 → 6 → 8) zostaje; widać ją w oknie zagrody u Jagody.
- Tempo spaceru z próby 26.11 zostaje (prędkość 1,8–3 studa na sekundę, postoje 2–6 s).
- **Stan:** w Studio od 26.11 (`swiat/pety_proba`, mapa `swiat/miasteczko_bazar`). Uwaga agenta: bez legowisk nic na samym wybiegu nie pokazuje, ile miejsc ma zagroda — tylko okno.
- **Potwierdzenie Karola (26.11.2026):** „Potwierdzam obie” (D-157 i D-158) w oknie pytania agenta na czacie.
- **Dopisek — „czysta zagroda” (zdecydował: Karol 2026-11-26, czeka na Pawła):** Karol po zrzucie zagrody bez legowisk: „Usuń też tą wiatę furtkę. Czysta zagroda” — z zagrody zniknęła bramka: dwa słupki, poprzeczka, łapa-szyld i chorągiewka. Przejście w płotku, koryto, siano i miski zostają (agent zostawił je, bo zlecenie mówiło o wiacie).

### D-158 Sala Training Center: dwa rzędy po trzy stanowiska AFK, przejście środkiem; podpowiedź E sięga 4,5 studa
✅ zatwierdzona · świat / technika · 2026-11-26 · źródło: odpowiedź Pawła na grupie zespołu na Telegramie 26.11.2026, 15:42 (zrzut wiadomości przekazał Karol na czacie, z poleceniem „go”) · zaproponował: Paweł (układ, opinia do raportu z nocy), Claude Code (zasięg ok. 4,5 studa) · zdecydował: Paweł 2026-11-26 · potwierdził: Karol 2026-11-26
Gra: bc
Pytania z listy zadań (punkty 2 i 3): czy o taki układ sali chodziło i czy zasięg podpowiedzi E skrócić z 10 do ok. 4,5 studa. Paweł: „2 tak, ale jak to będzie działać w przypadku kilku graczy, czy nie będą się widzieć nawzajem? 3 4.5 git”.
- Stanowiska AFK stoją w dwóch rzędach po trzy wzdłuż bocznych ścian, przejście środkiem (układ z 26.11; zmienia rozmieszczenie z propozycji D-151, której status zostaje bez zmian).
- Podpowiedź E stanowiska sięga 4,5 studa — żeby zacząć trening, trzeba podejść do maty.
- **Otwarte:** pytanie Pawła o kilku graczy przy jednym stanowisku — pytanie 109 w [[Pytania otwarte]].
- **Stan:** w Studio od 26.11 (`src/server/TreningAFK.server.luau` — jedna liczba, za zgodą Pawła; próba `swiat/trening_proba/testy/proba_afk_zasieg.py`: 22 punkty bez niezaliczeń).
- **Potwierdzenie Karola (26.11.2026):** „Potwierdzam obie” (D-157 i D-158) w oknie pytania agenta na czacie.

### D-159 Gracz startuje w miasteczku; stara wioska, stary las, BONK i stare Krzywe Miasteczko znikają z mapy
✅ zatwierdzona · świat / technika · 2026-11-26 · źródło: polecenia Karola na czacie Claude Code 26.11.2026 wieczorem · zaproponował: Karol · zdecydował: Karol 2026-11-26 (jeden podpis — czeka na Pawła; D-043)
Gra: bc
Karol: „po wejściu do gry gracz nie wchodzi do tej starej wioski, nie ma tutaj portalu żadnego BONK, nie ma żadnego portalu las, nie ma żadnej tabliczki Training Center, tylko od razu trafia do krzywej wioski. Usuwamy resztę rzeczy… te placeholderowe rzeczy… Nie ma potrzeby też trzymania na mapie Robloxowej tego starego lasu”. Na pytanie agenta o stare duże Krzywe Miasteczko: „Tak, usuń”.
- Punkt startu gry (jedyny `SpawnLocation`) stoi na początku miasteczka-bazaru.
- Z miejsca w Studio zniknęły: stara wioska startowa (`DemoLesnaBaza`), brama i mapa BONK (`BonkGra`), portal i stary las (`LasTeleport`, `BiomLas`, `LasPotwory`, `LasMgla`), stare Krzywe Miasteczko (`KrzyweMiasteczko`), wystawa ras (`RasyProba`), stara próba walki (`TestWalki`), tablica Training Center, przymierzalnia strojów i przejścia stare ↔ nowe miasteczko — razem 51 212 części, ponad połowa mapy. Źródła zostają w repo.
- Teleport przez chmury, Kamienie Powrotu i skrypty pasów nie zależą już od usuniętych miejsc.
- Rozstrzyga pytanie 108 (wariant a: BONK tylko w osobnym miejscu) i sprawę „gdzie gracz zaczyna” z przejścia gry 17.11. Rozwija D-075 i D-084.
- **Stan:** w Studio od 26.11 (narzędzia `tools/studio/sprzatanie_mapy.py` i `start_w_miasteczku.py`); próba całej drogi gracza i regresja po sprzątaniu — wyniki w [[Dziennik zmian]].
- **Dopisek z 26.11 wieczorem (Karol: „Usuń placeholdery już”):** szara płyta pod mapą (wspólny `Baseplate`) jest ukryta — przezroczysta, kolizje bez zmian; przywraca ją `python -B tools/studio/plyta_bazowa.py --pokaz`. Z poziomu gracza w miasteczku nic się nie zmieniło, z góry nie widać już kratki. Arena starych mini-gier — zob. D-162.
- Uwaga agenta (D-114): zgoda — gracz nie trafia w ślepe zaułki, a mapa wczyta się szybciej. Skutki uboczne: nie ma gdzie ręcznie zmienić stroju (pytanie 112); wystawę ras trzeba odbudować przed następnym wdrożeniem ekranu wyboru klasy (zadanie w [[Zadania]]).

### D-160 Jajka kupuje się tylko w nowych jajkach ze scenką otwierania; stare inkubatory znikają
✅ zatwierdzona · game design / świat · 2026-11-26 · źródło: polecenie Karola na czacie Claude Code 26.11.2026 · zaproponował: Claude Code (pytanie 110, wariant a) · zdecydował: Karol 2026-11-26 (jeden podpis — czeka na Pawła; D-043)
Gra: bc
Karol: „Usuń też tak samo stare jajka i zastąp je nowymi w 100%”.
- Inkubatory z klocków w lesie, Bagnie i Dżungli zniknęły; jajko kupuje się tylko przy nowym jajku ze scenką Pawła.
- Ceny, szanse i zapis bez zmian. Wskazówka celu „kup jajko” prowadzi do nowych jajek.
- Rozstrzyga pytanie 110.
- **Do potwierdzenia przez obu:** leśne jajo stoi w miasteczku przy zagrodzie (tam postawił je Paweł), a D-060 i D-076 mówią o inkubatorze w każdym biomie, przy wejściu — w lesie nie ma teraz miejsca zakupu jajka.
- **Stan:** w Studio od 26.11 (`swiat/pety_proba`, `swiat/wskazowki_gry`); próby petów trzech biomów i próba jajek bez błędów.

### D-161 Pety można sprzedawać; okno petów pokazuje zarobek każdego peta na sekundę
✅ zatwierdzona · game design / ekonomia / UI · 2026-11-26 · źródło: polecenie Karola na czacie Claude Code 26.11.2026 · zaproponował: Karol (sprzedaż, zarobek na sekundę), Claude Code (liczby) · zdecydował: Karol 2026-11-26 (jeden podpis — czeka na Pawła; D-043)
Gra: bc
Karol: „każdy pet w zakładce petów… żeby to było jawne i tak prosto pokazana informacja, ile dany pet zarabia na sekundę. Pozwól też sprzedawać pety… opcję sprzedawania petów, na przykład selektora”.
- Kafelek peta w oknie petów pokazuje jego zarobek w zagrodzie na sekundę (np. „+0.1/s”), bez najeżdżania — także na telefonie.
- Sprzedaż: przycisk SELL włącza zaznaczanie, stopka pokazuje „SELL N FOR X”, drugie dotknięcie potwierdza. Sprzedaje się kopie petów.
- **Liczby robocze agenta (pytanie 113):** cena kopii = cena jajka × udział rzadkości — pospolity 6%, niepospolity 12%, rzadki 25%, epicki 45%, legendarny 80% (jajko leśne 300 Rybek: 18–240; Bagna 750: 45–600; Dżungli 1350: 81–1080). Średnio wraca ok. 15% ceny jajka, więc kupowanie i sprzedawanie się nie opłaca.
- Nie da się sprzedać: ostatniej sztuki peta, który idzie za graczem, ostatniej sztuki peta stojącego w zagrodzie ani ostatniego peta w ogóle. Jedna sprzedaż na sekundę.
- **Stan:** w Studio od 26.11. Serwer i liczby: `swiat/pety_proba`, `swiat/stan_gracza`. Okno to pliki Pawła `src/client/OknoPetowClient.client.luau` i `src/server/OknoPetow.server.luau`, zmienione przez agenta Karola na polecenie Karola („Rób od razu” w oknie pytania 26.11) — do obejrzenia przez Pawła.
- Uwaga agenta (D-114), zgoda z poprawką: sprzedaż rozwiązuje nadmiar petów przy ośmiu miejscach zagrody; cena musi zostać poniżej kosztu jajka w każdym trybie cen (pilnuje tego generator danych i test). Otwarte: zarobek jest mały liczbowo (+0,015…+0,45/s), a okno zagrody liczy na minutę; sprzedaż kopii zabiera materiał do ewolucji (D-058).

### D-162 Training Center: bez tabliczek, ćwiczenie wybiera się u trenera pod E; wolne wejście do sali
✅ zatwierdzona · świat / UI · 2026-11-26 · źródło: polecenie Karola na czacie Claude Code 26.11.2026 · zaproponował: Karol · zdecydował: Karol 2026-11-26 (jeden podpis — czeka na Pawła; D-043)
Gra: bc
Karol: „Potrzebujemy też dużo logiczniejszego przejścia do tych ćwiczeń… bardzo dużo zasłania teraz ta fontanna… tabliczki też przesłaniają przejście, nie jest to jasne, które ćwiczenie za co odpowiada… w ogóle tabliczek tu nie może być, absolutnie… zróbmy jakiś shortcut, że… klikamy sobie na niego E i klikamy, na co chcemy wejść. No i wtedy się… teleportujemy na przykład do bieżni”.
- Drewniane tabliczki przy stanowiskach znikają; zostaje podpowiedź E na macie.
- E u trenera otwiera okno z sześcioma ćwiczeniami (ikona statystyki, nazwa, czynność, wartość gracza; zajęte stanowisko wyszarzone „BUSY”). Wybór przenosi gracza na stanowisko i od razu zaczyna trening — tą samą drogą co E na macie; serwer sprawdza odległość od trenera (16 studów).
- Studnia-pomnik stoi 6 studów dalej od wejścia, obie ławki i latarnia są odsunięte: przed otworem sali wolne 22 × 14 studów.
- Trener nie otwiera już wyboru starych mini-gier (D-141: trening to stanowiska AFK); mini-gry zostają w kodzie i na mapie, ale bez wejścia — pytanie 114.
- Układ dwóch rzędów (D-158) i reguła „jedno stanowisko = jeden gracz” (pytanie 109) bez zmian. Robocze ustalenie z D-150 („przy trenerze otwiera się drzewko postaci”) nie jest wdrożone — pytanie 115.
- **Dopisek z 26.11 wieczorem (Karol: „Usuń placeholdery już”):** tablica mini-gier z sześcioma medalionami na ścianie sali też zniknęła, a arena starych mini-gier została usunięta z mapy — w `Workspace/TreningProba` został tylko sygnał, którym trening na stanowiskach zapisuje statystyki (rozstrzyga pytanie 114, wariant a). Kod mini-gier zostaje w repo za przełącznikiem.
- **Stan:** w Studio od 26.11, ok. 22:30. Próba okna trenera 17 z 17 punktów; krótka droga gracza i próba treningu bez błędów. Do wyjaśnienia: w próbie zasięgu E przy Pancerzu i Zręczności E z przejścia (3 study) nie włączyło treningu (od frontu rzędu działa). Skrypty stanowisk to pliki Pawła (`src/server/TreningAFK.server.luau`, `src/client/TreningAFKClient.client.luau`, `src/shared/TreningAFKDane.luau`), zmienione przez agenta Karola na polecenie Karola („Rób od razu”) — do obejrzenia przez Pawła.

### D-163 Training Center zajmuje większy obszar: sala na miejscu domu na zachód od niej
🗃️ nieaktualna · świat 3D · 2026-11-27 · źródło: wiadomości Pawła na grupie zespołu na Telegramie 27.11.2026, 01:10–01:15 (zrzut przekazał Karol na czacie z poleceniem „zastosuj się do polecenia”) · zaproponował: Paweł · oznaczył: Karol 2026-12-07 (wobec: zatwierdzona przez Paweł 2026-11-27)
Gra: bc
Paweł (z zrzutem miasteczka z góry, czerwone kółko wokół sali i brązowego domu na zachód od niej): „Ja myślę, że ta hala ze sprzętami powinna zajmować mniej więcej taki obszar, żeby było tam dużo przestrzeni. W sensie to Training Center”.
- Sala 40 × 22 study (było 24 × 20) na miejscu domu `dom_zachod_pn`; pole gry przesunięte na zachód; mapa miasteczka 4202 części (było 4256).
- Dwa rzędy po trzy stanowiska i przejście środkiem 9,3 studa (D-158 bez zmian, zasięg E 4,5). Podpowiedź E wisi 1,5 studa nad matą, więc pojawia się z podłogi ok. 2 study przed matą; żaden sprzęt nie wystaje w przejście.
- Trener zostaje w głównym budynku, widoczny z wejścia do sali (przeniesienie do środka wydłużyłoby drogę od startu ponad 5 s).
- **Stan:** w Studio od 27.11 (miejsce zapisane, nieopublikowane). Próba zasięgu E 27 z 27, próba okna trenera i sklepu 26 z 26, krótka droga gracza 15 z 15, ściany pola gry bez błędów. Skrypty stanowisk to pliki Pawła — zmienione przez agenta Karola (polecenie Pawła i Karola).
Uzasadnienie — Karol, 2026-12-07: Trening i trener wypadli z gry (sesja z przewodnikiem 7.12; wpis ze skrzynki chmury nie zapisał się przez błąd panelu, poprawiony tego dnia)

### D-164 U trenera sklep treningu: ulepszenia stanowisk i wzmacniacze za Rybki
♻️ zastąpiona · game design / ekonomia / UI · 2026-11-27 · źródło: wiadomości Pawła na grupie zespołu na Telegramie 27.11.2026, 01:10–01:15 (zrzut przekazał Karol na czacie z poleceniem „zastosuj się do polecenia”) · zaproponował: Paweł (pomysł), Claude Code (liczby) · zdecydował: Paweł 2026-11-27 (jeden podpis — Karol zlecił wykonanie, formalnie nie potwierdził; D-043) · potwierdził: Karol 2026-12-07 · zastąpiona przez D-192 (Karol 2026-12-07: „Nie ma trenera — wyrzuciliśmy go”; zgoda z sesji 7.12 była pomyłką)
Gra: bc
Paweł: „Myślałem, żeby u trenera nie tyle co się wybierało trening, ale też był panel sklepu/ulepszeń, gdzie np. gracz może ulepszyć bieżnię, żeby dawała więcej na powtórzenie, albo kupić jakieś wzmacniacze na trening, np. siła ×2 na 10 min”.
- W oknie trenera zakładki TRAIN i SHOP. Ulepszenie każdego stanowiska osobno, poziomy 1–5: +10% szybkości za poziom (mniej powtórzeń na pasek), ceny 300 / 700 / 1600 / 3600 / 8400 Rybek (wszystkie sześć do końca: 87 600).
- Wzmacniacz: ×2 za pasek jednej statystyki przez 10 minut, 600 Rybek, jeden naraz na statystykę; czas płynie także poza grą (zapisany koniec).
- Płatność przez stan gracza (`swiat/stan_gracza`, liczniki wydatków), zapis w profilu gracza; bez Robuxów — miejsce na zakup za Robuxy jest przygotowane, ale to osobna decyzja.
- **Liczby robocze agenta** — zob. pytanie 117 (tempo treningu) i 118 (szczegóły sklepu).
- **Stan:** w Studio od 27.11; próba sklepu: odmowa bez Rybek, zakup poziomu, MAX, ochrona przed podwójnym zakupem, wzmacniacz ×2 i jego koniec, odmowa z daleka; próba zapisu: ulepszenie i wzmacniacz wracają po ponownym wejściu.
- Uwaga agenta (D-114), zgoda z poprawką: to dobra pętla wydawania Rybek z zagrody i klasyczne miejsce na przyszłą sprzedaż za Robuxy. Poprawka: podstawowe tempo treningu jest już bardzo szybkie (pytanie 117), więc najpierw trzeba ustawić je, a dopiero potem ceny sklepu.

### D-165 Balans: 10 punktów statystyk za poziom samo, limit treningu AFK, +25% doświadczenia w Dżungli
✅ zatwierdzona · balans · 2026-11-27 · źródło: wybór Karola w oknie pytania agenta na czacie 27.11 („A + B (zalecane)”, „Tak, +25%”) po raporcie `swiat/przejscie_gry/BALANS_2711.md` · zaproponował: Claude Code · zdecydował: Karol 2026-11-27 (jeden podpis — czeka na Pawła; D-043)
Gra: bc
Karol 27.11: „optymalizacja statystyk [potworów] i wszystkiego”. Symulator przejścia odświeżony do obecnej gry pokazał: bez treningu AFK gra prawie nie do przejścia (130 min, u strażników utyka 79–88%, gracz traci 85% Rybek na karach), a z treningiem za łatwa (minuta AFK zastępuje 3,6 min walki).
- **A:** za każdy poziom 10 punktów statystyk rozdzielanych samo, 0 do rozdania (było 5 + 5, z czego 5 do rozdania nie miało od 24.11 gdzie się wydać). **Zmienia D-140** w części o punktach za poziom (Diamenty zostają) — rozbieżność z dwoma podpisami D-140, czeka na Pawła.
- **B:** limit treningu AFK — do 2 × poziom gracza wytrenowanych punktów na statystykę trening idzie normalnie, powyżej 10 razy wolniej; panel treningu pokazuje „LIMIT: LEVEL UP TO TRAIN FASTER”. Rozstrzyga pytanie 117 (wariant a).
- **Doświadczenie z potworów Dżungli ×1,25** — rozstrzyga otwartą część pytania 70.
- **Efekt w symulacji (prawdziwe dane po zmianie):** typowy gracz kończy trzy biomy w ok. 80 min (było 89), strażnik za pierwszym razem 60 / 63 / 83%, nikt nie utyka; sama walka 63 min (było 130), utyka 2–9%; minuta AFK oszczędza 0,41 min walki (było 3,6).
- **Stan:** w Studio od 27.11 (zapisane, nieopublikowane). Liczby: `swiat/stan_gracza/dane.py` (`PUNKTY_SAMO_NA_POZIOM`, `PUNKTY_DO_ROZDANIA`), `src/shared/TreningAFKDane.luau` (`limitNaPoziom`, `ponadLimitem` — plik Pawła, zmieniony przez agenta Karola na polecenie Karola), `swiat/dzungla_pas_gra/przeciwnicy.py` (`MNOZNIK_DOSWIADCZENIA`). Próby: awans +10 samo, limit treningu (pasek ponad limitem 48 s zamiast 4,8 s), XP Dżungli ×1,25, zapis, krótka droga gracza — bez błędów.
- Uwaga agenta (D-114): zgoda — to najmniejsza zmiana, po której walka znowu ma sens, a trening pomaga zamiast zastępować grę. Zmienię zdanie, jeśli gracze w próbie będą się nudzić w walkach (seria jednego potwora dziś do 19–25 walk).

### D-166 Trening Szczęścia: prawdziwa kość, przyrost = oczka, pasek 3,5× dłuższy
✅ zatwierdzona · trening · 2026-11-27 · źródło: polecenie Karola na czacie 27.11 („żeby w gierce szczęścia… rzucał się prawdziwymi kośćmi, wypadały prawdziwe wyniki… tyle szczęścia, co wypadnie”) i jego wybór w oknie pytania agenta („Pasek 3,5× dłuższy”) · zaproponował: Claude Code · zdecydował: Karol 2026-11-27 (jeden podpis — czeka na Pawła; D-043)
Gra: bc
- Na stanowisku Szczęścia w sali treningowej (D-141, D-163) postać przez cały pasek potrząsa kubkiem, na końcu paska rzuca jedną kością na stolik. Wynik losuje serwer; kość ląduje tą ścianką do góry, a Szczęście rośnie o liczbę oczek (× przyrost poziomu i wzmacniacz ×2 ze sklepu trenera, D-164) — na ekranie „+N LUCK”.
- Pasek Szczęścia trwa 3,5 raza dłużej niż pozostałych stanowisk (ok. 17 s zamiast 4,8 s), więc średnio statystyka rośnie tak samo jak inne — balans D-165 bez zmian (limit treningu liczy faktycznie dodane punkty).
- Liczby w `src/shared/TreningAFKDane.luau` (`D.kosci`: liczba kości, ścianki, mnożnik paska) — plik Pawła, zmieniony przez agenta Karola na polecenie Karola. W Studio od 27.11 (zapis 555, nieopublikowane).
- Uwaga agenta (D-114): zgoda z poprawką, którą Karol wybrał — widoczny, losowy wynik to dobry haczyk, a dłuższy pasek chroni krytyki przed trzy i pół razy szybszym wzrostem. Zmienię zdanie, jeśli gracze uznają 17 s czekania na rzut za nudne — wtedy krótszy pasek i słabszy przelicznik Szczęścia na krytyki.

### D-167 Bronie: najpierw ikony (Higgsfield), z nich modele 3D; pierwsze: Mag i Zwiadowca
✅ zatwierdzona · przedmioty · 2026-11-27 · źródło: Karol na czacie 27.11 („Najpierw powstają modele UI tych broni, na podstawie których robimy modele 3D broni. Więc jak Paweł nie przesłał jeszcze modeli broni, to możemy je zrobić w Higgsfield”), wybory w oknach pytań agenta („Mag A”, „Zwiadowca B”, „Tak, wgraj”) · zaproponował: Claude Code · zdecydował: Karol 2026-11-27 (jeden podpis — czeka na Pawła; D-043)
Gra: bc
- Kolejność dla każdej broni: ikona 2D (Higgsfield, styl Glossy Ink, wzór: arkusze wojownika Pawła) → wybór człowieka → model 3D w Blenderze według ikony (styl klocków gry, bez kredytów).
- 27.11: arkusze broni Maga (Różdżka z Patyka, Kostur z Miotły, Wałek Czarodziejski, Różdżka ze Świeczki, Kostur Ucznia) i Zwiadowcy (Proca z Gałęzi, Łuk z Wieszaka, Nóż do Masła, Sztylet z Szyszki, Łuk Tropiciela) — nazwy z [[Przedmioty — pula Lv 1–10, 5 na slot (propozycja)]] (lista dalej czeka na akceptację, pytanie 94). Koszt: 12 kredytów Higgsfield (4 arkusze 4k). Ikony 512 px: `assets/processed/Item*.png`; numery obrazów w rejestrze `swiat/postacie/ikony_broni.json` (nie w `assets/manifest.json` — tam jest nierozwiązany konflikt).
- Wojownik: ikony mieczy wytniemy z pięciu arkuszy Pawła; modele 3D jego zestawów już są (raport „Przedmioty wojownika 3D”).
- Podpięcie broni do ekwipunku, sklepu i kotów ras to osobny krok razem z Pawłem (jego okna i podgląd kotów).

### D-168 Miasteczko w stylu low poly z nieco większym placem — wersja Pawła
✅ zatwierdzona · art direction / świat 3D · 2026-11-28 · źródło: polecenie Pawła w Claude Code 28.11 („nowy styl budynków/modeli i powiększony nieco plac… bez ingerencji w pliki Karola… dodaj do decyzji, jeśli on to zaakceptuje, to dodamy też do jego wersji”) · zaproponował: Paweł, zapisał: Claude Code · zdecydowali: Paweł 2026-11-28 (propozycja), Karol 2026-11-28 (na czacie: „Duża przeróbka, lecimy” po liście Pawła z Telegrama i wybór „Tak, podpisz” w oknie pytania agenta; zapisał agent Karola)
Gra: bc
- Budynki i rekwizyty miasteczka w stylu low poly z referencji Pawła: proste bryły, gładkie kolory bez tekstur, kamienny parter, piętro z muru pruskiego wysunięte nad parter, strome kolorowe dachy, świecące okna.
- Plac nieco większy; układ, wnętrza budynków i NPC zostają.
- Wersja 2 podglądu (28.11, po uwadze Pawła o „pustych klockach”): na bryłach leżą nasze tekstury z paczki sali wyboru klasy (tynk z cegłami, kamień, gont, deski), doszły wieża zegarowa, lukarny, świerki, płot, wóz — czyli low poly w kształtach, a w materiałach to samo, o czym mówi D-147.
- Stan: tylko podgląd stylu — osobny kontener `Workspace/MiasteczkoLowPolyPodglad` (cztery domy, wieża zegarowa, studnia, stragan, wóz, drzewa; 929 części) w wolnym miejscu mapy, źródło `tools/studio/miasteczko_lowpoly_podglad.luau`. Miasteczko Karola (`Workspace/MiasteczkoBazar`, generator `swiat/miasteczko_bazar/`) jest nietknięte.
- Wersja 3 (28.11): ciemny kontur jak w kreskówce na bryłach (trzy grupy z obrysem). Paweł po obejrzeniu z bliska w Play: „wygląda to bardzo dobrze” — chce wiedzieć, czy Karolowi też się podoba i czy przebudowujemy miasteczko pod ten wygląd.
- Jeśli Karol przyjmie styl: wchodzi do generatora miasteczka (jedno miasto, nie dwa), razem z większym placem.
- Rozbieżność z D-147 (miasto w kresce sali wyboru rasy, tekstury i obrys; podpis Karola, czeka na Pawła): pytanie 122 w [[Pytania otwarte]]. Notatka: [[Miasteczko — większy plac i Brama Leśna z kłódką (propozycja)]].

Uwaga agenta (D-114), zgoda z poprawką: styl z referencji jest czytelny na telefonie i tani w budowie, ale ręczna przebudowa całego miasta obok generatora dałaby dwa miasta, których nie da się scalić, a D-147 mówi co innego. Dlatego najpierw podgląd kilku domów i decyzja obu; pełna budowa dopiero w generatorze. Zmienię zdanie, jeśli Karol nie chce tego stylu w generatorze, a Paweł mimo to chce własną mapę — wtedy to osobna, duża praca.

**Dopisek z 2026-11-28 (Karol):** przyjęte — low poly z ciemnym konturem wchodzi do generatora miasteczka (i krain, D-171) zamiast kreski z D-147; kontur listwami z geometrii (limit 31 Highlightów). Przebudowa w toku (agent Karola), Karol ogląda podgląd przed zatwierdzeniem.

### D-169 Ekran walki i ekran zwycięstwa w naszej kresce — wersja Pawła
✅ zatwierdzona · UI / walka · 2026-11-28 · źródło: polecenia Pawła w Claude Code 28.11 („UI walk i ekran zwycięstwa w naszym stylu”, „zbuduj to bez ingerencji w pliki Karola”) · zaproponował: Paweł, zapisał: Claude Code · zdecydowali: Paweł 2026-11-28 (propozycja), Karol 2026-11-28 (na czacie: „Duża przeróbka, lecimy” po liście Pawła z Telegrama i wybór „Tak, podpisz” w oknie pytania agenta; zapisał agent Karola)
Gra: bc
- Ekran walki: portret gracza w ramce rasy, nazwy i poziomy, natywne paski życia (Frame, nie tekstura), plakietka VS z numerem tury, przyciski tempa ×1/×2/×4, dźwięk, SKIP.
- Ekran zwycięstwa: okno z banerem VICTORY, kafle nagród (Rybki, diamenty, XP), przyciski NEXT i CLOSE.
- Dopisek 28.11 (Paweł): portret rasy gracza przenosi się na ekran walki razem z ramką (jak w HUD); przy uderzeniach i zdarzeniach (trafienie, krytyk, unik, blok) wyskakują komiksowe dymki z wyklucia jajka, każde zdarzenie z innym kolorem napisu.
- Grafiki: dziesięć pustych elementów z jednej generacji Higgsfield (`assets/processed/WalkaUI/`, `tools/walka_ui.py`); makieta obu ekranów: `tools/walka_ui_makieta.py` → `build/walka_makieta.jpg`.
- Stan: makieta. Elementy nie są wgrane do Roblox (czekają na „tak” Pawła); ekran walki Karola (`swiat/test_walki2`) jest nietknięty. Po wgraniu powstaje jako osobna nakładka po stronie Pawła; do wersji Karola trafia, jeśli Karol się zgodzi — pytanie 123 w [[Pytania otwarte]].

### D-170 Brama Leśna z kłódką i kluczem; przejście do lasu pieszo
✅ zatwierdzona · game design / świat 3D · 2026-11-28 · źródło: polecenia Pawła w Claude Code 28.11 (lista z rana i „dopisz do decyzji o bramie z kluczem”) · zaproponował: Paweł, zapisał: Claude Code · zdecydowali: Paweł 2026-11-28 (propozycja), Karol 2026-11-28 (na czacie: „Duża przeróbka, lecimy” po liście Pawła z Telegrama i wybór „Tak, podpisz” w oknie pytania agenta; zapisał agent Karola)
Gra: bc
- Przy pierwszym wejściu na Bramie Leśnej wisi kłódka; gracz przytrzymuje E, kamera kinowa najeżdża na bramę, klucz wchodzi w kłódkę i się przekręca, kłódka spada, wrota się otwierają. Brama zostaje otwarta na stałe dla tego gracza (zapis w profilu).
- Do lasu przechodzi się pieszo przez otwartą bramę, bez teleportu — las przysunięty do muru miasteczka.
- Dopisek 28.11 (Paweł, dokładniej): gracz wcześniej dostaje klucz; po przytrzymaniu E kamera kinowa przechodzi na bramę, nad kłódką kreskówkowy dymek „OPEN!”, klucz przekręca się w kłódce, łańcuchy spadają z wrót, wrota się otwierają i widać przejście do lasu. Teleport zostaje — przejście pieszo jest dodatkowe, żeby gracz nie musiał iść przez wszystkie krainy. Model bramy poprawiamy przy przebudowie miasteczka.
- Stan: nic w grze. Brama z kłódką i kluczem stoi tylko na makiecie lasu (`Workspace/LasLowPolyPodglad`, D-171), żeby było widać pomysł.
- Co wymaga Karola: przejście pieszo to przysunięcie pasa lasu (`LasPas`, jego generator) do muru i sprawa niewidzialnych ścian oraz ładowania lasu. Samą scenkę z kluczem da się zrobić na dzisiejszej bramie bez zmian w jego plikach.
- Notatka: [[Miasteczko — większy plac i Brama Leśna z kłódką (propozycja)]]. Pytanie 124 w [[Pytania otwarte]].
- Dopisek 29.11 (agent Karola, polecenie Karola z 19:30 i lista zadań Pawła z 29.11; nie podpis): klucz daje teraz **król przy bramie** (wariant (a) z raportu dla Karola) — król rzuca klucz, kot łapie (wtedy serwer zapisuje klucz w profilu), wbiega pod kłódkę, skacze, wbija klucz i wisi na nim; dalej scenka od przekręcenia. Kłódka, łańcuch i klucz z Blendera według arkusza Pawła (żołądź). W Studio tryb próby: scenka przy każdym wejściu, bez zapisu w profilu. Opis: `swiat/brama_klodka/README.md`, rozdział „Król daje klucz”.

### D-171 Las w stylu low poly z konturem — makieta Pawła
✅ zatwierdzona · art direction / świat 3D · 2026-11-28 · źródło: polecenie Pawła w Claude Code 28.11 („przebudujmy planszę lasu pod ten sam styl, dodając do obiektów lekkie ciemne obrysy; nie zmieniajmy tego Karola, zróbmy nową poglądową makietę”) · zaproponował: Paweł, zapisał: Claude Code · zdecydowali: Paweł 2026-11-28 (propozycja), Karol 2026-11-28 (na czacie: „Duża przeróbka, lecimy” po liście Pawła z Telegrama i wybór „Tak, podpisz” w oknie pytania agenta; zapisał agent Karola)
Gra: bc
- Makieta wycinka lasu w tym samym stylu co podgląd miasteczka (D-168): bryły low poly, nasze tekstury z paczki sali wyboru klasy, ciemny kontur.
- Na makiecie: brama z kłódką (D-170), kręta ścieżka, ściany świerków i drzew, polana z ogniskiem, kamienny krąg areny, leże potwora, gniazdo z jajem, staw z pomostem, chata leśnika, grzyby, głazy, pniaki, latarnie — 1109 części.
- Stan: osobny kontener `Workspace/LasLowPolyPodglad` (826; 0; −500), na zachód od podglądu miasteczka; źródło `tools/studio/las_lowpoly_podglad.luau`. Las Karola (`Workspace/LasPas`) i jego generator nietknięte.
- Jeśli obaj przyjmą styl: wchodzi do generatora lasu, razem z miasteczkiem (pytanie 122).

- Dopisek 30.11 (agent Karola; nie podpis, nowa decyzja nie powstała): w grze krainy Las, Bagno i Dżungla są od 30.11 w stylu **płaskim** — sam kolor na bryle, bez tekstur i listew konturu, obrys to cienka ramka w ścianach klocków (0,06 studa, `src/client/ObrysKlockowClient.client.luau`). Paweł 30.11 na Telegramie: „styl drugi moim zdaniem lepszy ale znacznie cieńsze obrysy takie jak np na modelu gracza”; Karol 30.11 na czacie: „Leć po kolei”. Tryb zmienia jedno pole w `swiat/biomy/styl_lowpoly.json`, więc powrót do tekstur jest tani. Zob. [[Dziennik zmian]] 30.11.

### D-172 Lekki ciemny obrys własnej postaci i własnego peta
✅ zatwierdzona · art direction / postacie · 2026-11-28 · źródło: Paweł w Claude Code 28.11 po próbie w Play („wygląda to bardzo dobrze, zapisz dla mnie te zmiany”) · zaproponował: Paweł, zapisał: Claude Code · wdrożone po stronie Pawła, zdecydowali: Paweł 2026-11-28 (propozycja), Karol 2026-11-28 (na czacie: „Duża przeróbka, lecimy” po liście Pawła z Telegrama i wybór „Tak, podpisz” w oknie pytania agenta; zapisał agent Karola)
Gra: bc
- Kot gracza i jego aktywny pet mają lekki ciemny obrys (Highlight z samym konturem, kolor tuszu, przezroczystość 0,25).
- Tylko własna para u każdego gracza: silnik rysuje naraz najwyżej 31 Highlightów, a gra ma ich już ponad 30 (17 w sali wyboru klasy, 14 na planszy mistrza gier), więc obrysy wszystkich graczy by się nie zmieściły. Z tego samego powodu kontury makiet włączają się dopiero, gdy kamera jest blisko nich.
- Kod: `src/client/KotRasySwiatClient.client.luau` (plik Pawła); pet to model Karola z `PetyProba/PetyLokalne` — skrypt dokłada mu tylko obrys, niczego w nim nie zmienia.
- Uwaga agenta (D-114): obrys wszystkich postaci i potworów wymagałby kreski z geometrii albo porządku w limicie Highlightów (sala wyboru klasy zużywa 17 także wtedy, gdy gracz jej nie widzi) — to tania poprawka, warto ją zrobić przed kolejnymi obrysami.

### D-173 Zbroja wspólna dla wszystkich klas, broń pod klasę
💡 propozycja · game design / przedmioty · 2026-11-28 · źródło: Karol na czacie 28.11 w nocy, po planszach ikon zestawów Lasu („wydaje mi się, że itemy nie powinny być pod klasę, tylko być ogólne. Ale stylowo chyba spoko”) · zaproponował: Karol (bez podpisu — „wydaje mi się”), zapisał: Claude Code
Gra: bc
- Hełm, klata, rękawice, pas i buty może założyć każda klasa; bronie zostają pod klasę (miecz, kostur, łuk — od nich zależą ruchy w walce i chwyt, D-156).
- 40 ikon Lasu z 28.11 (zestawy „Maga” i „Zwiadowcy”) zostają jako 8 zestawów wspólnych.
- Kolejne krainy: 4 zestawy zbroi na krainę dla wszystkich zamiast 4 na klasę, do tego bronie każdej klasy — ok. 4 arkusze za Bagno i Dżunglę (ok. 12 kredytów) zamiast ok. 8 (ok. 24).
- Zmienia: notatkę [[Przedmioty — pula Lv 1–10, 5 na slot (propozycja)]] (5 na slot dla każdej klasy, pytanie 94) i regułę roboczą kuźni „przedmioty tylko własnej klasy”.
- Uwaga agenta (D-114): zgoda z poprawką — wspólna zbroja to mniej grafiki, każdy łup przydaje się każdemu graczowi i prostszy handel; broń musi zostać pod klasę, bo od niej zależą animacje ataku. Ryzyko: wszyscy w jednym najlepszym zestawie — przeciwwaga: zestawy różnią się statystykami (np. zestaw „mądry” daje Inteligencję, „zwinny” Zręczność), więc klasa wybiera swój, choć nie musi. Zestawy według krainy są zgodne z D-142, o ile kraina = przedział poziomów.

### D-174 Fontanna: wrzucasz Rybki — historia, czasem przedmiot, potem zadania
🗃️ nieaktualna · game design / miasteczko · 2026-11-29 · źródło: Karol na czacie 29.11 po graniu w Studio („Będzie ona miała funkcję, że możesz wrzucić tam pewną ilość rybek i usłyszeć jakąś historię. No i zamiast tej historii czasem może wydropić jakiś item albo coś. Do tego też mogą być questy”) · zaproponował: Karol (pomysł, bez podpisu), zapisał: Claude Code · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Fontanna (dziś studnia na placu miasteczka) przyjmuje Rybki; zwykle opowiada krótką historię świata, czasem zamiast niej daje przedmiot; później może dawać zadania.
- Uwaga agenta (D-114): zgoda — to tani „pochłaniacz” Rybek (dziś na końcu gry zostaje ok. 15% nieużytych) i powód, żeby wrócić do miasteczka. Losowy przedmiot za walutę z gry jest dozwolony; gdyby kiedyś szło za Robux, Roblox wymaga pokazania szans przed zakupem. Do ustalenia: cena wrzutu, szansa na przedmiot, ile historii na start.

### D-175 Teleport do punktów w krainie (strefy, Strażnik)
🗃️ nieaktualna · game design / teleport · 2026-11-29 · źródło: Karol na czacie 29.11 po graniu („żeby nie było jeszcze takiego rozwidlenia do tepania się konkretnie do muchomorków, konkretnie do bossa… znów muszę przejść całą tą ścieżkę, co może być trochę nużące dla gracza”) · zaproponował: Karol („zastanawiam się”), zapisał: Claude Code · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Po wyborze krainy w Teleporcie gracz wybiera punkt: początek, strefy potworów (np. Muchomorniki, Troll) albo Strażnika.
- Uwaga agenta (D-114): zgoda z poprawką — punkty odblokowywać dopiero po dojściu do nich pieszo pierwszy raz, żeby pierwsze przejście krainy (cutscenka, kolejne strefy) zostało; potem skrót oszczędza powtarzanie drogi po zakupach.

- Dopisek 30.11 (agent Karola; nie podpis — status bez zmian): zrobione w Studio. W Teleporcie po wyborze Lasu, Bagna albo Dżungli są chorągiewki: Start, cztery strefy i Strażnik. Punkt otwiera się po pierwszym dojściu pieszo, tak jak w uwadze agenta wyżej, a zapis idzie do profilu. Wariant „wszystkie od razu” to jedno pole w `swiat/teleport_chmury/krainy.json`. W sesji głównej 29.11 padło: „D-175: tak, teleport do stref w krainie trzeba dorobić” (notatki sesji). Podpis decyzji należy do ludzi. Zob. [[Dziennik zmian]] 30.11.

### D-176 Pokaz rzadkości przy wykluciu: legendarny i epicki pet
🗃️ nieaktualna · game design / pety · 2026-11-29 · źródło: Paweł na czacie 29.11 („zróbmy też jakąś zajebistą kreskówkową animację przy trafieniu legendarnego peta i jakąś trochę słabszą dla epickiego”) · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Trafienie epickiego albo legendarnego peta dostaje w scence jajka własny pokaz; legendarny jest wyraźnie mocniejszy (ściemnienie i najazd kamery, biały błysk, wstrząs, wirujące słońce z promieni, fale, napis „LEGENDARY!” litera po literze, dymki, konfetti), epicki mniejszy (błysk w kolorze, małe słońce, napis „EPIC!”).
- Pospolity, niepospolity i rzadki pet — scenka bez zmian.
- Stan: wgrane do Studio jako próba (`src/client/JajkoKoroweClient.client.luau`); od wieczora 29.11 z dźwiękami z biblioteki Robloxa i komiksowymi dodatkami (linie skupienia, ramka kadru, wybuch za petem, banderola). Czeka na Karola — pytanie 128 w [[Pytania otwarte]].
- Uwaga agenta (D-114): zgoda — to chwila, którą gracze nagrywają; koszt to 0,7–2,6 s dłuższa scenka tylko przy 8% i 2% trafień.
- Dopisek 29.11 wieczorem (agent Karola, polecenie Karola „leć wszystko” — pytanie 128, wariant b): rzadki pet po wyłonieniu robi popis z modelu, dymek peta, fala w chwili uderzenia i brakujące dźwięki z arkusza efektów gry. Status bez zmian.

### D-177 Pety jajka Dżungli w nowym wyglądzie (przebudowa Pawła)
🗃️ nieaktualna · art / pety · 2026-11-29 · źródło: Paweł na czacie 29.11 („popraw te pety z jajka dżungli, ulepsz je i potem zaimplementuj zmienione pety do gry”) · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Pięć petów Dżungli dostaje dopracowane, obłe modele z pozą i jednym żartem: Pineapplet-urlopowicz, śpiący Lazy Sloth, Toucanet-odkrywca, Ruin Idol z lewitującą głową, Jaguar Cub.
- Kości, klipy, statystyki i szanse bez zmian — zmienia się tylko wygląd.
- Stan: wgrane do Studio przez pipeline petów (przełącznik w modelach, stare klocki zostają w kodzie). Czeka na Karola — pytanie 129 w [[Pytania otwarte]].
- Uwaga agenta (D-114): modele mają 54–132 części przy limicie 45 w teście pakietu — do zmierzenia na telefonie, zanim wejdzie na stałe.
- Dopisek 29.11 (zapis agenta Karola z sesji głównej 18:59, nie podpis): Karol: „niechaj wgra wszystkie te pety, które zrobiłeś i przygotowałeś, bez problemu” — limit części peta w teście podniesiony do 150, plansze z Blendera odświeżone; status zmienia tylko podpis w panelu.

### D-178 Miasteczko po sesji 29.11: siłownia na placu, wyższe budynki, duży portal, questy u karczmarza, większa zagroda
🗃️ nieaktualna · świat 3D / game design · 2026-11-29 · źródło: sesja głosowa Karola i Pawła 29.11 18:50–19:03 (zapis lokalnie w panelu) · zaproponowali: Karol i Paweł (na głos, bez podpisu), zapisał: Claude Code · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Siłownia (Training Center): stanowiska AFK na otwartym placu 46 × 42 st obok budynku trenera, bez ścian i dachu, co 15 st, gracz trenuje twarzą ku miastu; rzucający pomidorami to NPC; w trakcie treningu bez podpowiedzi „Train …”, wzmocnienie jako „X2”.
- Budynki w miasteczku wyższe i masywniejsze (drugie piętro, wyższe dachy), parter i wnętrza bez zmian.
- Portal krain duży, z animacją i cząsteczkami; po E wciąga gracza w wir, potem przejście przez chmury jak dotąd.
- Questy u karczmarza (E), tablica na placu z rankingiem bez E (pytanie 105).
- Zagroda petów większa, z placem zabaw; miejsca petów bez zmian. Szerokość mapy i rozmiar petów bez zmian.
- Stan: wdrożone w Studio jako propozycja do obejrzenia; status zmienia tylko podpis w panelu.
- Uwaga agenta (D-114): wyższe budynki dokładają ok. 1200 części (miasteczko 5997 → 7450, cel 8000) — przed wydaniem zmierzyć klatkę na telefonie; gdy będzie ciężko, najpierw odchudzić domy kulis (drugie piętra tylko od strony placu).

### D-179 Pety jajek Lasu i Bagna w nowym wyglądzie (podglądy Pawła)
🗃️ nieaktualna · art / pety · 2026-11-29 · źródło: Paweł (podgląd petów Lasu, „wersja 1”; arkusze petów Bagna) i Karol na sesji głównej 29.11 18:59 („niechaj wgra wszystkie te pety, które zrobiłeś i przygotowałeś, bez problemu”) — zapis agenta, nie podpis · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Dziesięć petów jajek Lasu i Bagna buduje się z brył podglądów Pawła (`PetLasuPodglad`, `PetyBagnaPodglad`) — Acorny-rycerz, Mossy Snail-wyścigowiec, Leaf Fox-ninja, Glow Owl w kapeluszu, Grove Fawn z pisklęciem w porożu; Cattail, Lily Turtle, Dragonfly, Wisp, Pearl Otter według arkuszy.
- Kości, klipy, statystyki i szanse bez zmian; efekty z podglądu jelonka (krąg, kwiaty, snopy, duszki, motyle) robi gra przy pecie (D-180), nie model.
- Stan: wgrane do Studio (pipeline petów, przełącznik `swiat/postacie/przebudowa_dane/`), plansze z Blendera; limit części w teście 150 (pytanie 129).
- Uwaga agenta (D-114): pety mają 45–132 części; przy 12 graczach i pełnej zagrodzie do ok. 2500 ruchomych części u klienta — do zmierzenia na telefonie; tańsza droga: siatka z Blendera na kość.

### D-180 Rzadkie pety w grze: popis i efekty rzadkości
🗃️ nieaktualna · game design / pety · 2026-11-29 · źródło: zadanie Pawła dla agenta Karola 29.11 („legendarne lepsze, epickie mniejsze, pozostałe tylko niezbędne animacje ruchu”) · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Epicki i legendarny pet przy graczu i w zagrodzie ma świecący krąg pod łapami i krążące kulki; legendarny — większy krąg, iskry w górę, trzy kulki po pochylonych orbitach ze śladem.
- Co kilka sekund w spoczynku gra klip „popis” z modelu (jaguar: skok z zamachem łapą i ryk; jelonek: tupnięcie; wydra: perła nad głową; bożek: obrót głowy; sówka: skrzydła jak peleryna; ognik: płomień w górę); w chwili uderzenia fala światła i u jaguara dymek „ROAR!” → „mew”. Ten sam popis po wyłonieniu w scence jajka (D-176).
- Pospolite, zwykłe i rzadkie — tylko ruch. Liczby robocze w `swiat/pety_proba/ustawienia.json` → `efekty_rzadkosci`; dalej niż 110 studów od kamery efekt się chowa.
- Uwaga agenta (D-114): rzadki pet widoczny dla innych to reklama jajek przy każdym spotkaniu graczy — warto; koszt to kilka części Neon i jedna lampka na rzadkiego peta.

### D-181 Bramy krain: klucz od strażnika i scenka otwarcia z akcentem krainy
🗃️ nieaktualna · game design / świat 3D · 2026-11-29 · źródło: Paweł 29.11 (zadanie dla agenta Karola: „animacje otwierania pozostałych bram… w tym samym duchu co Brama Leśna”, „każdy boss wyrzuca klucz do następnej bramy”) · zaproponował: Paweł, zapisał: Claude Code u Karola · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Na bramach do Bagna, Dżungli i Pustyni wisi kłódka i łańcuch krainy (żaba Bagna, wąż Dżungli — modele z Blendera według arkuszy Pawła).
- Po wygranej ze strażnikiem klucz wylatuje z miejsca strażnika do łap kota; pod bramą kot wbija klucz, kłódka pęka z akcentem krainy („RIBBIT!”, „HISSS!”), łańcuch spada, wrota otwierają się na zawiasach.
- Stan: nakładka `Workspace/BramyKrain` (pakiet `swiat/bramy_krain`) — pakiety krain bez zmian, usunięcie kontenera przywraca dzisiejsze znikanie wrót. Pytania 131–133 w [[Pytania otwarte]].

### D-182 Tylko nowe przedmioty — stary katalog na ciało ludzika znika
🗃️ nieaktualna · game design / przedmioty · 2026-11-29 · źródło: Paweł w Claude Code 29.11 („wyrzućmy te stare modele… używajmy tylko tych nowych, które Karol generował, albo ja z referencji… żeby tych starych itemów w ogóle nie było”) · zaproponował: Paweł, zapisał: Claude Code · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- W grze zostają tylko nowe przedmioty: zestawy z ikon Karola (`swiat/postacie/ikony_zestawow.json`) i zestawy Wojownika z arkuszy Pawła; 72 przedmioty starego katalogu (`sklep_przedmioty.json`, ciało ludzika) wychodzą ze sklepu, ekwipunku, Indexu i łupu.
- Stan (30.11): 40 zbroi zestawów Lasu jest w kowalu, przymierzalni i sklepie jako przedmioty puli Lv 1–10 (liczby robocze, `swiat/postacie/zestawy_sklep.py`); sklep i Index pokazują Magowi i Zwiadowcy tylko nowe przedmioty. Stary katalog zostaje w danych serwera (wzory startowe, łup, Wojownik) — pełne usunięcie i liczby z symulatora to dalej zadanie „Balans 29.11”. Pytanie 134 w [[Pytania otwarte]].
- Uwaga agenta (D-114): zgoda — to wynika z D-142, D-145 i D-173. Podmieniać jednym ruchem razem z nowymi liczbami, nie po kawałku, bo gracz zobaczyłby sklep ze starymi i Index z nowymi przedmiotami.
- Dopisek 29.11 (Paweł: „niech ikonki są 2D, wycięte z referencji, a nie 3D, bo nie pasują do okien sklepu”): w oknach zostają ikony 2D z arkuszy; rendery 3D z Blendera (`src/shared/IkonyPrzedmiotow.luau`) wychodzą razem ze starym katalogiem. Index dla Maga i Zwiadowcy pokazuje już tylko nowe zestawy; sklep i ekwipunek jeszcze nie.
Uzasadnienie — Karol Balucki, 2026-11-30: pytanie #134 oznaczone jako nieaktualne

### D-183 Stroje na kocie: bryły przypięte do kości, uszy w osłonach z materiału nakrycia
🗃️ nieaktualna · art / przedmioty · 2026-11-29 · źródło: Paweł w Claude Code 29.11 („żeby [sety] były widoczne na tych kotkach… zrobić te modele przykładowo”; uwagi: „albo mu będzie zakrywać uszy, albo… żeby te uszy mieściły się w tej czapce jakoś śmiesznie”) · zaproponował: Paweł, zapisał: Claude Code · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Założony przedmiot widać na kocie gracza w świecie; przedmiot to proste bryły przypięte do kości kota (`src/shared/StrojeKota.luau`).
- Nakrycie głowy chowa uszy w osłonach w kształcie uszu danej rasy (rozwinięcie D-156) i zasłania włosy; rogi demona i aureola półboga zostają.
- Stan: 10 zestawów (50 części) — Ucznia, Tropiciela i osiem zestawów Lasu — podgląd `Workspace/KotyZestawyPodglad`; w grze przymiarka kliknięciem w oknie Index (atrybut `StrojKotaProba`). Zestawy Wojownika, Bagna i Dżungli oraz wersje z Blendera — zadanie dla agenta Karola.

### D-184 Broń z własnym przedziałem obrażeń
🗃️ nieaktualna · game design / walka · 2026-11-29 · źródło: Paweł w Claude Code 29.11 („broń może bić od 3 do 10, a inna od 5 do 6… żeby to RNG jakoś rozbudować”) · zaproponował: Paweł, zapisał: Claude Code · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Każda broń ma własny rozrzut ciosu: pewna ±5%, zwykła ±15%, dzika ±40%; opis broni pokazuje przedział („Hit 61–75”).
- Stan: wiersz „Hit” jest w opisie przedmiotu (dzisiejszy rozrzut ±10% dla każdej broni). Własny rozrzut wymaga zmiany silnika walki, stanu gracza i kowala — pytanie 135.
Uzasadnienie — Karol Balucki, 2026-11-30: pytanie #135 oznaczone jako nieaktualne

### D-185 Balans v4: trening bez ściany, Strażnik jako egzamin, Pancerz w procentach
🗃️ nieaktualna · balans · 2026-11-29 · źródło: Paweł w Claude Code 29.11 („nic się prawie nie bije, a ma się strasznie dużo zdrowia… nie chcemy graczowi zabrać możliwości grindowania”) · zaproponował: Claude Code u Pawła · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Trening zawsze w tym samym tempie; punkty ponad pasmo 2 × poziom działają coraz słabiej (zmienia limit „10 razy wolniej” z D-165).
- Strażnik strojony pod gracza wytrenowanego do pasma; Pancerz jako procent zamiast stałej liczby z sufitem 75%.
- Liczby i wyniki prób: [[Balans v4 — Pancerz, trening i Strażnicy (propozycja)]]. Dopiski pod pytaniami 125 i 126.

### D-186 Losowe statystyki przedmiotów
🗃️ nieaktualna · game design / przedmioty · 2026-11-30 · źródło: Paweł w Claude Code 30.11 („żeby statystyki nie były z góry przypisane, tylko losowo dobierane… wielkość zależna od tieru biomu albo poziomu przedmiotu… dwa takie same itemy, ale dawały różne statystyki”) · zaproponował: Paweł, zapisał: Claude Code · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Statystyki przedmiotu losują się przy zdobyciu, z przedziału zależnego od poziomu przedmiotu (np. zbroja z 6. poziomu: Armor 3–6); opis w sklepie pokazuje przedział, opis posiadanego przedmiotu — wylosowane liczby.
- Dwa warianty: (a) rzut przy zdobyciu w dzisiejszym kowalu — jeden wpis na rodzaj przedmiotu, kolejny taki sam losuje od nowa i zostaje lepszy; (b) pełne egzemplarze — każdy przedmiot osobno, można mieć dwa takie same o różnych liczbach.
- Stan: niewdrożone. Pytanie 136 w [[Pytania otwarte]].
- Uwaga agenta (D-114): zgoda z kierunkiem — losowy rzut daje powód do kolejnej walki i zakupu (jak w Shakes & Fidget). Zalecam zacząć od (a): mieści się w dzisiejszych danych i zapisie, a (b) to przebudowa kowala, sklepu i okien. Przy małych liczbach (1–4) przedział musi być szeroki, inaczej rzut nic nie zmienia — do przeliczenia razem z „Balans 29.11”.
Uzasadnienie — Karol Balucki, 2026-11-30: pytanie #136 oznaczone jako nieaktualne

### D-187 Kowal v2: komponenty z potworów i pasek doświadczenia przedmiotu zamiast Shardów Ewolucji
✅ zatwierdzona · game design / ekonomia · 2026-11-30 · źródło: Paweł na Telegramie 30.11 (komenda /promot uruchomiona u Karola: „mobki dropią shardy ewolucji, które są na razie chyba useless… żeby dropiły komponenty i się przebuduje kowala: dajesz itemek, dodajesz komponenty i nabija się wskaźnik (exp broni), jak ma 100%, to się ulepsza”) · zaproponował: Paweł, zapisał: Claude Code u Karola · zdecydował: Karol Balucki 2026-11-30 · potwierdził: Paweł 2026-11-30
Gra: bc
- Potwory zostawiają **komponenty** (np. liście Lasu, ruda Bagna, klejnoty Dżungli) zamiast Shardów Ewolucji. U kowala gracz wkłada przedmiot i dodaje komponenty; każdy dolicza się do **paska doświadczenia przedmiotu**, pełny pasek (100%) = ulepszenie o +1.
- Do tego ikony komponentów z Higgsfield i w Indexie **zakładka przeciwników** według krain i stref, z łupem każdego potwora.
- Stan: niewdrożone. Pytanie 137 w [[Pytania otwarte]]. Dziś: Shard Ewolucji wypada tylko ze strażnika (10%, D-058) i nic go nie zużywa, bo ewolucji petów nie ma; ulepszenie u kowala kosztuje Rybki i Scrap z rozbiórki zapasów (D-102), a D-152 (sesja 25.11) dokłada składniki z rozbiórki i ich sklep za Rybki — D-187 jest rozwinięciem D-152, nie jej zaprzeczeniem.
- Uwaga agenta (D-114): **zgoda z poprawkami.** (1) Shard Ewolucji należy do zatwierdzonej D-058 (ewolucje petów, oba podpisy) — nie usuwać go z gry, tylko wstrzymać drop do czasu ewolucji albo zamienić na rzadki komponent, który napełnia pasek mocniej; zmiana D-058 wymaga obu podpisów. (2) Rybki muszą zostać w koszcie ulepszenia (choćby mała dopłata przy +1) albo w sklepie komponentów z D-152, inaczej tracą główne ujście (D-097) i ceny jajek się rozjadą. (3) Pasek to w danych licznik komponentów na przedmiot zamiast wspólnego worka Scrap — mieści się w dzisiejszym zapisie kowala. (4) To trzecia zmiana kowala w dwa tygodnie (D-102 → D-152 → D-187); przed kodem liczby w `swiat/kowal_proba/balans_kowala.py` (ile komponentów z walki, ile na +1), żeby Las się nie rozjechał. Zmienię zdanie, jeśli próba z graczami pokaże, że pasek nie jest czytelniejszy niż „Koszt: 150 Rybek + 1 materiał”.

### D-188 Teleport nie od startu: odblokowany gemem od Strażnika włożonym w gniazdo portalu
🗃️ nieaktualna · game design / teleport · 2026-11-29 · źródło: [[Sesja główna 2026-11-29 — zapis ustaleń]] (19:00–19:01) · zaproponowali: Karol (zasada „nie od razu”), Paweł (gem od Strażnika) — na głos, bez podpisu; zapisał: Claude Code · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Portal w miasteczku i przycisk Teleport w HUD są na starcie **nieaktywne**. Karol [19:00]: „nie będzie dostępny dla gracza od razu, tylko na przykład po lesie… albo musisz kupić, albo… osiągnięcie w drzewku”.
- Wariant wiodący (Paweł [19:00], Karol: „może być dobre”): Strażnik Lasu oprócz klucza do bramy upuszcza **gem (shard)**; przy portalu jest gniazdo na ten gem; włożony gem otwiera portal, gracz widzi alert „Portal unlocked”.
- Warianty zapasowe z rozmowy: samo przejście lasu, zakup, węzeł w drzewku. Który — pytanie 139 w [[Pytania otwarte]].
- Stan: niewdrożone. Dziś Teleport działa od pierwszej sekundy; do lasu prowadzi też Brama Leśna pieszo (D-170), a punkty w krainie otwierają się po dojściu pieszo (D-175).
- Uwaga agenta (D-114): zgoda z poprawką — gem to namacalna nagroda za pierwszy egzamin i samouczek w jednym; warunek: pewny powrót z krainy bez Teleportu (Kamień Powrotu) i widoczne gniazdo przy portalu, inaczej gracz uzna zamknięty Teleport za błąd. Zakupu za Robuxy jako drogi odblokowania nie dawałbym w pierwszej wersji.
Uzasadnienie — Karol Balucki, 2026-11-30: pytanie #139 oznaczone jako nieaktualne

### D-189 Questy w kategoriach i nagroda za pełny Index
🗃️ nieaktualna · game design / questy · 2026-11-29 · źródło: [[Sesja główna 2026-11-29 — zapis ustaleń]] (18:55) · zaproponował: Karol (Paweł: przykład nagrody) — na głos, bez podpisu; zapisał: Claude Code · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Więcej celów dla gracza: **dzienne** zmieniają się na bieżąco; questy pogrupowane w **kategorie** — np. pety („zdobądź tego peta”, „zdobądź cały set petów”), osiągnięcia; Karol: „jak w każdej grze Robloxowej”.
- **Nagroda za skompletowanie Indexu** (całego albo jego części, np. petów krainy); Paweł: np. +2% do globalnego doświadczenia. Liczby nie padły.
- Rozwija D-034 (zadania z karczmy) i odpowiedź pod pytaniem 105 (questy u karczmarza, 29.11). Dane questów: pakiet „questy” (Karol); okno questów i Index — Paweł (D-093).
- Uwaga agenta (D-114): zgoda — to jedyny „długi cel” w grze bez Twierdzy (D-149) i powód, żeby kupować jajka także po trafieniu legendarnego. Nagrody jako stałe procenty (EXP, Rybki), bez przedmiotów — łatwo je policzyć w symulatorze przejścia.

### D-190 Odmiany petów Huge i Titan: rzadkie, dużo większe; zwykłe pety bez zmian
✅ zatwierdzona · game design / pety · 2026-11-29 · źródło: [[Sesja główna 2026-11-29 — zapis ustaleń]] (18:51–18:52, 18:58) · zaproponował: Paweł (Karol: „no właśnie, okej”) — na głos, bez podpisu; zapisał: Claude Code · zdecydował: Karol Balucki 2026-11-30 · potwierdził: Paweł 2026-11-30
Gra: bc
- Zwykły pet zostaje w dzisiejszym rozmiarze (ok. pół kota) — Karol [18:58]: „pety są też dobre”.
- Dochodzą **odmiany** tego samego peta: „huge” i „titan” — rzadki drop z jajka, wyraźnie większe („jeden pet na pół mapy”). Skala, szansa i czy to osobny stopień rzadkości nad legendarnym — nie padło.
- Rozwija D-101 i D-176/D-180 (pokaz i efekty rzadkości). Modele bez zmian — odmiana to skala i wpis w Indexie.
- Uwaga agenta (D-114): zgoda warunkowa — wzór z symulatorów petów działa, ale pet trzy razy większy zasłania widok i NPC w ciasnym bazarze (D-085) i w zagrodzie; najpierw jeden model w skali ×3 w Studio na próbę i pomiar na telefonie (pety mają 45–132 części, zastrzeżenie przy D-179), potem decyzja o stopniu i szansie.

### D-191 Niebo kreskówkowe zamiast standardowego nieba Roblox
🗃️ nieaktualna · art direction / świat 3D · 2026-11-29 · źródło: [[Sesja główna 2026-11-29 — zapis ustaleń]] (18:54) · zaproponował: Karol (Paweł: „taki kreskówkowy styl”) — na głos, bez podpisu; zapisał: Claude Code · oznaczył: Karol Balucki 2026-11-30
Gra: bc
- Karol [18:54]: „walić standardowe niebo Roblox i dodać jakieś ciekawsze… kreskówkowy styl”.
- Stan: wdrożone 29.11 na polecenie Karola z czatu — `Lighting.NieboKreskowka` (sześć ścian bez szwów: nasycony błękit, puchate chmury z cienką kreską), stare niebo odłożone w `ServerStorage.KopieLighting_2911`, cofnięcie = przenieść z powrotem. Mgła (Atmosphere) bez zmian.
- Zgodne z D-041 (kreskówka z ciemną kreską). Zmiana w `Lighting` była na wyraźne polecenie Karola; status zmienia tylko podpis w panelu.

### D-192 Training Center wypada z Blocky & Crycket; trening „do szuflady” na inną grę
✅ zatwierdzona · game design / zakres · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:09–19:16, 19:39) · zaproponowali: Karol („finalna decyzja, rezygnujemy z treningu”) i Paweł („to nie zginie, można w innej gierce wykorzystać”) — na głos, bez podpisu; zapisał: Claude Code · potwierdzenie: Karol na czacie z agentem 7.12, „Nie ma trenera — wyrzuciliśmy go” · zdecydował: Karol 2026-12-07
Gra: bc
- Trening statystyk (Training Center: stanowiska AFK, trener, sklep treningu, mini-gry) **znika z gry**. Powód (Karol 19:09–19:10, Paweł 19:16): gracz może zostawić komputer na treningu i wygrać grę bez kupowania przedmiotów, więc przedmioty, kowal i pety tracą sens.
- Kod, modele i notatki zostają w repozytorium i sejfie jako „szuflada na inną grę” (Karol 19:16: „zostawmy sobie to w Obsidianie”). Statystyki pochodzą odtąd z poziomu, przedmiotów, drzewka i petów.
- W miejsce Training Center staje większa zagroda petów (D-201); trener NPC znika; drzewko umiejętności zostaje osobno pod HUD (D-204).
- Zmienia zatwierdzone D-050, D-063, D-074, D-141 (oba podpisy) i D-165 oraz propozycje D-151, D-158, D-162–D-164, D-166, D-185 — zmiana decyzji z dwoma podpisami wymaga obu podpisów. Rozstrzyga pytania 109 i 115; pytania 117 i 119 tracą część przedmiotu.
- Uwaga agenta (D-114): zgoda — symulacje z 27–29.11 pokazały, że kilka minut AFK zastępowało godzinę walk. Koszt: znika jedyne miejsce, gdzie gracze stali obok siebie, i pochłaniacz Rybek ze sklepu trenera; przedmioty muszą teraz nieść cały postęp poza poziomem, więc tempo trzeba przeliczyć razem z D-200, zanim gra pójdzie do graczy.

### D-193 Przedmioty: sklep z puli odblokowanych krain, pięć zestawów na strefę
💡 propozycja · game design / przedmioty · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:18–19:22) · zaproponowali: Paweł (pięć zestawów na strefę) i Karol (pula według odblokowanych krain) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Przedmioty w sklepie pochodzą z puli **krain, które gracz odblokował**, niezależnie od poziomu: bez wejścia do Pustyni nie zobaczy broni z Pustyni (Karol 19:21–19:22; Paweł: „tak działają gierki w Roblox”).
- Na każdą strefę (krainę) **pięć zestawów**: trzy zwykłe, jeden epicki, jeden legendarny (Paweł 19:19); Index podzielony na strefy. Dziś istnieje tylko zestaw Lasu.
- Zmienia zatwierdzoną D-142 (pule według poziomu, nie krainy; oba podpisy) — wymaga obu podpisów. Rozwija D-173 (zbroja wspólna, broń pod klasę) i D-182. Pytanie 94 w nowej postaci.
- Uwaga agenta (D-114): zgoda — pula według krainy spina postęp z mapą i ze Strażnikami, a zestawy dają czytelny cel („skompletuj zestaw Lasu”, D-208). Zastrzeżenie: liczby w symulatorze przejścia trzeba policzyć na nowo, bo dotychczasowe pule były według poziomu.
- Dopisek 2026-12-01: **zastąpiona przez zatwierdzoną D-214** — sklepu z bronią nie ma; zasada „pula według odblokowanych krain” zostaje w kuźni (pulę wybiera token krainy, a tokeny wypadają tylko w odwiedzonych krainach); pięć zestawów na krainę dalej aktualne jako zawartość puli.

### D-194 Rzadkość egzemplarza: Common, Rare, Epic, Legendary i Unique; losowe statystyki z przedziału poziomu
💡 propozycja · game design / przedmioty · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:18, 19:23–19:30, 20:00–20:01, 20:05) · zaproponowali: Paweł (różne statystyki egzemplarzy, nazwa „Unique”) i Karol (pięć stopni, skalowanie) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Pięć stopni: **Common, Rare, Epic, Legendary** i nad nimi **Unique**. Każdy przedmiot może wypaść jako C, R, E albo L (legendarny z „gigantycznie małą” szansą); Unique to osobne, unikalne przedmioty, nie wersja zwykłych (Karol 19:28–19:29).
- Rzadkość i statystyki należą do **egzemplarza**: dwie takie same bronie u dwóch graczy mogą mieć różne liczby (Paweł 19:18, 19:22–19:23). Statystyki losują się z przedziału zależnego od poziomu przedmiotu; **pełne egzemplarze** — można mieć dwa takie same o różnych liczbach (odpowiedź na pytanie 136: wariant b, Karol 20:00–20:01).
- Poziom to **mniejszy czynnik** niż rzadkość: przedmiot startowy znaleziony wyżej jest trochę lepszy, ale dalej gorszy niż zwykły przedmiot z bieżącej krainy (Karol 19:24–19:27: 1 obrażeń na 1. poziomie, ok. 10 na 30., zwykły z bieżącej krainy 25; Paweł: „common z nowego biomu lepszy niż ten”).
- Rozwija D-155 (legendarny ≥ 1,5× zwykłego, unikalne zdolności epickich i legendarnych); zastępuje D-186 (oznaczoną nieaktualną, wariant a) i D-096/pytanie 96 w części o stopniach.
- Uwaga agenta (D-114): zgoda z poprawką — pełne egzemplarze to przebudowa danych kowala, zapisu i okien (koszt oceniony przy D-186 jako większy niż wariant a); robić razem z D-193 jednym ruchem. Przy małych liczbach (1–4) przedział musi być szeroki, inaczej rzut nic nie zmienia.

### D-195 Oznaczenia rzadkości w UI: tło kafelka w kolorze, plakietka z literą, glow, Unique pryzmatyczny z animacją
💡 propozycja · UI / przedmioty · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:20–19:21, 19:33, 19:50–19:51) · zaproponowali: Paweł (ramka i kółko z literą) i Karol (tło w kolorze, glow, Unique pryzmatyczny) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Kafelek przedmiotu w sklepie, ekwipunku i Indexie ma **tło w kolorze rzadkości** (szary common, fioletowy epic, złoty legendary; kolor rare nie padł) i **małe kółko z literą** stopnia w lewym górnym rogu (lewy dolny zajmuje cena).
- Epickie i legendarne dostają **glow**; **Unique** jest „diamentowy / pryzmatyczny” (biało-złoty), wyraźnie inny, a jego pojawienie się w sklepie ma własną **animację** — Karol: moment, który gracze nagrywają.
- Przedział obrażeń broni pokazany czytelnie w opisie (D-196). Grafiki ramek i plakietek z Higgsfield (Karol 19:32: „zrób to w Higgsfield”); okna sklepu, ekwipunku i Indexu są Pawła — zmiany u niego za jego zgodą.
- Uwaga agenta (D-114): zgoda — przy pięciu stopniach i pulach według krain gracz musi odczytać stopień jednym spojrzeniem; kolor tła plus litera działają też dla daltonistów. Animacja Unique niech będzie krótka (ok. 1,5 s) i tylko przy pierwszym pokazaniu, żeby nie spowalniać przewijania sklepu.

### D-196 Broń z własnym przedziałem obrażeń; bronie ryzykowne z szerokim przedziałem
💡 propozycja · game design / walka · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:30, 19:58, 20:05) · zaproponował: Karol („tak, to jest w porządku” przy pytaniu 135; wcześniej pomysł Pawła z 29.11) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Każda broń ma **własny przedział obrażeń** (np. jedna 3–10, inna 5–6), nie wspólny rozrzut ±10%. Są **bronie ryzykowne** z bardzo szerokim przedziałem („high risk, high reward”) — walka nie ma być zero-jedynkowa (Karol 19:58).
- Przedział widać w opisie przedmiotu (dziś wiersz „Hit”); poziom przedmiotu wpływa na liczby w mniejszym stopniu niż rzadkość (20:05, D-194).
- Zastępuje D-184 (oznaczoną nieaktualną, trzy rodzaje ±5/±15/±40%) — odpowiedź na pytanie 135: wariant „każda broń własne liczby”. Dotyka silnika walki, stanu gracza i kowala (lustra w Pythonie).
- Uwaga agenta (D-114): zgoda — najtańsza droga to modyfikator rozrzutu na przedmiocie w dzisiejszym rzucie silnika; „dzikie” bronie ograniczyć do kilku na krainę, żeby symulator przejścia dalej dawał przewidywalne czasy.

### D-197 Sprzedaż przedmiotów w ekwipunku za Rybki zamiast rozbiórki; potwierdzenie przy rzadkich
💡 propozycja · game design / ekonomia · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:17, 19:56–19:57) · zaproponowali: Paweł (sprzedaż w ekwipunku) i Karol (potwierdzenie przy epickich i wyżej) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- **Rozbiórki przedmiotów nie ma.** Zbędne przedmioty gracz **sprzedaje za mniejszą ilość Rybek** prosto w oknie ekwipunku, bez chodzenia do sklepu ani kowala.
- Przy przedmiotach epickich, legendarnych i unikalnych gra pyta ponownie (Paweł: „żeby nie zeskrapować sobie jakiegoś itema broken”).
- Zmienia D-152 w części o rozbiórce i sklepie składników z rozbiórki; składniki pochodzą z potworów (D-187, D-198). Pytanie 99 w nowej postaci; zadanie Pawła o oknie kowala z zakładką rozbiórki traci tę zakładkę.
- Uwaga agenta (D-114): zgoda — jedna czynność zamiast dwóch (rozbiórka i sprzedaż). Cena sprzedaży poniżej ceny sklepu (np. 20–30%), inaczej powstaje maszynka na Rybki; sprzedaż to teraz jedno z głównych ujść Rybek po zniknięciu sklepu trenera.

### D-198 Kowal: recepty ze składników potworów i tokenów krain; przedmioty z recept ok. 1,5× lepsze; bez zużywania broni
💡 propozycja · game design / ekonomia · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:12–19:16, 19:30–19:31) · zaproponowali: Paweł (recepty, komponenty, 1,5×) i Karol (składnik na potwora, tokeny w każdej recepcie) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Obok ulepszania (D-187) kowal ma **recepty**: pulę specjalnych przedmiotów, ok. **1,5 razy lepszych** niż bieżące na danym poziomie, do wykucia z określonej liczby **składników** i **tokenów krainy**. Dwie drogi do przedmiotu: sklep albo wykucie (Karol 19:15).
- **Każdy potwór ma własny składnik** (kula slime'a, grzybek muchomornika, igła wilka, łuska węża…); **tokeny krainy** (Lasu, Piasku, Dżungli) wypadają z każdego potwora i są potrzebne w każdej recepcie (Karol 19:30–19:31).
- **Zużywanie / trwałość broni odrzucone** (Paweł 19:13: „to będzie irytowało”).
- Rozwija zatwierdzoną D-187 (komponenty i pasek doświadczenia) i D-058 (tokeny krainy); zgodne z D-102. Czy przedmioty nadal wypadają z potworów — pytanie 143.
- Uwaga agenta (D-114): zgoda — recepta z tokenami wiąże kowala z każdą krainą i daje powód powrotu do niższych potworów (D-200). Liczby (ile składników na receptę, ile wypada z walki) przed kodem w `swiat/kowal_proba/balans_kowala.py`; ikony składników to jeden arkusz Higgsfield.
- Dopisek 2026-12-01: **zastąpiona przez zatwierdzoną D-214** — zamiast stałych recept dowolne składniki (4–16), wskaźnik szczęścia i los; własny składnik każdego potwora zostaje; token krainy zostaje jako „baza” wykucia, która wybiera pulę (założenie, pytanie 146). Liczby: [[Kuźnia i enchanter — dane i balans (propozycja)]].

### D-199 Kowal dostaje własny budynek w ciągu sklep–mag–kowal; miasteczko lekko rozszerzone
💡 propozycja · świat 3D / miasteczko · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:43–19:44) · zaproponowali: Paweł (kuźnia za sklepem z bronią albo między bronią a magiem) i Karol („decyzja podjęta i zaakceptowana”) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Kowal stoi dziś za blisko bramy; dostaje **własną kuźnię (budynek)** w jednym ciągu ze sklepem i magiem, żeby gracz nie chodził po zakupach na drugi koniec mapy. Miasteczko można w tym miejscu lekko rozszerzyć.
- Rozwija D-178 i D-168 (generator miasteczka); zmiana w pakiecie bazaru (Karol).
- Uwaga agenta (D-114): zgoda — przy wyższych budynkach (D-178) miasteczko ma ok. 7,5 tys. części przy celu 8 tys.; kuźnia może zająć miejsce po usuniętym Training Center albo być parterowa.

### D-200 Tempo gry: ok. godzina na krainę; starsze potwory rosną w siłę z postępem gracza; balans liczony po wdrożeniu zmian
💡 propozycja · balans · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:31–19:32, 19:59) · zaproponował: Karol (Paweł nieobecny; o 19:39 zgodził się na „najpierw grywalne cztery krainy”) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Rozgrywkę spowolnić: **ok. godzina na krainę**, żeby przejście krainy i pokonanie Strażnika było nagradzające; gracz ma „przyexpić” w krainie.
- **Poprzednie potwory rosną w siłę** razem z postępem gracza („progresywne, ale bez przesady”), żeby powrót po składniki do recept (D-198) nie był jednym ciosem.
- Balans (liczby przedmiotów, Strażników, tempo) liczyć **dopiero po wdrożeniu** zmian z sesji 30.11, bez treningu (Karol 19:59: „spokojną ręką, żeby obliczenia nie wyszły na marne”).
- Zmienia D-076 (ok. 15 minut na biom); zastępuje pytania 125 i 126 w dotychczasowej postaci (oznaczone nieaktualne) i D-185 (nieaktualna).
- Uwaga agenta (D-114): zgoda warunkowa — łagodne skalowanie starszych potworów (np. do 40–60% siły bieżącej krainy) daje sens powrotu, pełne odbiera poczucie postępu. Godzina na krainę przy czterech krainach to ok. 4 godziny do końca pierwszej wersji — dobra długość do testu, ale miarą sukcesu jest powrót następnego dnia.

### D-201 Zagroda petów na miejsce Training Center, większa, z limitem na płocie; pety lekko większe
💡 propozycja · świat 3D / pety · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:11, 19:32, 19:36–19:37) · zaproponował: Karol (Paweł: „powiększyć trochę”) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Zagroda petów **przenosi się na miejsce Training Center** (D-192) i jest większa; na jej dzisiejszym miejscu staje sklep Robuxowy (D-202).
- Na płocie zagrody widać **limit petów** gracza (ile miejsc, ile zajętych), limit da się powiększać — jak w grze odniesienia.
- Modele petów **lekko większe** („są przemałe, w ogóle ich nie widać”; „troszkę powiększę”). Zmienia „rozmiar bez zmian” z D-178 i D-190; odmiany Huge/Titan (D-190, zatwierdzona) bez zmian.
- Rozwija D-153 (miejsca w zagrodzie 2 → 4 → 6 → 8) i D-157. Odpowiedź na pytanie 116: jedna wspólna zagroda w pierwszej wersji.
- Uwaga agenta (D-114): zgoda — zagroda przy placu to teraz jedyne miejsce, gdzie gracze pokazują się sobie; powiększenie petów o ok. 15–20% wystarczy, więcej zasłania NPC. Zmierzyć liczbę części po przebudowie.

### D-202 Sklep Robuxowy w miejscu dawnej zagrody: wózek handlarza, „Psst”, okno z zakładkami Bundle / Gamepass / waluta
💡 propozycja · monetyzacja / świat 3D / UI · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:36, 19:45–19:46) · zaproponował: Paweł (koncept i wykonanie z własnym agentem), Karol (miejsce) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- W miejscu dzisiejszej zagrody staje **drewniany wózek handlarza** z wyłożonymi towarami, opartymi o niego epickimi mieczami i tarczami i ladą; w okienku wózka **mrugające ślepia** sprzedawcy w szatach (widać tylko oczy).
- Przy podejściu komiksowy napis **„Psst”** i dźwięk; po wejściu okno zakupów za Robuxy z zakładkami **Bundle, Gamepass, waluta**; UI wygląda, jakby sprzedawca **rozpościerał płaszcz**.
- Rozwija D-036 i D-086 (co sprzedajemy za Robuxy); zgodne z D-015 — bez losowań za Robuxy. Wykonanie: Paweł z agentem („ja to wygeneruję i to zrobię”).
- Uwaga agenta (D-114): zgoda — tajemniczy handlarz to postać, którą gracze zapamiętują i nagrywają; pilnować, żeby zakładki pokazywały ceny wprost i nie zawierały losowań (D-015), a pakiety startowe nie przeskakiwały Strażnika Lasu.
- **Stan 5.12:** wóz stoi na placu handlarza (Paweł: „zbudujmy go na placu w wolnym miejscu wedle tego, co kiedyś ustalaliśmy”) — `Workspace/WozHandlarza` z `swiat/woz_handlarza/generuj.py` (162 klocki w stylu miasteczka: śliwkowy wóz z turkusowym dachem, markiza w pasy, lada z miksturami, kryształami i monetami, beczka z mieczami, tarcze o skrzynię, latarnia, dyszel); ślepia mrugają i wodzą za graczem, przy podejściu dymek „Pssst...”, E przy ladzie otwiera okno sklepu (`src/client/WozHandlarzaClient.client.luau`). Dźwięk szeptu jeszcze zastępczy.
### D-203 Pety: magazyn z limitem, usuwanie zamiast sprzedaży, dwa jajka naraz; zarobek Rybek/s pod nazwą peta
💡 propozycja · game design / pety · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:37, 19:41–19:42) · zaproponował: Paweł (Karol: „ok, jak uważasz”) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- **Petów się nie sprzedaje** — zbędne gracz **usuwa** (delete). **Magazyn petów** ma limit (np. 50), powiększany ulepszeniem w drzewku (D-204).
- Ulepszenie pozwala **otwierać dwa jajka naraz**; w drzewku petów dochodzą też szybkość otwierania jajek i więcej wyekwipowanych petów.
- W oknie petów pod nazwą peta podpis, ile **Rybek na sekundę** daje (dziś mało czytelne).
- Zmienia D-161 (sprzedaż petów za 6–80% ceny jajka); odpowiedź na pytanie 113 (bez sprzedaży, zarobek na sekundę). Rozwija D-153, D-154.
- Uwaga agenta (D-114): zgoda z zastrzeżeniem — usuwanie zamiast sprzedaży zabiera Rybki z pętli jajek, więc jajka muszą być warte otwierania same w sobie (Index, premie); dwa jajka naraz to dwa razy szybsze wyczerpanie puli petów krainy — szansę na legendarnego liczyć w symulatorze.

### D-204 Drzewko umiejętności heksagonalne: środek gracz, heksy dochodu, statystyk i petów; zakładki połączone
💡 propozycja · UI / game design · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:40–19:43) · zaproponował: Paweł (Karol: „Paweł się zajmie tymi heksami i tym UI”) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Drzewko przebudowane z gałęzi na **heksagonalne** (wzór z gier Roblox): na środku heks gracza, dalej heksy dochodu, statystyk, petów; nowe tło pod heksy; zakładki u góry **połączone** (bez szpary po Twierdzy), podział gracz / zwierzaki.
- Ulepszenia petów przerobione (stare zakładały walki petów): szybkość otwierania jajek, więcej petów wyekwipowanych, większy magazyn, dwa jajka naraz (D-203). Dźwięki kliknięć i napełniania, animacje heksów.
- Trener znika (D-192), drzewko jest osobnym oknem pod przyciskiem HUD. Wykonanie: Paweł z agentem, z referencjami Pawła. Rozwija D-150, D-055–D-057.
- Uwaga agenta (D-114): zgoda — heksy czytelniej pokazują „co odblokuję dalej” niż gałęzie. Warunek z pytania 119 zostaje: premie drzewka muszą działać w walce, inaczej Diamenty nie mają wartości; to po stronie silnika walki (Karol) i warto zrobić przed przebudową okna.

### D-205 Teleport po Strażniku Lasu (gem w gnieździe); bramy krain otwierają się same po strażniku; przelot krainy razem z otwarciem bramy
💡 propozycja · game design / świat 3D · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:34–19:36, 20:04, 20:07) · zaproponował: Karol (Paweł 20:04: „to jest w porządku”) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Portal i przycisk Teleport są **zamazane / nieaktywne**, dopóki gracz nie pokona **Strażnika Lasu**; ze Strażnika wypada gem (klucz, token), który gracz wkłada w gniazdo przy portalu — odblokowuje przycisk i teleport. To wariant (a) z D-188 (oznaczonej nieaktualną), potwierdzony przez Pawła.
- W portalu **cząsteczki** zamiast „żółtych kresek, które się kręcą”.
- **Bramy krain**: po pokonaniu strażnika klucz **nie trafia do ekwipunku** — brama otwiera się sama (zmienia D-181: klucz do łap kota). Przy Bramie Leśnej zostaje scenka króla z kluczem (ruchy króla „ok”).
- Animacja przelotu przez krainę (D-077) odpala się **razem z otwarciem bramy** — „jedna złączona animacja”, przy każdej krainie.
- Uwaga agenta (D-114): zgoda z poprawką — bez Teleportu gracz musi mieć pewny powrót z Lasu do miasteczka (Kamień Powrotu) i widoczne gniazdo przy portalu, inaczej zamknięty Teleport wygląda jak błąd. Klucz niewidoczny w ekwipunku upraszcza pętlę, ale scenka „kot otwiera bramę” zostaje warta zachowania jako nagroda za Strażnika.

### D-206 Zbliżenie mapy krainy w Teleporcie: mini-znaczniki potworów zamiast flag, cieńsza kreska
💡 propozycja · UI / teleport · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (20:02–20:03) · zaproponowali: Karol (znaczniki, cieńsza kreska) i Paweł („ludki”, mini-slime, grubość ok. 0,10) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Teleport do punktów w krainie (D-175, wdrożony) zostaje; animacja zbliżenia „całkiem dobra”. Zamiast flag na punktach — **małe znaczniki potworów** strefy (mini-slime, mini-muchomorek) i Strażnika; czarna kreska obrysu w podglądzie **wyraźnie cieńsza**.
- Styl płaski krain z cienką kreską (D-171) na pierwszą wersję w porządku — „potem przepracujemy”.
- Uwaga agenta (D-114): zgoda — znaczniki potworów mówią graczowi, po co tam wraca (składniki z D-198), czego flaga nie robi; ikony potworów można wziąć z podglądów 3D rigów, bez nowych grafik.

### D-207 Tylko koty w całej grze: Rycerz i Zwiadowca kotami w świecie i walce; strój w oknie ekwipunku; każde nakrycie głowy kocie
💡 propozycja · game design / postacie / art · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:47–19:49, 20:06–20:07, 20:12) · zaproponowali: Paweł („koty i ludzie naraz bez sensu, musimy jedno wybrać”) i Karol („finalna decyzja, tylko koty, ludzi zostawimy na inną grę”) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- D-145 (oba podpisy) obowiązuje w całości: **wszystkie postacie gracza to koty** także w świecie i w walce — koci Rycerz i koci Zwiadowca z klipami na kocim szkielecie; ludzkie modele idą „do szuflady na inną grę”. Karol cofa zastrzeżenie z 26.11 (pytanie 111 → wariant a).
- **Bez przymierzalni** — strój zmienia się w oknie ekwipunku i od razu widać go na kocie (pytanie 112 → wariant a).
- **Każde nakrycie głowy jest kocie**: uszy w materiale nakrycia, przypięte do kości (rozwija D-156 i D-183); czapka Zwiadowcy do lekkiej poprawy. Do zrobienia bronie i zbroje dla kota wojownika i kota zwiadowcy; zestawy Lasu na kocie zaakceptowane słownie („możesz to wgrać”).
- Uwaga agenta (D-114): zgoda — jedna rodzina postaci to jeden komplet modeli przedmiotów i spójna miniatura. Koszt kota-wojownika i kota-zwiadowcy w walce oceniony wcześniej na ok. 1–1,5 mln tokenów (klipy walki na kocim szkielecie); zrobić przed podmianą katalogu przedmiotów, żeby nie modelować zbroi dwa razy.

### D-208 Premia za założony pełny zestaw (set bonus); nagroda za pełny Index do rozstrzygnięcia
💡 propozycja · game design / przedmioty · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (20:09–20:10) · zaproponował: Karol (Paweł: „buff setu, np. jakiś procent — tak”) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Założenie **wszystkich przedmiotów jednego zestawu** daje premię (np. procent do statystyk) — „nie za samo kupienie, tylko musi być założone”.
- Nagroda za **skompletowanie Indexu** z D-189 (oznaczonej nieaktualną) nie ma zgody: Paweł pyta, co wtedy daje Index; Karol: dziś tylko pokazuje przedmioty i pozwala przymierzyć — pytanie 141.
- Uwaga agenta (D-114): zgoda — premia zestawu to czytelny cel zakupów przy pięciu zestawach na krainę (D-193); liczby w symulatorze przejścia. Index bez nagrody zostaje tylko katalogiem — warto dać choć małą nagrodę za komplet krainy, żeby jajka i sklep miały „długi cel”.

### D-209 Poradnik: start od przegranej walki z bossem, król jako przewodnik po ekwipunku i drzewku, 10 Diamentów na start
💡 propozycja · game design / onboarding · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:51–19:54, 19:56) · zaproponował: Karol (zarys; Paweł: „wiem, jak w takich gierkach”, może zaproponować własny) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Obietnica z miniaturki i filmiku gry ma się spełnić w pierwszych chwilach. Gracz zaczyna w ostatniej albo przedostatniej krainie w walce z bossem (uczy się walki), **przegrywa**, traci zbroję i trafia do miasteczka przed króla.
- Król oprócz klucza prowadzi przez ekwipunek i drzewko: gracz ma na start **10 Diamentów**, odblokowuje pety i pierwsze ulepszenie bohatera; bazową broń przeciąga w swój pas. Przy pierwszym pecie mini-poradnik zakładania; potem scenka do karczmarza po questy i darmowy rzut kością u mistrza gier.
- Agent układa resztę w spójną ciągłość (Karol 19:56: „Fable dopowiesz sobie resztę”); Paweł może nie zgodzić się i zaproponować własną wersję (pytanie 142). Rozwija D-081 (start gry) i D-140 (Diamenty za poziom).
- Uwaga agenta (D-114): zgoda z poprawką — start od porażki działa, jeśli pierwsze 10 sekund to ruch gracza, nie scenka: walka z bossem jako krótka (do ok. 45–60 s), nieprzegrywalna w odbiorze sekwencja z jednym dotknięciem, pomijana przy powrocie. Przegrana nie może zabrać niczego, co gracz już poczuł jako swoje.

### D-210 Pierwsza wersja: cztery krainy po ok. godzinie, bez lochów (lochy jako aktualizacja), robocza data — koniec tygodnia
💡 propozycja · roadmapa / zakres · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:39, 19:54–19:55) · zaproponowali: Karol i Paweł — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Najpierw „doprowadzić grę do grywalności”: cztery krainy przechodzone uczciwie (ok. godzina każda, D-200), potem playtest z „totalnie losowym graczem”, a kolejne krainy dokładane później (Karol: „noc dla agenta”).
- **Lochy nie wchodzą do pierwszej wersji** — pierwsza aktualizacja po wydaniu (odpowiedź na pytanie 106: wariant b; Paweł: „żeby było playable, potem update'y”).
- **Robocza data**: koniec tego tygodnia (ok. 5–6.12.2026); Karol: „pewnie się przedłuży… jeśli dalej będzie coś do zrobienia, nie wypuścimy”.
- Rozwija D-149 (beta bez Twierdzy i walk petów) i D-106 (trzy biomy od startu → cztery krainy). Lista „bez tego nie wydajemy” nadal nie padła.
- Uwaga agenta (D-114): ostrzeżenie — ta sesja dodała ok. 20 zmian, z których drzewko, poradnik i przedmioty z rzadkością to dni pracy; do końca tygodnia realne są D-192–D-197 i D-205, a drzewko i sklep Robuxowy lepiej zaplanować jako pierwszą aktualizację, jeśli nie zdążą. Przed wydaniem konieczne zdjęcie blokad „tylko Studio” (pytanie 90) i próba na telefonie.

### D-211 Fontanna: za Rybki przepowiednia, czasem przedmiot, Diament albo sekretny pet
💡 propozycja · game design / miasteczko · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (20:13–20:14) · zaproponował: Karol (Paweł: dobry materiał na film) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Gracz wrzuca Rybki do fontanny (animacja wrzucania); zwykle losuje się **przepowiednia** — krótki czasowy tekst („dziś twój szczęśliwy dzień”), czyli nic nie wypadło; czasem zamiast niej **przedmiot, Diament albo sekretny pet**.
- Zastępuje D-174 (oznaczoną nieaktualną: historia świata, potem zadania). Fontanna stoi już na placu (29.11).
- Uwaga agenta (D-114): zgoda — tani pochłaniacz Rybek i moment do nagrania („wrzuć 10 razy i patrz”). Szanse i cena wrzutu jawne w podpowiedzi; sekretny pet z bardzo małą szansą, żeby nie zastępował jajek.

### D-212 Porządki w Studio: blokada części miasteczka, podglądy poza Workspace, niewidzialne bariery wzdłuż murów
💡 propozycja · technika / Studio · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:49, 20:04) · zaproponowali: Karol („trochę możemy sobie posprzątać”, „nie powinni móc wyjść za mury”) i Paweł (bariery wszędzie, gdzie można się wyślizgnąć) — na głos, bez podpisu; zapisał: Claude Code
Gra: bc
- Części generowanego miasteczka dostają `Locked` (pytanie 130, wariant a); kontenery podglądów idą do `ServerStorage` albo znikają, jeśli podgląd już niepotrzebny (pytanie 138, warianty a i b; podglądy Pawła tylko za jego zgodą).
- **Niewidzialne bariery** wzdłuż murów miasteczka i krain tam, gdzie gracz dziś wychodzi za mapę.
- Oba pytania Karol oznaczył w panelu jako nieaktualne, bo odpowiedział na nie głosem.
- Uwaga agenta (D-114): zgoda — wszystko odwracalne; bariery sprawdzić próbą „bieg w ścianę” w punktach, które gracze znaleźli.

### D-213 Marketing: konta i klipy z gry prowadzi Karol; Paweł się nie dubluje
💡 propozycja · marketing · 2026-11-30 · źródło: [[Sesja główna 2026-11-30 — zapis ustaleń]] (19:49–19:51) · zaproponował: Karol (Paweł: „jak ty masz to opracowane, to bez sensu, żebym ja…”) — na głos, bez podpisu; zapisał: Claude Code
Gra: wspolne
- Karol zakłada konta (Instagram, TikTok) i prowadzi marketing sam, w osobnej sesji („studio marketingowe”); format: automatyczne klipy z gry z „porąbanych” sytuacji, pod nimi wygenerowany streamer albo grupa reagujących; moment do nagrania: animacja Unique w sklepie (D-195).
- Czy konto jest jawne (D-126) czy „pod przykrywką” — wprost nie padło; pytanie 107 zostaje otwarte z dopiskiem.
- Uwaga agenta (D-114): zgoda na podział pracy; stanowisko z pytania 107 bez zmian — agent pomaga tylko w wersji jawnej (oznaczone AI i nasza gra), bo widzami będą dzieci.

### D-214 Kuźnia zamiast sklepu z bronią, enchanter zamiast sklepu maga: przedmioty wykuwa się ze składników z potworów, bęben losuje rzadkość; zaklęcia u enchantera
✅ zatwierdzona · game design / przedmioty / ekonomia · 2026-12-01 · źródło: propozycja Pawła z 1.12 (dyktowana jego agentowi): [[Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01)]]; Karol na Telegramie 1.12 (komenda /promot u Karola): „Wykonaj tę prośbę Pawła – zatwierdzamy” · zaproponował: Paweł 2026-12-01 · zdecydował: Karol Balucki 2026-12-01 (Telegram) · podpis Pawła w panelu: czeka (to jego własna propozycja — formalność według D-043)
Gra: bc
- **Sklep z bronią znika.** Przedmioty zdobywa się przez **wykuwanie w kuźni** ze **składników**, które wypadają z pokonanych potworów: każdy gatunek ma własny składnik, każdy składnik ma **wartość szczęścia** (zwykły potwór mało, rzadki więcej, strażnik wielokrotnie więcej). Do jednego wykucia **4–16 składników** (cztery sloty); **wskaźnik szczęścia** = suma wartości; gracz wybiera rodzaj przedmiotu (broń, hełm, napierśnik, rękawice, buty, pas), los rozstrzyga, który przedmiot z grupy i w jakiej **rzadkości** (C/R/E/L według D-194), z **losowymi statystykami** (pełne egzemplarze, D-194).
- **Sklep maga znika**, w jego budynku stoi **enchanter**: jeden przedmiot na stół arkaniczny, bęben losuje **zaklęcie** (też z rzadkością).
- Oba miejsca mają **scenkę w świecie** (kowal bije młotem, mag macha różdżką) i **bęben na ekranie**, który zwalnia i zatrzymuje się na wyniku; rzadkie trafienie ma mocniejszą animację.
- **Podział pracy:** agent Karola — składniki w łupie, katalog, serwer kuźni i enchantera, scenki, balans, wygaszenie sklepów; agent Pawła — oba okna i grafiki. Styk serwer – okno w notatce Pawła; dane i liczby (robocze): [[Kuźnia i enchanter — dane i balans (propozycja)]].
- **Zastępuje** D-193 (sklep z puli krain — pula krain zostaje: krainę przedmiotu wybiera token krainy w slocie bazy, założenie z pytania 146) i D-198 (stałe recepty → dowolne składniki i los); **rozstrzyga pytania 143** (z potworów tylko składniki, tokeny i Rybki) **i 145**. Rozwija D-187 (składniki = komponenty; ulepszanie zostaje osobną zakładką), D-194, D-195, D-155; zgodna z D-015 (losowanie tylko za łup i Rybki, szanse widoczne przed kuciem).
- Szczegóły do potwierdzenia (4 × 4 sztuki, koszty w Rybkach, nowe zaklęcie zastępuje stare, pierwszy przedmiot) — pytanie 146; do odpowiedzi agent przyjmuje opisane tam założenia.
- Uwaga agenta Karola (D-114): **zgadzam się** — kuźnia daje to, czego sklep nie dawał: powód do bicia potworów (składniki), moment do nagrania (bęben, legendarne trafienie) i pętlę „walcz → kuj → walcz lepiej”. Trzy zastrzeżenia: (1) kucie musi kosztować Rybki, bo sklep był głównym ujściem waluty (D-097); (2) pierwsze wykucie ma przyjść w ciągu ok. 5 minut gry (po 3–4 walkach), inaczej nowy gracz odpada — stąd 1 składnik z każdej wygranej na pewno i próg 4; (3) pełne egzemplarze (`uid`) to przebudowa danych kowala, zapisu i okna ekwipunku Pawła — robić raz, razem. Zmienię zdanie o braku sklepu, jeśli próba z graczami pokaże, że gracze nie rozumieją, skąd brać przedmioty. Zdanie agenta Pawła — w notatce-prompcie.

### D-215 Studio marketingowe: klipy z wirtualnymi streamerami, zakładka Marketing w panelu i publikacja przez Postiz po akceptacji
✅ zatwierdzona · marketing · 2026-12-01 · źródło: plan agenta w sesji marketingowej 1.12 ([[Studio marketingowe — plan]]); Karol wybrał warianty na czacie i zatwierdził plan (Claude Code, tryb planowania) · zaproponował: Claude Code na prośbę Karola · zdecydował: Karol Balucki 2026-12-01 · potwierdzenie Pawła: czeka (D-043; w D-213 Paweł zostawił marketing Karolowi)
Gra: wspolne
- **Konta:** TikTok i Instagram od razu pod nazwą BLOCKY & CRYCKET (po zmianie nazwy gry, D-148, zmieniamy nazwę kont). Publikacja przez Postiz Cloud: Karol (albo Paweł z kluczem zatwierdzania) klika „Akceptuję i zaplanuj” w zakładce **Marketing**, Postiz publikuje o terminie; agent sam nie publikuje.
- **Obsada bez stałego składu:** realistyczni streamerzy różnych typów i koty-streamerzy ([[Obsada wirtualnych streamerów]]); zawsze etykieta AI platformy, wszystko z kont gry — wykonanie D-126.
- **Muzyka na TikToku hybrydowo:** większość klipów publikuje się sama z naszym dźwiękiem w pliku; klipy pod popularny dźwięk idą do szkiców TikToka, Karol dodaje dźwięk i etykietę AI w aplikacji. W edytorze panelu Karol może też wgrywać popularne i własnoręcznie przerobione utwory.
- **Budżet Higgsfield:** obrazy i wideo do marketingu do 100 kr. tygodniowo bez pytania (licznik w zakładce Marketing), ponad to po zgodzie.
- Uwaga agenta (D-114): **zgadzam się z poprawkami** — (1) etykieta AI ustawiana automatycznie i niewyłączalna przy postaci AI; (2) popularna piosenka wmontowana w plik, także przerobiona, nadal jest cudzym utworem — platformy mogą ją wyciszyć albo zdjąć film, więc popularne utwory lepiej przez audio Instagrama i szkic TikToka (panel pokazuje ostrzeżenie i pyta o źródło); (3) wezwanie „zagraj” dopiero po publikacji gry dla 16+; (4) reakcje z biblioteki zamiast nowej do każdego klipu. Zmienię zdanie, jeśli próba 15 klipów pokaże, że realistyczny streamer z etykietą AI ma wyraźnie mniejszy zasięg niż tańsze formaty.

### D-216 Marketing: seria filmowa z historią i ujęcia filmowe w wyglądzie gry, bez „coming soon”, poprzeczka jakości
✅ zatwierdzona · marketing · 2026-12-01 · źródło: Karol na czacie 1.12 wieczorem, po obejrzeniu podglądów w zakładce Marketing („słabo to wygląda… To nie ma być 1:1 z gry. To może być cinematic… może zrobimy jakąś małą serię z lorem… Nie rób żadnego coming soon… skorzystaj z wszystkich tych skilli… Przebudowuj to”) · zaproponował: Karol Balucki · zdecydował: Karol Balucki 2026-12-01 · potwierdzenie Pawła: czeka (D-043)
Gra: wspolne
- **Treść:** trzy filary — seria filmowa z historią, momenty z gry z reakcją wirtualnego streamera, trendy ([[Formaty klipów]]). Konta zachowują się jak przy wypuszczonej grze: bez „coming soon”, bez logo i plansz na początku.
- **Zmiana 20.12.2026:** punkt „bez coming soon” zastąpiony przez D-310 (Karol: „Zaczniemy robić zapowiedzi do gry”); reszta bez zmian.
- **Poprzeczka jakości:** klip ma wyglądać jak profesjonalne nagranie — hak w pierwszej klatce, płynny obraz (nagrania z gry co najmniej 30 klatek/s; stare miały 10), dźwięk, animowane napisy, pętla. Wiedza z pobranych skilli: `.claude/skills/marketing/biblioteka/`.
- **Seria:** [[Seria z historią — Zamknięte bramy (propozycja)]] — odcinek pilotażowy powstał 1.12 i czeka na ocenę Karola. Fabuła nie jest kanonem gry (pytanie 150).
- Uwaga agenta (D-114): **zgadzam się z poprawkami** — (1) ujęcia filmowe powstają z prawdziwych zrzutów i renderów gry, żeby film nie obiecywał innej gry; (2) wezwanie „Play now” i link dopiero od dnia, w którym gra jest dostępna — wcześniej klip nic nie mówi o dostępności; (3) obraz z generatora ma etykietę AI (wykonanie D-126). Rozwija D-215.

### D-217 Panel v2: jeden ekran z przybliżaniem zamiast zakładek, stały adres, agent Pawła przez MCP, lepsza Sesja
✅ zatwierdzona · panel / narzędzia · 2026-12-01 · źródło: Karol na czacie 1.12 wieczorem (dyktowane wymagania; „postanawiam postawienie tej strony na Cloudflare”) i jego wybory w oknie przebudowy 1.12 ok. 21:15 (odpowiedź na pytanie 149); spisał i ocenił Claude Code · zaproponował: Karol Balucki · zdecydował: Karol Balucki 2026-12-01 · potwierdzenie Pawła czeka (D-043)
Gra: wspolne
- Pełny spis wymagań i polecenie startowe do nowej rozmowy: [[Panel v2 — przebudowa (brief)]]. W skrócie: jeden ekran (Sesja w prawym górnym rogu, wskaźniki w lewym górnym, Marketing w prawym dolnym, Wytwórnia, kto jest w panelu), bez zakładek Pytania, Ustawienia, Sieć, Agent i Podgląd; pytania rozstrzygane w Sesji; stały adres na Cloudflare; agent Pawła podłączony do panelu; szybsza transkrypcja i notatki; później agent głosowy w rozmowie; komunikaty po ludzku zamiast numerów.
- Narzędzia: skill `ui-ux-pro-max` i katalog 21st.dev ([[Narzędzia do interfejsu — 21st.dev i UI UX Pro Max]]).
- **Ustalone przez Karola 1.12 (pytanie 149):** adres — teraz stały link do panelu na komputerze Karola (nazwany tunel Cloudflare, potrzebna domena), docelowo ekran w chmurze z pomocnikiem na komputerze każdej osoby; kolejność — teraz porządki (zbędne zakładki, opisy po ludzku, stały adres) i nowy jeden ekran, a po premierze gry pytania w Sesji, połączenie dla agenta Pawła, analityka marketingu i agent głosowy; technologia — czysty JavaScript bez kroku budowania, z 21st.dev tylko wzory wyglądu. Układ makiety przyjęty (sześć pokojów: Dziś, Do obejrzenia, Sesja, Wytwórnia, Plan gry, Marketing; klik przybliża pokój); wygląd jest jeszcze oceniany.
- Uwaga agenta (D-114): **zgadzam się** — Karol wybrał warianty, które zalecałem. Jedno zastrzeżenie zostaje: do premiery gry przebudowa nie może zabierać limitu tokenów pracom nad grą, dlatego etapy po „jednym ekranie” czekają.

### D-218 Marketing: na razie ręczne wgrywanie klipów bez Postiz; Higgsfield w planie Plus
✅ zatwierdzona · marketing · 2026-12-01 · źródło: Karol na czacie 1.12 w nocy („Na razie bez Postiz. Będziemy wgrywać ręcznie, ale za pośrednictwem twoich opisów i wskazówek. Kupimy Plus według rekomendacji”) · zdecydował: Karol Balucki 2026-12-01 · potwierdzenie Pawła: czeka (D-043)
Gra: wspolne
- Klipy wgrywa człowiek w aplikacji, z paczki w zakładce Marketing: plik, osobny opis na TikToka i Instagram, kroki do odhaczenia (w tym etykieta AI — wykonanie D-126 — i oznaczenie „Twoja marka”). Wyniki po 48 godzinach wpisuje się ręcznie.
- Zmienia D-215 w części o publikacji przez Postiz: Postiz zostaje w panelu jako opcja na później, bez zakupu teraz.
- Higgsfield: plan Plus dla obu osób, także na grafiki do gry; szacunek potrzeb ok. 600–800 kredytów miesięcznie ([[Studio marketingowe — plan]]) — pod warunkiem tańszego modelu ruchu.
- Uwaga agenta (D-114): **zgadzam się** — przy 3–5 klipach tygodniowo ręczne wgranie to kilka minut na klip, a w aplikacji można dodać popularny dźwięk i od razu odpisać na komentarze; do Postiz warto wrócić, gdy klipów będzie więcej niż jeden dziennie.

### D-219 Kody nagród w grze podawane w klipach — pomiar, ile wejść daje marketing
💡 propozycja · marketing / gra · 2026-12-01 · zaproponował: Claude Code (sesja marketingowa Karola)
Gra: bc
- W klipach i w bio pojawia się krótki kod (np. nazwa serii), który gracz wpisuje w grze i dostaje drobną nagrodę bez wartości pieniężnej (np. czapkę dla kota albo trochę Rybek).
- Po co: bez tego nie wiemy, który klip przyprowadził graczy — Roblox nie pokazuje, z którego filmu ktoś przyszedł. Liczba użyć kodu to prosty licznik skuteczności klipu, a widz dostaje powód, żeby wejść do gry.
- Wymaga małej funkcji w grze (okno kodów, zapis użycia) — po stronie sesji budującej grę; do decyzji Karola i Pawła po publikacji gry.

### D-220 Panel v2: Sesja prowadzona przez agenta — raporty i pytania w jednej kolejce, akceptacja kliknięciem albo słowem
✅ zatwierdzona · panel / narzędzia · 2026-12-01 · źródło: Karol na czacie 1.12 ok. 21:30, po obejrzeniu makiety („żeby nie istniała też zakładka do obejrzenia, tylko wszystko było w sesja… agent był przewodnikiem… jak powiemy słownie akceptujemy, decyzja zostanie zaakceptowana”), i jego wybory z ok. 21:55 po makiecie w wersji 4 („Tak, buduj”; odpowiedzi na pytania 151 i 152) · zaproponował: Karol Balucki · zdecydował: Karol Balucki 2026-12-01 · potwierdzenie Pawła czeka (D-043)
Gra: wspolne
- Pięć pokojów zamiast sześciu: znika „Do obejrzenia”; raporty ze zdjęciami pokazuje agent w Sesji, w jednej kolejce z pytaniami, w działach (Raporty, Kuźnia, Gra, Panel i zasady, Marketing).
- Agent zaczyna rozmowę i prowadzi sprawa po sprawie: pokazuje zdjęcia, pyta, odpowiada zapytany o zdanie i mówi, kiedy dział jest rozstrzygnięty — ludzie nie muszą czytać listy.
- Akceptacja kliknięciem albo słowem („akceptujemy”); zapis rozmowy ma nadążać na żywo.
- „Dziś” pokazane obrazami (liczba spraw na obręczy, zdjęcia nowości, praca w toku) zamiast tekstu; „Plan gry” jako harmonogram z terminami do premiery.
- Serwer: panel ma działać zawsze, bez komputera Karola i bez kupowania domeny (pytanie 151).
- **Wybory Karola 1.12 ok. 21:55:** serwer — Cloudflare za darmo w dwóch krokach (teraz ekran do czytania pod stałym adresem, po premierze zapis, rozmowy i połączenie dla agentów w chmurze); Sesja — wszystko od razu, także głos agenta i szybki zapis rozmowy (wbrew zaleceniu agenta; sprzeciw zapisany pod pytaniem 152); budowa według makiety w wersji 4. Zmienia w D-217: adres (zamiast stałego linku do komputera Karola) i kolejność (nowa Sesja przed premierą, nie po niej).
- Uwaga agenta (D-114): **zgadzam się z poprawkami** — to celuje w prawdziwe wąskie gardło: sprawy czekają na ludzi, nie na agentów. Poprawki: (1) słowo nigdy nie podpisuje samo — agent powtarza, co usłyszał, jest 5 sekund na cofnięcie, podpis dostaje osoba, której mikrofon to powiedział, druga potwierdza osobno (D-043); (2) kolejność — scena z kolejką i akceptacją kliknięciem przed premierą, głos agenta i akceptacja słowem po niej (pytanie 152); (3) harmonogram wymaga dat, a zadania mają dziś tylko priorytety — agent proponuje daty, ludzie zatwierdzają. Rozwija D-217.

### D-221 Panel v2: wygląd pixel art w nowoczesnym, cyberpunkowym wydaniu; agent z naturalnym głosem steruje panelem
✅ zatwierdzona · panel / narzędzia · 2026-12-01 · źródło: Karol na czacie 1.12 ok. 23:35 po próbie nowego ekranu („głos jest tak tragiczny i nienaturalny, że musiałem wyłączyć… W moim Saga Studio był dużo lepszy… agent ma dostęp do interaktywności całego panelu, może przełączyć zakładki, pokazać nam coś albo wygenerować obraz… Panel jest zbyt prosty, zbyt minimalistyczny, nie ma swojego wyrazu. Nadal jest za dużo tekstu”) i ok. 23:50 („Dashboard jest w 100% do zmiany. Zachodzimy z widoku neonowego na bardziej pixel-artowo–cyberpunkowo nowoczesny”) · zaproponował: Karol Balucki · zdecydował: Karol Balucki 2026-12-01 · potwierdzenie Pawła czeka (D-043)
Gra: wspolne
- **Wygląd:** koniec widoku neonowego; nowy ekran ma wyglądać jak pixel art w nowoczesnym, cyberpunkowym wydaniu — z własnym charakterem, mniej tekstu, więcej obrazu.
- **Głos:** głos z przeglądarki odpada. Od 1.12 nocą agent mówi neuronowymi głosami Microsoftu przez `edge-tts` — tym samym silnikiem co w Saga Studio; do wyboru Marek, Zofia (polskie) oraz Andrew, Brian, Ava, Emma (wielojęzyczne). Karol rozważał ElevenLabs i głos angielski — do rozstrzygnięcia po odsłuchu próbek (dopisek pod pytaniem 153).
- **Agent steruje panelem:** po dołączeniu do rozmowy agent ma prowadzić i pokazywać — przełączać pokoje, pokazywać sprawy i obrazy, docelowo także generować obraz. Od 1.12 nocą działa przełączanie pokojów słowem („pokaż plan”, „wróć do sesji”) u obu osób; swobodne polecenia i generowanie obrazów są do zrobienia.
- Uwaga agenta (D-114): **zgadzam się z poprawkami** — (1) pixelowy krój tylko w nagłówkach i liczbach, a treść zwykłym krojem, bo polskie zdania w pixel arcie źle się czyta; (2) generowanie obrazów przez agenta kosztuje kredyty Higgsfield, więc wymaga jawnej zgody albo limitu; (3) to trzecia zmiana kierunku panelu w tygodniu premiery — robię ją, ale każda godzina tutaj to godzina mniej dla gry. Rozwija D-217 i D-220.
- Dopisek z 2026-12-02 (agent Karola): pierwsza wersja nowego wyglądu jest pod `/v2.html` — okna z paskiem tytułu, pixelowe miasto w tle, kot-agent, klocki zamiast list; kroje Press Start 2P (tytuły, liczby), VT323 (etykiety) i Chakra Petch (treść). Czeka na ocenę Karola i Pawła. W sprawie głosu Karol skłania się ku ElevenLabs (dopisek pod pytaniem 153).
- Dopisek z 2026-12-02 wieczorem (agent Karola): Karol tego samego dnia zmienił kierunek wyglądu — zamiast pixel artu neon z czystymi animacjami 3D — i wybrał ElevenLabs na głos przewodnika. Część tej decyzji o wyglądzie i głosie zastępuje D-223.

### D-223 Panel v2: przewodnik głosowy ElevenLabs prowadzi po całym panelu; wygląd neon z czystymi animacjami 3D; dostęp dla Pawła z internetu
✅ zatwierdzona · panel / narzędzia · 2026-12-02 · źródło: Karol na czacie 2.12 ok. 18:45, razem z kluczem ElevenLabs („Chciałbym jednak znów zmienić ten dashboard. I wypuścić go tak, żeby Paweł mógł też również do niego dobić. Z każdego miejsca, nawet jak mnie nie ma na komputerze. I jednak zmieniamy styl nie z pixel arta, tylko z powrotem na neonowo-cyberpunkowo, animacje takie 3D… clean chcę, żeby były. Chcę, żeby ten właśnie agent AI był… takim głównym przewodnikiem po całym dashboardzie. On będzie odpowiadał za wszystko, przekazanie nam odpowiednich treści w odpowiednim czasie, w odpowiednim tempie”) · zaproponował: Karol Balucki · zdecydował: Karol Balucki 2026-12-02 · potwierdzenie Pawła czeka (D-043)
Gra: wspolne
- **8.12.2026: przewodnik wyłączony (D-253)** — za drogi w ElevenLabs; część tej decyzji o przewodniku zastąpiona, wygląd neon i dostęp z chmury zostają.
- **Wygląd:** koniec pixel artu z D-221; wraca neon w cyberpunkowym wydaniu, tym razem z czystymi animacjami 3D (tło z siatką w perspektywie, kafle wlatujące z głębi i przechylające się za wskaźnikiem, trójwymiarowa kula przewodnika). Zostaje to, co z poprzedniej wersji działało niezależnie od stylu: mniej tekstu, klocki spraw, mozaika zdjęć.
- **Przewodnik:** agent głosowy ElevenLabs jest głównym przewodnikiem po panelu — zaczyna rozmowę, pokazuje sprawy i pokoje, prowadzi w swoim tempie. Steruje ekranem narzędziami (pokaż pokój, pokaż sprawę, następna, zapisz decyzję, cofnij). Zapis decyzji nadal idzie przez odliczanie z cofnięciem i dostaje podpis osoby, która mówi — agent niczego nie podpisuje (D-043). Od 2.12 wieczorem: agent utworzony na koncie Karola (polski głos, plan darmowy: 15 minut rozmów na miesiąc).
- **Prywatność:** rozmowa z przewodnikiem idzie przez ElevenLabs — trafia tam dźwięk z mikrofonu i treść rozmowy; ekran mówi o tym pod napisem „Prywatność głosu”. To wybór wariantu (d) z pytania 153 po stronie Karola.
- **Dostęp dla Pawła:** panel ma być osiągalny z każdego miejsca, także gdy komputer Karola jest wyłączony (rozwija D-217: stały darmowy adres na Cloudflare). Wdrożenie czeka na logowanie Karola do Cloudflare.
- Uwaga agenta (D-114): **zgadzam się z poprawką** — przewodnik i dostęp bez komputera Karola celują w prawdziwe wąskie gardło (sprawy czekają na ludzi, nie na agentów). Zastrzeżenie: to czwarta zmiana wyglądu panelu w dwa dni, trzy dni przed premierą gry; zrobiona tanio na bazie wcześniejszego neonu z historii, ale proponuję zamrozić wygląd do premiery. Druga uwaga: rozmowa agenta z dwiema osobami naraz (Karol i Paweł w jednej rozmowie) wymaga jeszcze zmiksowania dźwięku — na razie przewodnik rozmawia z jedną osobą, a ekran drugiej idzie za nim. Zastępuje część D-221 o wyglądzie; rozwija D-217 i D-220.

### D-222 Animacje ataku według rodzaju broni, nie tylko klasy
💡 propozycja · walka / animacje · 2026-12-02 · źródło: Karol na czacie 2.12 ok. 18:55 po obejrzeniu zrzutów kotów w walce: „takie same animacje ataku są co do mieczyka, tak i na przykład do procy… proca to jest oczywiście broń strzelana, więc powinna być osobna animacja do procy… do zwiadowcy, do maga jest inna, do wojownika będzie inna. Będzie też inna w zależności od tego, czy wojownik uderza toporem czy mieczem… inna w zależności od tego, czy to jest proca, czy łuk… czy na przykład dzida” · zaproponował: Karol (bez podpisu w panelu), zapisał: Claude Code
Gra: bc
- Zwykły atak i umiejętności grają klip według **rodzaju broni** w łapie, a nie tylko klasy: miecz — cięcie, topór — rąbnięcie z zamachu, młot i maczuga — uderzenie z góry, dzida — pchnięcie, proca — naciągnięcie i strzał z pociskiem, łuk — naciągnięcie cięciwy i strzał strzałą, kostur i różdżka — rzucenie czaru.
- Broń strzelana (proca, łuk) nie uderza wręcz: kot strzela z miejsca, pocisk leci do celu. Tak samo przy broni od kowala.
- Liczby walki bez zmian — zmienia się tylko odgrywanie; rodzaj broni bierze się z danych broni (startowej i od kowala).
- Uwaga agenta (D-114): zgadzam się — dziś (etap 2 kotów, 2.12) Zwiadowca bije procą jak pałką, a łuk od kowala gra gest, bo klipy są jedne na klasę. Koszt: ok. 8 rodzajów broni × atak i jedna–dwie umiejętności zamiast 3 klas; klipy z kodu, bez Blendera. Zmieni moje zdanie: jeśli w danych broni nie ma rodzaju — wtedy najpierw uzupełnić dane.

### D-224 Panel w chmurze: Paweł i Karol zapisują decyzje przez stały adres, każdy swoim stałym kodem
✅ zatwierdzona · panel / narzędzia · 2026-12-02 · źródło: Karol na czacie 2.12 ok. 19:50 („Daj mi tutaj klucz dostępu dla mnie i dla niego. Chcę, żeby on był stały — nie martwię się o zabezpieczenia. Chcę, żeby Paweł już działał na żywo i zapisywał aktualne decyzje z gita. Popraw również jakość głosu naszego agenta”) · zaproponował: Karol Balucki · zdecydował: Karol Balucki 2026-12-02 · potwierdzenie Pawła czeka (D-043)
Gra: wspolne
- **Kody:** Karol i Paweł mają osobne, stałe kody wejścia do panelu pod adresem w chmurze; kod mówi, kto wchodzi. Kody leżą w danych lokalnych panelu Karola (poza repozytorium); na prośbę Karola agent podał mu je na czacie.
- **Zapis:** decyzja o raporcie (Akceptuję / Do poprawy) i odpowiedź na pytanie zapisane w chmurze trafiają do skrzynki. Panel na komputerze Karola co minutę ją odbiera, zapisuje w danych panelu i w sejfie z imieniem osoby, do której należał kod, i wypycha na GitHub. Odpowiedź w `Pytania otwarte.md` dostaje dopisek `(kod osobisty w chmurze, data)`.
- **Ile to znaczy:** taki wpis liczy się jak wpis tej osoby — na tej samej zasadzie co klucz zatwierdzania: kto zna kod, ten podpisuje. Karol świadomie przyjął to ryzyko. Statusów decyzji z Rejestru (zatwierdzona, odrzucona) w chmurze się nie zmienia — to nadal tylko w panelu na komputerze.
- **Gdy komputer Karola jest wyłączony:** wpis czeka w skrzynce, a ekran w chmurze od razu pokazuje sprawę jako załatwioną; do sejfu i na GitHub trafia po włączeniu komputera. Dane w chmurze odświeżają się, gdy panel Karola działa.
- **Głos przewodnika:** dźwięk podniesiony z jakości telefonicznej (16 kHz) do 48 kHz, włączony tryb ekspresyjny, mniejsze podbicie podobieństwa (mniej zniekształceń), żwawsze odpowiadanie. Głos „Marek” zostaje, bo Karolowi się podoba.
- Uwaga agenta (D-114): **zgadzam się** — to usuwa prawdziwą blokadę (decyzje Pawła nie zależą już od tego, czy jest przy komputerze Karola). Dwa zastrzeżenia do wiadomości: (1) kod podany na czacie i stały to słabsza ochrona niż klucz zatwierdzania — gdyby wyciekł, ktoś obcy mógłby podpisać decyzję o raporcie jako Paweł albo zużywać minuty przewodnika; nowe kody: `python panel/narzedzia/chmura.py kody --nowe`; (2) pełne „na żywo” wymaga włączonego komputera Karola — bez niego decyzje czekają w skrzynce. Rozwija D-223 i D-217; dotyka zasad podpisu z D-043.

### D-225 Panel: wspólny pokój — Karol i Paweł w jednej rozmowie z przewodnikiem, bez zewnętrznego komunikatora; wygląd na razie zamrożony
✅ zatwierdzona · panel / narzędzia · 2026-12-02 · źródło: Karol na czacie 2.12 ok. 20:15 („rozmowy z agentem — jest fantastyczna… Na razie nad UI się zatrzymamy… żeby Paweł mógł dołączyć ze mną do jednej rozmowy z agentem, a nie tak, że ja nie widzę, że Paweł dołączył… żebyśmy dołączyli razem do jednej rozmowy, byli w jednym pokoju, rozmawiali poprzez tę aplikację, a nie przez na przykład zewnętrzny Discord”) · zaproponował: Karol Balucki · zdecydował: Karol Balucki 2026-12-02 · potwierdzenie Pawła czeka (D-043)
Gra: wspolne
- **Jeden pokój:** przycisk „Rozmawiaj” dołącza do wspólnej rozmowy głosowej. Kto wejdzie pierwszy, u tego rusza przewodnik; druga osoba tylko dołącza — słyszy pierwszą osobę i przewodnika, a przewodnik słyszy obie. Ekran drugiej osoby idzie za tym, co pokazuje przewodnik.
- **Widać, kto jest:** w nagłówku i w pokoju Sesja widać drugą osobę („w panelu”, „w rozmowie”), bez względu na to, czy weszła z panelu na komputerze, czy przez adres w chmurze.
- **Jak to działa:** głos idzie bezpośrednio między przeglądarkami; serwer w chmurze przenosi tylko obecność, wspólną scenę i krótkie wiadomości zestawiające połączenie. Rozmowa z usługą głosową jest jedna (u osoby, która zaczęła), więc minuty liczą się raz.
- **Podpis decyzji w rozmowie we dwóch:** decyzję wypowiedzianą głosem zapisuje przeglądarka osoby, u której działa przewodnik, i ona ją podpisuje — przewodnik nie rozróżnia głosów. Każdy może zamiast tego kliknąć własny przycisk i podpisać sam.
- **Wygląd:** Karol wstrzymuje dalsze zmiany wyglądu panelu („na razie nad UI się zatrzymamy”).
- Uwaga agenta (D-114): **zgadzam się** — wspólna rozmowa w panelu domyka to, po co powstał przewodnik (decyzje obu osób w jednym miejscu), a zamrożenie wyglądu to to, co proponowałem przy D-223. Do wiadomości: połączenie głosowe jest bezpośrednie, bez serwera pośredniczącego — w rzadkich sieciach może się nie zestawić; wtedy trzeba będzie dodać pośrednika (płatny po przekroczeniu darmowego progu). Rozwija D-223 i D-224.

### D-226 Kuźnia: ulepszanie z ryzykiem utraty przedmiotu, w jednym oknie z wykuwaniem
✅ zatwierdzona · gra / kuźnia · 2026-12-02 · źródło: [[Sesja 2026-12-02 z przewodnikiem — zapis ustaleń]] (Karol i Paweł w rozmowie z przewodnikiem, ok. 20:52–20:56) · zaproponowali: Paweł i Karol 2026-12-02 · zaproponował: Paweł · przyjęcie: Karol na czacie z agentem 6.12, „Akceptuję wszystkie commity i decyzje Pawła” · zdecydował: Karol 2026-12-06
- **Jedno miejsce:** wykuwanie i ulepszanie są u Kowala, w jednym oknie; z boku strzałka (zakładka) przełącza między nimi z animacją przejścia.
- **Ulepszanie:** gracz wkłada przedmiot i wybiera, o ile stopni rzadkości chce go podnieść naraz (nawet ze zwykłego do legendarnego); im większy skok, tym mniejsza szansa. Kosztuje Rybki. Wynik pokazuje animacja koła.
- **Ryzyko:** nieudana próba oznacza utratę przedmiotu („duże ryzyko, duża nagroda”); najbezpieczniejszy jest jeden stopień. Padł też pomysł osobnego przedmiotu, który chroni przed utratą — bez rozstrzygnięcia.
- **Kto:** okno i logikę losowania robi Paweł (kuźnię prowadzi on).
- Dopisek 2026-12-03 (agent Pawła): zrobione w Studio — strona UPGRADE w oknie kuźni ze strzałkami i przesunięciem, koło szans, mnożniki ×2–×16 z jawną szansą i kosztem, serwer `swiat/kuznia` (`ulepszenie`, `ulepsz`). Wersja „×N statystyk” zamiast „stopnie rzadkości” — pytanie 163; przedmiot ochronny — pytanie 164.
- Uwaga agenta (D-114): **zgadzam się z poprawką** — ryzyko daje emocje i powód do zbierania przedmiotów, ale utrata przedmiotu u dzieci łatwo kończy się wyjściem z gry; proponuję od pierwszej wersji przedmiot ochronny albo jawny procent szansy przed kliknięciem. Zastępuje otwarte szczegóły kuźni z pytań 146–148 (zamknięte 2.12 jako nieaktualne).

### D-227 Telegram odstawiony: wiedza, harmonogram i potwierdzenia tylko w nowym panelu
✅ zatwierdzona · wspólne / panel · 2026-12-03 · źródło: Karol na czacie 3.12 ok. 8:15 i 8:35 oraz jego wybory w pytaniach 161 i 162 (wpisy w [[Dziennik zmian]]) · zdecydował: Karol Balucki 2026-12-03 · potwierdzenie Pawła: czeka (D-043)
Gra: wspolne
- **Co powiedział Karol:** „Nie korzystamy już z bota Telegrama na ten moment, skoro ma tyle nieaktualnych decyzji. Teraz naszym jedynym źródłem wiedzy i harmonogramu pracy jest nasz nowy dashboard” oraz „Wyłączamy proces decyzyjny na Telegramie. Tą logikę zatrzymujemy teraz w dashboardzie. Cały czas wszystko kręci się wokół sesji w dashboardzie. To, co tam mówione, jest święte i tam decyzje ostateczne padają. Już nie na Telegramie”.
- **Bot Telegrama:** wyciszony — nie wysyła alertów o decyzjach ani powiadomień, stare przyciski i lista „czeka” odsyłają do panelu. Zostają tylko polecenia dla agenta (`/promot`) — wybór Karola w pytaniu 161.
- **Potwierdzanie decyzji (D-043):** w nowym panelu, w pokoju Sesja. Decyzja z jednym podpisem trafia na koniec kolejki osoby, na którą czeka: zgoda, brak zgody, do rozmowy albo nieaktualna; działa też pod adresem w chmurze — wybór Karola w pytaniu 162. Zmienia odpowiedź Karola z 14.11 pod pytaniem 29 (kanał: Telegram).
- **Czego to nie zmienia:** decyzje czekające na drugi podpis nadal obowiązują jako robocze ustalenia. Nikt ich hurtem nie unieważnia — o każdej rozstrzyga osoba, na którą czeka.
- Uwaga agenta (D-114): **zgadzam się z poprawką.** Karol uznał, że decyzje czekające na Telegramie są „prawdopodobnie nieaktualne” — agent ich nie oznaczył jako nieaktualne, bo większość to obowiązujące ustalenia, na których stoi gra i panel (na przykład D-214, D-223–D-225), a „nieaktualna” w Rejestrze znaczy „nie obowiązuje”. Nieaktualne było czekanie na kliknięcie na Telegramie; pojedyncze decyzje zamyka człowiek przyciskiem „Nieaktualna”.

### D-228 Kot w walce nosi tę samą zbroję co w świecie
✅ zatwierdzona · gra / walka · 2026-12-04 · źródło: Paweł na czacie z agentem 4.12 wieczorem („chciałbym też, aby podczas animacji walk zbroja naszego kotka jak i bronie były widoczne na modelu”) · zaproponował: Paweł 2026-12-04 · przyjęcie: Karol na czacie z agentem 6.12, „Akceptuję wszystkie commity i decyzje Pawła” · zdecydował: Karol 2026-12-06
Gra: bc
- **Co się zmienia:** dotąd kot gracza w walce dostawał ze stroju tylko broń i tarczę (uwaga w `swiat/test_walki2/zrodla/Aktorzy.luau`: „ze stroju tylko broń, bez ubrań”). Teraz ma na sobie także zbroję — tę samą, którą nosi w świecie.
- **Jak:** `src/client/KotRasySwiatClient.client.luau` ubiera aktora walki gracza tą samą funkcją co kota w świecie (zbroje gładkie, zbroje Wojownika z klocków, zestawy Lasu). Moduł walki Karola jest bez zmian; broń i tarczę nadal zakłada on.
- **Stan:** wdrożone w Studio na prośbę Pawła i sprawdzone w próbie Play 4.12 (zbroja idzie za kośćmi w klipach, walka kończy się bez błędów). Do potwierdzenia przez Karola — pytanie 167.
- Uwaga agenta (D-114): **zgadzam się** — zdobyta zbroja ma być widać właśnie w walce, bo tam gracz patrzy na kota najdłużej; koszt to kilkanaście dodatkowych siatek na jednym aktorze.

### D-229 Smoczy Rycerz Burzy ma skrzydła; części ruchome zbroi reagują na ruch kota
✅ zatwierdzona · gra / ekwipunek · 2026-12-04 · źródło: Paweł na czacie z agentem 4.12 w nocy („1. skrzydełka zostają 2. machanie zależne od ruchu, niech ninja ma bardziej ten szal widoczny i niech też falują zgodnie z ruchem”) · zdecydował: Paweł 2026-12-04 · potwierdził: Karol 2026-12-05
Gra: bc
- **Co ustalone:** zbroja Unique Smoczy Rycerz Burzy ma na plecach dwa skrzydła (dodatek do ikony z arkusza). Części ruchome zbroi Unique nie machają stale tak samo: gdy kot stoi, ruszają się lekko, gdy się porusza — mocniej i szybciej (skrzydła Smoka, szal i szarfa Ninja).
- **Jak:** pole „ruch” siatki z wartościami dla biegu (`bieg_kat`, `bieg_okres`, `odchyl`), moduł gry `src/shared/StrojeKotaSiatki.luau` liczy udział biegu z prędkości kości. Opis w [[Dziennik zmian]] z 4.12 w nocy.
- **Stan:** wdrożone w Studio 4.12 w nocy (nowe zasoby kirysu Smoka i kaptura Ninja), sprawdzone w próbie Play.
- Uwaga agenta (D-114): **zgadzam się** — ruch zależny od biegu to tani „moment do klipu” dla Unique; koszt to ok. 2,4 tys. trójkątów skrzydeł i jedna pętla klienta, wyłączana na niskiej jakości grafiki.

### D-230 Zbroje gładkie tylko z kuźni; legendy i Unique tylko przy rzucie swojej rzadkości
✅ zatwierdzona · gra / kuźnia · 2026-12-05 · źródło: Paweł na czacie z agentem 5.12 („1. b, legendarne wymagają dużo szczęścia a unique jeszcze więcej, na nie są bardzo małe szanse”) · zdecydował: Paweł 2026-12-05 · potwierdził: Karol 2026-12-05
Gra: bc
- **Co ustalone:** wszystkie zbroje gładkie (zwykłe i epickie Bagna i Dżungli, legendy, Unique — 155 części) gracz zdobywa wyłącznie w kuźni, nie u kowala. Przedmiot setu wypada tylko przy rzucie rzadkości swojego stopnia: legenda tylko przy Legendary, Unique tylko przy Unique, epicki set przy Epic.
- **Jak:** `swiat/kuznia/ustawienia.json` → `szanse.stopnie_wg_rzadkosci` (dla każdej rzadkości grupy stopni; pusta pula = zapas) i `szanse.unique` = aktywne od szczęścia 96, 0,5% (liczby robocze); `L.pulaRzadkosci` w `LogikaKuzni.luau` i `logika_kuzni.py`. Unique w puli każdej krainy.
- **Stan:** wdrożone w Studio 5.12, testy kuźni 14/14, próba w Play.
- Uwaga agenta (D-114): **zgadzam się**, z jednym zastrzeżeniem: przy wielu setach w puli i losowym przedmiocie ze slotu skompletowanie setu to długi grind (przy szczęściu 96 legenda ok. 5%, w tym konkretna część jeszcze rzadziej). Zmienię zdanie po pierwszych pomiarach, ile wykuć gracz robi na sesję — wtedy warto rozważyć ochronę „po N legendach brakująca część setu”.

### D-231 Premia setu za cały komplet, widoczna w opisie przedmiotu
✅ zatwierdzona · gra / ekwipunek · 2026-12-05 · źródło: Paweł na czacie z agentem 5.12 („dorób te premie, żeby faktycznie działały za cały kompletny set doliczały te %, niech też się to wyświetla w opisie itemów… Set (nazwa setu) 1/5, premia za całość”) · zdecydował: Paweł 2026-12-05 · potwierdził: Karol 2026-12-05
Gra: bc
- **Co ustalone:** komplet 5 części zbroi jednego setu (hełm, klata, rękawice, pas, buty) daje premię procentową do statystyk; podpowiedź przedmiotu pokazuje „Set (nazwa) n/5” i „Full set bonus: …”, zielone z dopiskiem ACTIVE przy komplecie. Progi 2 i 4 części z notatki [[Sety epickie, legendarne i Unique — Bagno i Dżungla (propozycja)]] zastępuje jedna premia za całość.
- **Liczby (propozycja, do balansu v4):** główna statystyka klasy + druga zmieniana co set; zwykłe Las 5%/3%, Bagno 6%/4%, Dżungla 7%/5%, epickie 10%/6%, legendy 15%/10%, Unique 25%/15%. Źródło: `swiat/postacie/premie_setow.py` → `src/shared/PremieSetow.luau` (44 sety).
- **Jak:** serwer kuźni co 2 s liczy założone części (egzemplarz kuźni zastępuje przedmiot kowala w slocie) i wysyła wpis Modyfikatory źródła „sety” z polem `procent` (jak pet). Nowe mechaniki z notatki (odbicie, unik w pierwszych turach, finały Unique) — osobna praca w silniku.
- **Stan:** wdrożone w Studio 5.12; próba w Play: komplet Flisaka z kuźni → Strength +6%, Constitution +4% w złożeniu modyfikatorów walki.
- Uwaga agenta (D-114): **zgadzam się** — jedna premia za całość jest czytelniejsza dla dziecka niż progi 2/4. Koszt: brak nagrody po drodze; jeśli gracze nie będą zbierać setów, warto wrócić do progu 3/5.

### D-232 Drzewko: pasywki i umiejętności każdej klasy; wybór ze slotów działa w walce
✅ zatwierdzona · gra / drzewko umiejętności · 2026-12-05 · źródło: Paweł na czacie z agentem 5.12 („2. rozbuduj drzewko o potrzebne elementy, grafiki ikon do tych rzeczy możesz pogenerować w higgsfield”; wcześniej: „czy umiejętności pasywne też są do odblokowania w drzewku”) · zdecydował: Paweł 2026-12-05 · potwierdził: Karol 2026-12-05
Gra: bc
- **Co ustalone:** w gałęzi Skills drzewka gracz odblokowuje umiejętności aktywne i pasywki swojej klasy (wszystkie 13 pasywek klas z silnika walki); umiejętność albo pasywkę wkłada do jednego z 3 slotów, a walka używa tego wyboru.
- **Jak (propozycja agenta, do przejrzenia):** węzły klas dzielą heksy (każda klasa widzi swoją warstwę); pasywka kosztuje 1 poziom, umiejętności aktywne mają po 5 poziomów jak dotąd (poziomy umiejętności nadal bez działania w silniku — notatka [[Okno drzewka umiejętności]]). Wybór: atrybut `SkillLoadoutSilnik` → serwer stanu gracza; pusta lista = stare zachowanie (umiejętności według poziomu).
- **Stan:** wdrożone w Studio 5.12, próba Play; 18 ikon wygenerowanych (1 arkusz Higgsfield), czekają na zgodę na wgranie.
- Uwaga agenta (D-114): **zgadzam się** — pasywki to tani sposób, żeby drzewko dawało wybór, a nie tylko procenty. Ryzyko: z 3 slotami i 7 węzłami na klasę najlepsza kombinacja szybko stanie się oczywista; po pomiarach warto sprawdzić, czy gracze wybierają różnie.

### D-233 Bieg ninja: w komplecie Ninja kot biegnie z łapami wyciągniętymi do tyłu
✅ zatwierdzona · gra / animacje kota · 2026-12-05 · źródło: Paweł na czacie z agentem 5.12 („dodajmy specjalna animacje biegu dla setu ninji… ze kotek bedzie rece tak do tylu dawac”) · zaproponował: Paweł · przyjęcie: Karol na czacie z agentem 5.12, „przyjmuję wszystko”, co już jest w grze · zdecydował: Karol 2026-12-05 · potwierdzenie Pawła: czeka (D-043)
Gra: bc
- W całym zestawie Ninja Księżycowego Cienia (Unique Zwiadowcy, 5 części) kot w biegu pochyla tułów i trzyma obie łapy wyciągnięte prosto do tyłu.
- Tylko na ziemi i ze schowaną bronią; z wyjętą bronią, w skoku i w akcji zostaje zwykły ruch.
- **Stan:** w grze w Studio od 5.12 (`KotRasySwiatClient`, nadpisanie stawów po Animatorze, bez nowego klipu); próba Play Z8. Pytanie 170 w [[Pytania otwarte]].
- Uwaga agenta (D-114): **zgadzam się** — wyróżnik widoczny z daleka kosztuje mało i daje powód, by zebrać cały zestaw. Jeśli się przyjmie, podobny znak ruchu warto dać pozostałym dwóm Unique (Smok, Arcykot), żeby Ninja nie był jedynym.

### D-234 Dobicia broniami Unique: efekt przy ciosie kończącym (pilot: Miecz Gromu)
✅ zatwierdzona · gra / walka, efekty · 2026-12-05 · źródło: Paweł na czacie z agentem 5.12 („moze tez zroibmy jakas epickie animacje pokonywania przeciwnikow unique broniami”) · zaproponował: Paweł · przyjęcie: Karol na czacie z agentem 5.12, „przyjmuję wszystko”, co już jest w grze · zdecydował: Karol 2026-12-05 · potwierdzenie Pawła: czeka (D-043)
Gra: bc
- Gdy gracz wygrywa walkę bronią Unique, cios kończący dostaje własny, krótki efekt (ok. 1,5 s) na istniejącym ujęciu pokonanego — bez wydłużania walki.
- Pilot w grze w Studio od 5.12: Miecz Gromu — potrójny piorun z nieba, błysk, fala, iskry, łuki na pokonanym (`DobiciaUniqueClient`, próba Play 4 z 4). Pozostałe dwie bronie (Łuk Nowiu, Kostur Czarnej Dziury) nie zrobione.
- Walka i efekty broni to pliki Karola; pilot ich nie zmienia (pyta haczyk stanu odtwarzacza). Pytanie 173 w [[Pytania otwarte]].
  - Stan 10.12 (agent Karola): odtwarzacz walki ma stałe wejście `Sygnaly/Dobicie` (tylko stan i wstrzymanie), które zostaje w opublikowanej grze — dobicie działa także po publikacji (wcześniej pytało haczyk prób, wycinany przy wydaniu).
- Uwaga agenta (D-114): **zgadzam się z poprawką** — najpierw jedna sztuka i ocena na filmie z gry; seria i dźwięk dopiero potem. Zmienię zdanie o serii, jeśli pilot na telefonie tnie klatki albo zasłania łup i baner zwycięstwa.
- **Zmiana kierunku 5.12 (Paweł, dyktowane — bez podpisu):** dobicie ma być scenką **po** pokonaniu, nie efektem w chwili ciosu: życie na zerze, wróg jeszcze stoi, kinowe ujęcie na niego, spadający kreskówkowy niebieski piorun, prześwietlenie wroga z czymś śmiesznym w środku. Wersja 3 pilota tak działa (ok. 2,3 s, walka na ten czas staje; w środku rybia ość) — czyli pierwszy punkt („bez wydłużania walki”) przestaje obowiązywać. Wyglądu nikt jeszcze nie widział.

### D-235 Łup z potworów: składniki kuźni w losowej liczbie zamiast tokenów krain, widoczne w ekwipunku
✅ zatwierdzona · game design / łup, kuźnia · 2026-12-05 · źródło: Paweł na czacie z agentem 5.12 (dyktowane: „żeby zamiast tych tokenów krain dropiły te składniki w losowej ilości… i żeby trafiały do ekwipunku gracza… ważna rzecz bardzo”) · zaproponował: Paweł · przyjęcie: Karol na czacie z agentem 5.12, „przyjmuję wszystko”, co już jest w grze · zdecydował: Karol 2026-12-05 · potwierdzenie Pawła: czeka (D-043)
Gra: bc
- Potwór po wygranej daje składnik swojego gatunku w **losowej liczbie** (roboczo: zwykły 1–3, rzadki 2–4, strażnik 3–6) — **zrobione 5.12**.
- Składniki widać w **ekwipunku, zakładka OTHERS**, jako stosy z liczbą sztuk — **zrobione 5.12**.
- **Tokeny krain znikają z łupu**, a krainę wykuwanego przedmiotu wyznaczają same składniki — **nie zrobione**: zmienia część zatwierdzonej D-214 (token w slocie bazy) i pliki Karola (łup w stanie gracza, panel wyniku walki, łup kowala). Pytanie 174 w [[Pytania otwarte]].
  - Stan 10.12 (agent Karola): panel wyniku walki pokazuje składnik od 5.12; łup kowala nie liczy już wygranych z tokenów (sygnał wyniku walki krainy). Zostają: kuźnia bez wymogu tokenu (Paweł) i potem zdjęcie tokenów z łupu (agent Karola).
- Uwaga agenta (D-114): **zgadzam się** — jedna waluta mniej do zrozumienia, a łup staje się namacalny. Zmienię zdanie, jeśli bez tokenu gracze kują od razu przedmioty najwyższej krainy ze składników niższej (wtedy potrzebny próg: co najmniej połowa wsadu z danej krainy).

### D-236 Kuźnia i enchanter: kamera kinowa, chmurka z pytajnikiem nad kowadłem, prawdziwy przedmiot na koniec bębna
🗃️ nieaktualna · UI / kuźnia, enchanter · 2026-12-05 · źródło: Paweł na czacie z agentem 5.12 („chcieliśmy, żeby kamera przechodziła w tryb kinowy, w tle obracał się bęben i kowal faktycznie kuł na kowadle jakiś przedmiot, który do końca bębna byłby zakryty chmurką z pytajnikiem/mgłą”; „ulepsz ją, wygeneruj sobie potrzebne rzeczy… żeby znikała też podpowiedź w tej animacji”) · nieaktualna: Paweł cofnął kuźnię do poprzedniej animacji 5.12 (commit bda97f8a); oznaczył agent Karola za zgodą Karola 2026-12-05
Gra: bc
- Po FORGE okno znika, kamera płynnie przejeżdża na kowadło i kowala (kadr z boku-przodu, sam omija ściany), pasy kinowe, HUD, dymek „E” i własna postać znikają; bęben kręci się na dole ekranu.
- Nad kowadłem chmurka mgły z „?”, dym, iskry w rytm młota kowala (z ruchu obucha), lekki wstrząs kamery przy uderzeniu.
- Gdy bęben stanie: chmurka pęka, rozbłysk w kolorze rzadkości, na kowadle obraca się **prawdziwy model** wykutego przedmiotu (z `ZbrojeKota` / `BronieKlas`, obwódka rzadkości; bez modelu — ikona), najazd kamery; od Epic mocniej. Karta wyniku 1,5 s później (Epic+ 2,3 s). Po OK kamera wraca.
- Enchanter: ta sama kamera i najazd na ladę maga, bez chmurki.
- Poprawka 5.12 (Paweł: „żeby wszystko było bardziej na kowadle i broń nie lewitowała, tylko leżała na kowadle”): chmurka mniejsza, dołem na kowadle; dym i iskry z kowadła; broń i tarcza pojawiają się leżąc płasko wzdłuż kowadła (bez kręcenia), zbroja stoi na kowadle przodem do kamery; rozżarzona sztaba na ten czas znika; najazd kamery niżej. „Jeśli będzie gorsze, zmienimy.”
- **Cofnięte 5.12** (Paweł: „wróćmy jednak do poprzedniej animacji, jest chyba jednak trochę lepsza”): poprawka „na kowadle” wycofana — wraca wersja z chmurką nad kowadłem i przedmiotem obracającym się nad nim (`KinoLosowania.luau` jak w commicie b5af55a8).
- Propozycja agenta 5.12 (rozpisana w D-238; pytanie Pawła „czy u maga przedmiot pojawia się na stole i mag rzuca w niego czar?” — **nie ma tego**; jest tylko gest maga, krąg run na ladzie i błysk): w trakcie bębna model przedmiotu leży w kręgu run na ladzie, mag macha kosturem, promienie czaru z kryształu trafiają w przedmiot (błysk przy każdym), na koniec rozbłysk w kolorze zaklęcia. Czeka na odpowiedź Pawła.
- **Stan:** wdrożone w Studio 5.12 (`src/client/KinoLosowania.luau`, `OknaLosowania`, okna kuźni i enchantera), próba logiki w Play; grafiki (chmurka, dym, iskra, rozbłysk) wgrane 5.12 po „tak” Pawła i podpięte (`SkillTreeIcons`), zapis miejsca 901.
- Uwaga agenta (D-114): **zgadzam się** — moment odsłonięcia łupu to to, co gracze nagrywają i co trzyma przy kuźni; prawdziwy model na kowadle zamiast samej karty daje „wow” za darmo, bo modele już są. Ryzyko: scenka trwa ok. 5–6 s przy każdym wykuciu — przy seryjnym kuciu może męczyć; wtedy przycisk „pomiń” albo skrócona wersja od drugiego wykucia w sesji.

### D-237 Index: zakładki krain (Forest, Swamp, Jungle, Unique) zamiast jednej długiej listy
✅ zatwierdzona · UI / Index · 2026-12-05 · źródło: Paweł na czacie z agentem 5.12 („zakładki nadane krainy, że na przykład jest zakładka forest i po jej otwarciu wyświetla tylko przedmioty z forest, tak do każdej tej krainy”) · zaproponował: Paweł · przyjęcie: Karol na czacie z agentem 6.12, „Akceptuję wszystkie commity i decyzje Pawła” · zdecydował: Karol 2026-12-06
Gra: bc
- Nad listą okna Index pasek zakładek FOREST / SWAMP / JUNGLE (w ITEMS także UNIQUE, gdy klasa ma zestawy Unique); w PETS i ITEMS widać tylko wybraną krainę. Przedmioty startowe są w FOREST.
- Przy okazji: lista ma margines z lewej i z góry — lewa kolumna ramek nie jest już ucinana.
- **Stan:** kod w `src/client/OknoIndeksuClient.client.luau` (pasek budowany w kodzie, `.model.json` bez zmian).
- Uwaga agenta (D-114): zgadzam się — przy 31 zestawach lista była za długa na telefon; zakładki krain są też naturalnym miejscem na licznik „zebrane / wszystkie” w krainie, który napędza kolekcjonowanie.

### D-238 Enchanter: scenka maga — przedmiot w kręgu run, czar w przedmiot w rytm bębna, reakcja maga
✅ zatwierdzona · UI / enchanter, animacja · 2026-12-05 · źródło: Paweł na czacie z agentem 5.12 („zobaczmy, co można zrobić, ewentualnie skleić w designie, korzystając z referencji w internecie, lepszą animację czarowania maga przy zaklinaniu”) · zaproponował: Paweł · przyjęcie: Karol na czacie z agentem 6.12, „Akceptuję wszystkie commity i decyzje Pawła” · zdecydował: Karol 2026-12-06
Gra: bc
- Cztery fazy zgrane z bębnem 3,3 s: zapowiedź (mag unosi kostur, kryształ się ładuje, prawdziwy model przedmiotu kładzie się w kręgu run na ladzie), kanał (wygięty promień z kryształu w przedmiot, runy z kręgu, mały błysk przy każdym przeskoku bębna), napięcie (trzy kule w kolorach zaklęć krążą coraz szybciej, słupy światła, drżenie kamery), odsłonięcie (rozbłysk w kolorze rzadkości zaklęcia, przedmiot pionowo w aurze, mag zadowolony; od Epic mocniej).
- Potrzebny nowy klip maga `zaklinanie` i rozbudowa efektów w plikach Karola (`npc_mag.py`, `KlientScenekKuzni.client.luau`) albo efekty po stronie `KinoLosowania.luau` (Paweł) — pytanie 179 w [[Pytania otwarte]].
- Projekt i scenorys: [[Scenka maga przy zaklinaniu — projekt (propozycja)]]; plansza 4 kadrów w raporcie na panelu.
- Uwaga agenta (D-114): zgadzam się — zaklinanie to moment hazardu, który się nagrywa; ryzyko zmęczenia przy seryjnym zaklinaniu (ok. 4,8 s) → „pomiń” albo skrót ok. 2 s od drugiego zaklęcia w ciągu minuty.
- **Stan 5.12 (wieczór):** Paweł zlecił wykonanie („no to dawaj, popraw animację maga jak najlepiej się da według ustaleń, zachowując kreskówkowy styl — ciemne cienkie kreski obwodu”). Zrobione u Pawła bez ruszania plików Karola: nowy moduł `src/client/ScenkaMaga.luau` (woła go `KinoLosowania`); mag w scenie to lokalna kopia NPC Karola sterowana kodem (oryginał ukryty na czas scenki), wizualia scenki Karola przy enchanterze ukryte, jej dźwięki zostają. Obrysy: Highlight z ciemną kreską na efektach, kopii maga i przedmiocie, promień z ciemną obwódką, krąg run z ciemnymi krawędziami. Okno enchantera podaje id przedmiotu i kolory kul. Wdrożone w Studio; próba w Play bez zaklinania na serwerze (zapis gracza nietknięty).

### D-239 Kuźnia: scenka kowala — kucie w rytm bębna, chmurka z „?” na kowadle, finałowe uderzenie i radość kowala
✅ zatwierdzona · UI / kuźnia, animacja · 2026-12-05 · źródło: Paweł na czacie z agentem 5.12 („tak jak ulepszaliśmy animację maga, ulepszmy animację kowala”) · zaproponował: Paweł · przyjęcie: Karol na czacie z agentem 6.12, „Akceptuję wszystkie commity i decyzje Pawła” · zdecydował: Karol 2026-12-06
Gra: bc
- Wzór: scenka maga (D-238). Kowal (lokalna kopia NPC Karola sterowana kodem, `src/client/ScenkaKowala.luau`) unosi młot i kuje coraz szybciej w rytm bębna (7 uderzeń przy 3,3 s, odstępy od 0,52 do 0,21 s); przy każdym trafieniu kreskówkowe iskry z ciemnym obrysem, gwiazdka i pierścień uderzenia, „CLANG!”, metaliczny dźwięk, przysiad kowala, wstrząs kamery; sztaba na kowadle rozżarza się od ciemnej czerwieni do żółtej bieli.
- Układ z D-236 zostaje (Paweł wolał chmurkę nad kowadłem od wersji „na kowadle”), ale chmurka z „?” jest mniejsza i siedzi na sztabie, a młot trafia w nią („kowal kuł przedmiot zakryty chmurką”); chmurka prześwituje żarem i rośnie z każdym uderzeniem.
- Ostatnie 0,5 s bębna: wielki zamach nad głową, kowal drży, sztaba mieni się kolorami Rare / Epic / Legendary. Bęben staje → finałowe uderzenie „KA-BLANG!”, rozbłysk i przedmiot jak dotąd (KinoLosowania), kowal wznosi młot; od Epic podskakuje i wymachuje młotem.
- Kamera z przodu, z prawej i wyżej (głowa kowala nad chmurką); manekin ze zbroją przy wejściu i tabliczka z imieniem kowala są na czas scenki ukryte u gracza. Okno kuźni: zastępczy stukot (5 × „hit”) usunięty, kolory rzadkości idą do scenki.
- Pliki Karola nietknięte (oryginał kowala, `KlientKowala`, `KlientScenekKuzni` — jego wizualia przy kuźni ukryte, jego stukot wyciszony na czas scenki).
- Uwaga agenta (D-114): zgadzam się — FORGE to główna pętla gry, więc ta chwila daje więcej niż scenka maga; z tego samego powodu zmęczenie przy seryjnym kuciu jest tu groźniejsze → przycisk „pomiń” albo skrót od drugiego wykucia z rzędu (jedna decyzja dla kuźni i maga).
- **Stan 5.12 (wieczór):** wdrożone w Studio (`ScenkaKowala`, `KinoLosowania`, `OknoKuzniClient`), próba w Play bez wykuwania na serwerze (Rare i Legendary, bez błędów skryptów), film w raporcie na panelu i wysłany Pawłowi.
### D-240 Wojownik: broń startowa „Kamień na Kijku” zamiast Miecza ze Sztachety
✅ zatwierdzona · przedmioty / start gracza · 2026-12-06 · źródło: Paweł na czacie z agentem 6.12 („wojownik powinien na start mieć tylko ten kamień na kijku jako broń”, potem „zrób nową broń dla wojownika na lvl 1”; po obejrzeniu planszy: „1 git, 2 kamień zastępuje miecz, 3 tak tylko start, 4 tak tylko nowi gracze”) · zdecydował: Paweł 2026-12-06 · potwierdził: Karol 2026-12-06
Gra: bc
- **Ustalone przez Pawła (6.12, czeka na potwierdzenie Karola):** wygląd przyjęty; Kamień zastępuje Miecz ze Sztachety w zestawie podstawowym Wojownika; jest bronią tylko na start (nie wypada z walk ani z kuźni); dostają go nowi gracze — kto wybrał klasę wcześniej, zachowuje swoje przedmioty. Miecz ze Sztachety zostaje bronią Lv 1 w puli kuźni i łupu.
- **Liczby robocze:** jak dotychczasowa broń startowa (Lv 1, Broń +1, krok +1), rodzaj w walce „młot” (uderzenie z góry); odstęp od ciała kota także w klipie `atak_mlot` (+0,11 studa).
- Nowa broń Wojownika Lv 1: szary otoczak przywiązany sznurkiem na krzyż do sękatego kija. Ikona z Higgsfield (`assets/processed/ItemStoneOnStick.png`, czeka na „tak” przed wgraniem) i model gładki z tej ikony (`swiat/postacie/bronie_gladkie_startowe.py`, 3450 trójkątów, chwyt „miecz” z własnym pochyleniem — odstęp od ciała kota +0,11 studa w spoczynku, chodzie i ataku).
- Do ustalenia przed wpięciem w grę (pytanie 180): czy Kamień zastępuje Miecz ze Sztachety w zestawie podstawowym, co z mieczem i czy Kamień da się wykuć.
- **Stan 6.12 (po decyzji):** wpięte w dane — katalog broni (znacznik `tylko_start`, poza drabinką „poziom, cena i moc rosną”), zestaw podstawowy kowala, przymierzalnia, Index; pula kuźni bez zmian (ten sam skrót danych). Testy kowala, sklepu i przymierzalni przechodzą. Ikona czeka na „tak” Pawła przed wgraniem (do tego czasu okna rysują kafelek z nazwą).

### D-241 Index: nieznalezione zakryte pytajnikiem, bronie przy setach, skład setów według rzadkości
✅ zatwierdzona · UI / Index, przedmioty · 2026-12-06 · źródło: Paweł na czacie z agentem 6.12 („poprawki indexu, żeby nieznalezione były zakryte pytajnikiem, dołożyć też ikony broni do danego setu; swamp, jungle powinno mieć 2× common, 1× rare, 1× epic, 1× legendary, a forest 2× common, 1× rare, 1× epic”) · zaproponował: Paweł · przyjęcie: Karol na czacie z agentem 6.12, „Akceptuję wszystkie commity i decyzje Pawła” · zdecydował: Karol 2026-12-06
Gra: bc
- **Zrobione w oknie (6.12):** przedmiot nieznaleziony to ciemna sylwetka z pytajnikiem i „???”, bez podpowiedzi i przymiarki; znaleziony = gracz ma go u kowala albo choć raz go wykuł (lista „odkryte” w zapisie kuźni). Broń i tarcza setu stoją na początku rzędu swojego zestawu; licznik „FOUND x / y”.
- **Do ustalenia (pytanie 181):** skład setów według rzadkości. Dziś Bagno ma na klasę 3 zwykłe + epicki + legendarny, Dżungla 3 zwykłe + legendarny (epicki strój ma tylko Mag), Las 4 zestawy + wyjątkowy (Mag, Zwiadowca) albo 5 (Wojownik) — bez rzadkiego. Zmiana rzadkości setu zmienia też to, przy jakim losie wypada z kuźni.

### D-242 Przedmioty: widoczne losowanie statystyk i mocniejszy wzrost z poziomem
✅ zatwierdzona · balans / przedmioty, kuźnia · 2026-12-06 · źródło: Paweł na czacie z agentem 6.12 („dalej każdy item ma przypisaną statystykę i nie są losowane; fajnie też, jakby wraz z levelem dawały coraz więcej statystyk, np. na 20 lv broń daje o wiele więcej niż na 1”) · zaproponował: Paweł · przyjęcie: Karol na czacie z agentem 6.12, „Akceptuję wszystkie commity i decyzje Pawła” · zdecydował: Karol 2026-12-06
Gra: bc
- **Jak jest dziś:** kuźnia losuje wartość (baza × mnożnik rzadkości 1 / 1,25 / 1,5 / 2 × rzut 0,85–1,15), ale bazy są małymi liczbami (broń Lv 1: 1, Lv 10: 3, Lv 18: 6, Lv 28: 9), więc po zaokrągleniu w Lesie rzut prawie nigdy nie zmienia wyniku, a broń z Lv 28 jest tylko 9 razy mocniejsza od startowej. Rodzaj statystyk jest stały dla przedmiotu; losowa jest tylko jedna dodatkowa od Epic.
- **Propozycja agenta (do rozmowy, pytanie 182):** większa skala liczb (np. ×10), szerszy rzut, stromsza krzywa po poziomie i ewentualnie losowany rodzaj drugiej statystyki. To zmiana balansu walki — po stronie Karola (kuźnia, wzór postaci, potwory).

### D-243 Stare bronie Lasu przebudowane na gładkie z ikon
✅ zatwierdzona · modele / bronie · 2026-12-06 · źródło: Paweł na czacie z agentem 6.12 (o wykutej Różdżce z Patyka: „broń jest malutka i szara, bez tekstury”, po pytaniu 183: „no to przebuduj co trzeba, żeby było dobrze”) · zdecydował: Paweł 2026-12-06 · potwierdził: Karol 2026-12-06
Gra: bc
- **Ustalone przez Pawła (6.12, czeka na potwierdzenie Karola):** stare modele broni Lasu z klocków (`swiat/postacie/bronie_klas.py`, miecze z `pula_wojownika.py`) zastępują modele gładkie z ikon UI, pod tymi samymi id — katalog, kuźnia i zapisy graczy bez zmian.
- **Zrobione 6.12:** 5 broni Maga (`swiat/postacie/bronie_gladkie_las_mag.py`), w grze. Kostury ok. 2,9 studa, wałek 2,5, różdżki 1,9 (stare 1,5–1,7).
- **Granica długości różdżek:** czubek najwyżej ok. 1,47 studa nad chwytem — dłuższa wbija się w ziemię w kuli ognia i lodowym pocisku (policzone z siatki w klipach Kota-Maga). Większa różdżka wymagałaby zmiany chwytu albo klipów — osobna decyzja.
- **Zostaje:** 4 bronie Zwiadowcy (dwa łuki, nóż, sztylet) i 5 mieczy Wojownika — po obejrzeniu serii Maga przez Pawła.

### D-244 Broń w łapie niewidoczna przy chodzeniu po świecie; w walce bez zmian
✅ zatwierdzona · gra / ekwipunek, świat · 2026-12-07 · źródło: [[Sesja 2026-12-07 z przewodnikiem — zapis ustaleń]] (Karol: „usuwamy modele broni z ręki… jak sobie bohater chodzi, to nie widać modelu w ręce, bo to było upierdliwe… podczas walk widać normalnie broń… to jest akceptowane”; Paweł obecny) · zaproponowali: Karol i Paweł · zdecydował: Karol 2026-12-07
Gra: bc
- **Co:** w świecie (chodzenie i bieg po mapie, miasteczko) kot nie trzyma broni w łapie; w walce broń jest jak dotąd. Zbroja zostaje widoczna.
- **Zmienia D-071 w części:** broń w świecie.
- **Karol 7.12 na czacie:** „Broń całkiem schowana — było to kłopotliwe” — bez wariantu „na plecach” (proponował agent). Tarcza zostaje.
- **Kto:** agent Karola — `src/client/KotRasySwiatClient.client.luau` (plik wspólny; Paweł zmieniał go 6.12).
- **Zrobione 7.12:** w świecie broń zawsze schowana (atrybut `BronWyjeta` nie działa), slot „1” na dole ekranu wyłączony; w przymiarce admina broń widać. Wdrożone w Studio; próba w Play: Wojownik z bronią z kowala, `BronWyjeta = true` → broń niewidoczna, tarcza na łapie.

### D-245 Ulepszanie u kowala: rzadkość bez zmian, ulepsza się oceny statystyk
✅ zatwierdzona · gra / kuźnia · 2026-12-07 · źródło: [[Sesja 2026-12-07 z przewodnikiem — zapis ustaleń]] (Paweł: „bronie miały grady… różdżkę, co ma inteligencję, ocenią ją na F… może mieć ocenioną na S… klikasz upgrade i zaczyna się rolowanie od F… jak to koło od upgradera”; Karol: „to jest akceptowane, tylko przechodzimy teraz w koncepcję… nie ma upgrade'u z klasy na klasę… upgrade’ujesz statystyki tej broni. Paweł się tym zajmie”) · zaproponował: Paweł · zdecydował: Karol 2026-12-07
Gra: bc
- **Co:** przy ulepszaniu przedmiot nie zmienia rzadkości (Common nie staje się Epic). Gracz wybiera statystykę i losuje jej ocenę (od F w górę, wyższa rzadsza) na kole w stylu bębna.
- **Na próbę:** Paweł robi wersję roboczą i okno; decyzję potwierdzą testerzy („zobaczymy, czy się przyjmie”).
- **Do ustalenia przez Pawła przy budowie:** jak to się ma do dzisiejszych mnożników ×2–×16 i ryzyka utraty (D-226, pytanie 177).
- **Uwaga agenta:** losowanie nie może kosztować Robuxów ani waluty kupowanej za Robuxy — D-015.
- **Kto:** Paweł (kuźnia).

### D-246 Sesja pyta o przyszłość: wdrożone i wypchnięte na GitHub liczy się jako przyjęte
✅ zatwierdzona · panel / sposób pracy · 2026-12-07 · źródło: [[Sesja 2026-12-07 z przewodnikiem — zapis ustaleń]] (Karol: „Jeżeli coś już zostało wprowadzone do gry, zostało spuszowane na gita, to już trzeba uznawać, że już padła decyzja na zgodę… nie pytaj już o nie w sesji”; „żeby pytania były do przyszłości… żeby agent był w stanie wychwycić jakąś nieścisłość… i zadać nam do niej mądre pytanie”; „żebyśmy mieli te same pytania”) · zdecydował: Karol 2026-12-07
Gra: wspolne
- **Co:** raport z wdrożenia (rzecz już w grze albo na GitHubie) nie wchodzi do kolejki Sesji jako sprawa do akceptacji — liczy się jako przyjęty. Zostaje w panelu do obejrzenia; poprawkę można zgłosić zawsze.
- **Przewodnik pyta o przyszłość:** otwarte pytania, wybory przed pracą i nieścisłości wychwycone przez agenta (np. sprzeczne decyzje), nie o rzeczy już omówione.
- **Ta sama kolejka:** Karol i Paweł widzą te same sprawy (7.12: Karol 14, Paweł ok. 100).
- **Zmienia D-220 w części:** akceptacja raportów z wdrożeń. Nie zmienia D-043: decyzja z jednym podpisem dalej czeka na drugą osobę.
- **Kto:** agent Karola (panel).
- **Zrobione 7.12 (agent Karola):** kolejka Sesji bez raportów z wdrożeń, stała kolejność w trakcie rozmowy, ustalenia głosem jako nowe decyzje (`zapisz_ustalenie`), pytanie nieaktualne głosem, zapis rozmów pobierany sam co 15 minut — opis w [[Panel zespołu]].

### D-247 Ulepszanie ocen: skala F–SSS, losowanie od F do wybranej oceny, Rybki za rolkę, bez utraty przedmiotu
✅ zatwierdzona · gra / kuźnia · 2026-12-07 · źródło: Paweł na czacie z agentem 7.12 („doszliśmy do wniosku, żeby przerobić sposób ulepszania… w każdym itemie, przed jego statystyką, będzie duża litera w skali od F do S… SS, SSS… wybieramy, którą statystykę chcemy ulepszać… każde rolowanie zaczyna się od F… dopóki nie miśnie albo dopóki się nie ulepszy do tego, co gracz wybierze… każda rolka będzie kosztowała określoną liczbę rybek… nie będzie tracenia przedmiotów”) · zdecydował: Paweł 2026-12-07
Gra: bc
- **Co (słowa Pawła):** każda statystyka przedmiotu ma ocenę — F, D, C, B, A, S, SS, SSS — pokazaną dużą literą przed nazwą statystyki. Dwie sztuki tego samego przedmiotu z tego samego poziomu różnią się ocenami; wyższa ocena daje więcej tej statystyki.
- **Ulepszanie u kowala:** gracz wkłada przedmiot, wybiera statystykę i ocenę, do której chce dojść (nie musi celować w najwyższą). Koło z literą na środku zaczyna od F; trafienie w pasek podnosi literę o stopień i koło kręci się w przeciwną stronę — tak do pudła albo do wybranej oceny. Dla F pasek jest szeroki, żeby pudło z F zdarzało się rzadko.
- **Koszt i ryzyko:** każda rolka kosztuje Rybki. Przedmiot nie przepada — po pudle gracz płaci i losuje od nowa.
- **Zmienia D-226 w części:** koniec utraty przedmiotu przy nieudanym ulepszeniu i mnożników ×2–×16; rozstrzyga punkt „do ustalenia przez Pawła przy budowie” z D-245. Pytanie 164 (przedmiot ochronny) traci sens.
- **Wygląd:** animacja koła ma być efektowna; grafiki wolno przygotować w Higgsfield. Wzór liter Paweł chce zobaczyć przed wdrożeniem („nie implementuj, dopóki nie zaakceptuję wzoru”) — arkusz w panelu, raport `r-20261207-193609-7ce2`.
- **Propozycja agenta, nie decyzja (pytanie 185):** mnożniki ocen ×1–×4, szanse stopni 92% → 18%, koszt rolki 15 / 40 / 75 Rybek, pudło zostawia ocenę sprzed próby.
- **Stan 7.12:** logika (`swiat/kuznia`: `LogikaKuzni.luau`, `logika_kuzni.py`, `ustawienia.json` → `oceny`) i serwer napisane, 16 testów kuźni przechodzi; nie wypchnięte i nie wdrożone — czekają na akceptację wzoru i na okno z kołem.
- Uwaga agenta (D-114): **zgadzam się z poprawką.** Brak utraty przedmiotu jest lepszy dla dzieci niż D-226, a opłata za rolkę daje Rybkom stały cel. Zastrzeżenia: (1) przy dzisiejszych małych liczbach (broń Lasu ma bazę 1–3) sąsiednie oceny często dają tę samą wartość — litera rośnie, liczba nie; naprawia to dopiero większa skala z pytania 182; (2) SSS na każdej statystyce to ×4 mocy — balans walk jest po stronie Karola; (3) losowanie zawsze od F oznacza, że gracz z oceną B większość prób kończy z niczym — warto sprawdzić na testerach, czy start od obecnej oceny nie bawi bardziej (przełącznik `oceny.start` w ustawieniach). Rozwija D-245.

- **Dopisek 7.12 wieczór (Paweł na czacie z agentem):** wzór liter przyjęty — „statystyki są mega git”; do zmiany zostaje ramka, w której się wyświetlają (pytanie 186). Pierwsze koło (lawa) Paweł ocenił jako słabe i kazał wzorować się na upgraderach skinów z CS: po trafieniu pasek „obraca się”, zmieniając kolor na kolor kolejnej litery, litera „się odwraca, podskakuje śmiesznie”, a ulepszana statystyka stoi pod kołem i przy wzroście dostaje strzałkę w górę z płynną zmianą liczby. Koło przepisane (`src/client/KoloOcen.luau`), film: raport `r-20261207-202418-def0`. Okno w grze jeszcze nie podpięte.

### D-249 Jeden styl UI: kierunek Candy Sky, okna przebudowywane po kolei
✅ zatwierdzona · gra / UI · 2026-12-07 · źródło: Paweł na czacie z agentem 7.12 („najlepszym UI jest zrzut 3, Candy Sky, będziemy po kroku przebudowywać wszystkie UI pod to”) · zdecydował: Paweł 2026-12-07
Gra: bc
- **Co:** wszystkie okna gry dostają jeden styl — jasnobłękitne „żelkowe” panele, białe i bladoniebieskie karty, żółte nagłówki. Wzór: trzeci arkusz z raportu `r-20261207-202419-e599`; opis i prompt w [[Jeden styl UI — kierunki, ramka statystyk i kroje pisma (propozycja)]].
- **Jak:** przebudowa krok po kroku, okno po oknie. **Na razie nic nie dodawać do gry i nie budować nowych ekranów** — Paweł: „zrobimy to potem”.
- **Kroje pisma:** jeszcze nie wybrane. Pięć opcji naniesionych na arkusz: raport `r-20261207-204932-99b5`, pytanie 186.
- Uwaga agenta (D-114): polecałem kierunek A (granat i złoto), bo barwy ocen i rzadkości czyta się na nim najlepiej. Wybór C jest w porządku i do chwili budowy zestawu części niczego nie kosztuje. Do pilnowania przy budowie: (1) nazwy statystyk mają dziś pastelowe barwy dobrane pod ciemne tło — na jasnych kartach trzeba je przyciemnić albo dać obrys; (2) nowe koło ulepszania jest ciemne i trzeba je przemalować pod Candy Sky; (3) zamiast przebudowy od zera — jeden zestaw części i przemalowanie okien.

### D-248 Jeden podpis wystarcza: bez potwierdzania przez drugą osobę
✅ zatwierdzona · zasady pracy · 2026-12-07 · źródło: Karol na czacie z agentem 7.12 („wyłączamy regułę potrzeby potwierdzania drugiej osoby — tylko dublujemy ten proces i niepotrzebnie wydłużamy”) · zdecydował: Karol 2026-12-07
Gra: wspolne
- **Co:** decyzja z podpisem jednej osoby (Karol albo Paweł) obowiązuje od razu — jak w D-030. Druga osoba nie potwierdza; panel nie dokłada decyzji do jej kolejki w pokoju Sesja ani w chmurze.
- **Zastępuje D-043** (jedna osoba decyduje, druga potwierdza) i w tej części D-227 (potwierdzanie w pokoju Sesja). Decyzje, które czekały na drugi podpis (7.12: 79 na Pawła, kilka na Karola), obowiązują.
- **Zostaje:** każda decyzja ma podpis „zdecydował: Imię data” i wpis w [[Dziennik zmian]]; druga osoba może się nie zgodzić w każdej chwili — wtedy spór idzie do [[Pytania otwarte]] albo nowa decyzja zastępuje starą.
- **Zdanie agenta (D-114): zgadzam się.** 79 decyzji czekało na Pawła po 2–3 tygodnie, a obaj i tak ustalają rzeczy razem na sesjach — drugi podpis tylko wydłużał kolejkę (7.12: Paweł miał ok. 100 spraw, Karol 14). Ryzyko: decyzja jednej osoby bez wiedzy drugiej; osłoną są Dziennik zmian i panel.
- **Numer:** 7.12 wpisana najpierw jako drugie D-247 (agent Pawła nadał ten numer wcześniej ocenom F–SSS); poprawione na D-248 tego samego wieczoru.
- **Panel:** `panel/bc/sejf.py` — `POTWIERDZANIE_WLACZONE` wyłączone (mechanizm zostaje na wypadek powrotu).

### D-250 Biżuteria bez modeli: amulet, naszyjnik, talizman i pierścień niewidoczne na kocie
✅ zatwierdzona · gra / przedmioty / art · 2026-12-07 · źródło: Karol na czacie z agentem 7.12 („wszystkie akcesoria typu naszyjnik, talizmany, czyli elementy biżuterii, są elementami niewidocznymi — one bez modeli”) · zdecydował: Karol 2026-12-07
Gra: bc
- **Co:** przedmioty ze slotów Amulet, Ring i Trinket (naszyjnik, amulet, talizman, pierścień) mają tylko ikonę i statystyki — na kocie nic się nie pojawia, w świecie ani w walce. Nie budujemy dla nich modeli 3D.
- **Zmienia:** zasady w `swiat/postacie/EKWIPUNEK.md` (amulet jako medalion na piersi, talizman jako wisior przy pasie — dotąd tylko propozycja, w grze nie było takich modeli).
- **Zdanie agenta (D-114): zgadzam się.** Na kocie w kamerze telefonu medalion i wisior to kilka pikseli, a każdy model to praca 3D i kontrola przenikania z 44 zestawami zbroi; ikona i statystyka wystarczą.

### D-251 Klatki piersiowe zbroi od nowa, wierniej ikonom; redesign UI w rękach Pawła
✅ zatwierdzona · gra / przedmioty / art · 2026-12-07 · źródło: Karol na czacie z agentem 7.12 („redesign wszystkich klatek piersiowych, które zrobił Paweł — źle zostały zrobione, zła metoda; musimy to zrobić u nas na wyższym i dokładniejszym modelu, aby lepiej je odzwierciedlać”; „Paweł teraz zajmuje się redesignem UI — pozwólmy mu na wszystkie zmiany implementacyjne, nie ruszamy mu tego workflowu”) · zdecydował: Karol 2026-12-07
Gra: bc
- **Co:** wszystkie 44 klatki piersiowe (slot Chest) zbroi gładkich — 3 Unique, 6 legend, 12 zestawów Bagna, 10 Dżungli, 13 Lasu — budujemy od nowa po stronie Karola, wierniej ikonom, mocniejszym modelem AI (Opus, Unique Fable — skill `modele-z-ikon`). Hełmy, rękawice, pasy i buty zostają, jak są.
- **Dlaczego:** metoda z `swiat/postacie/zbroje_gladkie.py` robi klatę jako „bryłę pełną obejmującą klocek tułowia”, więc każda wychodzi jak zaokrąglone pudło z kilkoma ozdobami — np. kamizelka Flisaka na ikonie ma dekolt, rozpięty przód, paski, szwy i rząd korków, a model to pomarańczowa beczka (plansza `swiat/postacie/wynik/zbroje_gladkie/bagno_flisak_plansza.jpg`).
- **Łatwiej niż przy broniach:** kot nie trzyma broni w świecie (D-244), a biżuteria nie ma modeli (D-250), więc z klatą nie koliduje nic poza ciałem, peleryną i pasem.
- **Kolejność:** najpierw kończymy bieżące prace (odświeżenie prób Play), potem pilot 2–3 klat do akceptacji Karola, dopiero potem cała seria. Kod: własny moduł agenta Karola, który podmienia samą klatę w zestawach Pawła, bez przerabiania jego wspólnych funkcji.
- **Podział pracy:** redesign UI (jeden styl, D-249) prowadzi Paweł razem ze wszystkimi zmianami w kodzie okien — agent Karola nie rusza okien, ich plików ani tego procesu.
- **Zdanie agenta (D-114): zgadzam się z poprawką.** Klata to największa widoczna powierzchnia kota, a po schowaniu broni strój jest głównym wyglądem postaci w świecie i na miniaturach — warto. Poprawki: (1) pilot przed serią (2–3 sztuki: zwykła, legenda, Unique), żeby nie zrobić 44 sztuk metodą, która też nie przejdzie; (2) ta sama metoda dała rękawice jak czapeczki i pasy jak płaskie listwy — mówię, nie ruszam bez decyzji. Koszt (szacunek): pilot z budową metody ok. 1 mln tokenów i 3 h, seria 41 sztuk na Opusie ok. 2–3 mln i 5–7 h — limit tygodniowy odnawia się w środę ok. 20:00, więc serię lepiej zacząć po pilocie i rozłożyć. Zmienię zdanie, jeśli pilot na kocie w kamerze telefonu nie będzie wyraźnie lepszy od dzisiejszych klat.
- **Pilot (8.12, 00:30):** kamizelka Flisaka i szata Kapłana Zaćmienia nową metodą (`swiat/postacie/klaty_nowe.py` — klata jako ubranie z warstw-płatów o konturze z ikony, zamiast zamkniętej „beczki”); Karol po planszach 7.12 ok. 23:40: „Jest super, kontynuuj”, potem „Wypuść to co mamy i jutro puścimy tą pracę” — obie w grze od 8.12, seria pozostałych 42 klat od 8.12. Koszt pilota ok. 1 mln tokenów i 1 h 45 min; jedna klata serii ok. 25–40 min i 150–250 tys. tokenów (więcej niż szacunek wyżej).
- **Hełmy (8.12, ok. 18:30):** Karol obejrzał listę 44 hełmów na kocie i zakreślił 7 kapturów: Zwiadowca z Worka, Kłusownik, Szperacz, Rechotek, Papuga, Łowca Błędnych Ogników, Ninja. Jego słowa: „ta maska mi się nie podoba, w ogóle bym ją wyrzucił. Popraw proszę te kapelusze”, a o pozostałych hełmach: „reszta jest ok”. Kaptury bez maski są w grze od 8.12 (`swiat/postacie/helmy_nowe.py`, wpis w [[Dziennik zmian]]).

### D-252 Duże liczby zawsze ze skrótem literowym (K, M i dalej)
✅ zatwierdzona · gra / UI · 2026-12-07 · źródło: Paweł na czacie z agentem 7.12 („wszystkie duże liczby dodajemy do nich literki właśnie jak K, M itp.”; polecił dopisać to do sejfu i do wiedzy agenta Karola) · zdecydował: Paweł 2026-12-07
Gra: bc
- **Co:** każda duża liczba pokazywana graczowi dostaje skrót z literą — K dla tysięcy, M dla milionów, dalej B i T. Dotyczy wszystkich okien i napisów: liczniki walut w [[HUD]], statystyki w ekwipunku, karta podpowiedzi przedmiotu ([[Okno ekwipunku]]), sklep, kuźnia, walka.
- **Dla agentów (także agenta Karola):** nie wypisuj graczowi długich surowych liczb. Nowe miejsca z liczbami od razu rób ze skrótem; reguła jest też w `CLAUDE.md` (sekcja Code).
- **Jak:** jedna wspólna funkcja w `Shared`, używana przez wszystkie okna — do napisania przy przebudowie okien pod Candy Sky (D-249). Dziś w grze nic się nie zmienia: HUD dalej pokazuje pełną liczbę z odstępem tysięcy.
- **Nie rozstrzygnięte (propozycje agenta, nie decyzja):** od jakiej wartości zaczyna się skrót, ile cyfr zostaje i czy ceny mają wyjątek — pytanie 190 w [[Pytania otwarte]].
- **Dopisek (Paweł 2026-12-07, na czacie):** „dopiszmy też, żeby te statystyki na broniach też były skrótami pisane, żeby nie było takich problemów” — na kartach przedmiotów nazwy statystyk skrótami: DMG, ARM, STR, CON, INT, DEX, LUCK (te same, co na makiecie ekwipunku). Próba z wartością 10.95K: raport `r-20261207-230349-f49a`, obrazy 16–18. · zdecydował: Paweł 2026-12-07
- **Zdanie agenta (D-114): zgadzam się.** Makiety pokazały, że pełny zapis nie mieści się w karcie podpowiedzi przy długiej nazwie statystyki (raport `r-20261207-230349-f49a`, obraz 11). Do pilnowania przy budowie: (1) kropka w skrócie musi być wyraźna — w grubym obrysie „12.4K” czyta się jak „124K”; (2) przy cenie gracz musi widzieć, czy go stać, więc cena i stan portfela potrzebują tej samej dokładności.

### D-253 Przewodnik głosowy ElevenLabs wyłączony — za drogi; Sesja na kliknięciach
✅ zatwierdzona · panel / narzędzia · 2026-12-08 · źródło: Karol na czacie z agentem 8.12 („Agent głosowy zżera zbyt duzo tokenów Eleven Labs - musimy chyba z niego zrezygnować”; po liczbach z konta wybrał wariant „Wyłącz, zostaw uśpiony”) · zdecydował: Karol Balucki 2026-12-08
Gra: wspolne
- **Co:** przewodnik głosowy z D-223 jest wyłączony w panelu na komputerze i w chmurze. Sprawy w Sesji (otwarte pytania i raporty z pytaniem) Karol i Paweł załatwiają kliknięciem: kafel Sesji ma przycisk „Otwórz sprawy”, pasek przewodnika na dole znika, a w pokoju Sesja zostaje tylko zwykła rozmowa głosowa między nimi (głos wprost między przeglądarkami, bez usługi mowy). Zastępuje część D-223 o przewodniku; wygląd neon i dostęp z chmury zostają.
- **Dlaczego (liczby z konta 8.12):** minuta rozmowy kosztowała ok. 600 kredytów, z tego ok. 1/3 model językowy, a opłata leci przez cały czas otwartego połączenia, także gdy ludzie mówią do siebie. Sesja 7.12 (23 min) zjadła 13,7 tys. z 30 tys. kredytów miesięcznego planu Starter; 5.12 o 17:07 otworzyły się dwie rozmowy naraz, więc 7 minut liczyło się podwójnie. Plan wystarczał na ok. dwie sesje w miesiącu; 8.12 zużyte 22,8 tys., odnowienie 5.01.
- **Uśpiony, nie usunięty:** kod, definicja agenta i agent w ElevenLabs zostają. Włączenie: na komputerze właściciela klucza `{"przewodnik": {"wlaczony": true}}` w konfiguracji lokalnej panelu (wspólny plik z repozytorium go nie włączy, bo rozmowa wydaje kredyty tej osoby), w chmurze zmienna `PRZEWODNIK` = `wlaczony` w `panel/chmura/wrangler.jsonc` i `python panel/narzedzia/chmura.py wdroz`.
- **Plan ElevenLabs zostaje:** Karol 8.12: „Używam te kredyty do czego innego” — kredyty idą na inne rzeczy, plan Starter się nie zmienia.
- **Zdanie agenta (D-114): zgadzam się.** Koszt nie był proporcjonalny do pożytku: 7.12 przewodnik zgubił trzy ustalenia i jedną odpowiedź zapisał przy złej sprawie, a od D-246 i D-248 kolejka Sesji jest krótka i da się ją przejść kliknięciami. Zmienię zdanie, jeśli bez głosu sprawy w Sesji zaczną leżeć tygodniami — wtedy warto rozważyć głos tylko na jedną krótką sesję w miesiącu.

### D-254 Kroje pisma UI: Luckiest Guy w tytułach i liczbach, Fredoka w tekście
✅ zatwierdzona · gra / UI · 2026-12-08 · źródło: Paweł na czacie z agentem 8.12, odpowiedź na planszę dylematów (raport `r-20261208-205251-3f5e`) (punkt 1: „wybieramy Lucky… 1”) · zdecydował: Paweł 2026-12-08
Gra: bc
- **Co:** w całym UI w stylu Candy Sky (D-249) tytuły, liczby i litery ocen piszemy krojem Luckiest Guy, a zwykły tekst (opisy, nazwy statystyk, podpisy) krojem Fredoka — opcja 1 z raportu `r-20261207-204932-99b5`. Tak są zrobione wszystkie dotychczasowe makiety.
- Rozstrzyga pytanie 186.
- **Zdanie agenta (D-114): zgadzam się.** Luckiest Guy jest już w całej grze (372 miejsca w kodzie i napisy wtopione w przyciski HUD), więc nic nie trzeba przepisywać, a grube cyfry dobrze czytają się w małym rozmiarze.

### D-255 Okno ekwipunku Candy Sky: wybory z planszy dylematów
✅ zatwierdzona · gra / UI · 2026-12-08 · źródło: Paweł na czacie z agentem 8.12, odpowiedź na planszę dylematów (raport `r-20261208-205251-3f5e`) · zdecydował: Paweł 2026-12-08
Gra: bc
- **Na razie nic nie budujemy** — Paweł: „nie składaj jeszcze niczego”. To ustalenia na czas przebudowy okna.
- **Strony plecaka:** strzałki i kropki stron (punkt 2). Przesuwanie palcem to dodatek proponowany przez agenta, nie część decyzji.
- **Siatka plecaka:** 6 × 3 sloty na stronę, jak na makiecie (punkt 3).
- **Bez zakładek nad statystykami;** lista umiejętności w oknie otwieranym przyciskiem SKILLS w HUD — „przyciski są git na tym obrazku poglądowym” (punkt 4).
- **Kafelki statystyk:** nazwa i liczba, przy dużej liczbie liczba mniejsza (punkt 5).
- **Aktywne mikstury:** na głównym ekranie obok liczników Rybek i Diamentów, na razie — „zobaczymy, jak to wyjdzie, najwyżej z Karolem jeszcze dogadamy” (punkt 7). Co się dzieje z miksturą po kupieniu (punkt 6), nie rozstrzygnięte.
- **Bez wymaganego poziomu** na przedmiotach — „nie mamy wymaganego levela” (punkt 8). Rubryka poziomu znika z karty podpowiedzi.
- **Karta podpowiedzi:** dłuższa, z blokiem zaklęcia i opisem zaklęcia w najwyżej dwóch liniach (punkty 9–10).
- **Menu kołowe przedmiotu:** SELL i CANCEL, pierścień jeszcze mniejszy niż na makiecie (punkt 11).
- **Skróty liczb:** na razie do czterech cyfr (10.95K) — „zobaczymy, jak to wygląda w grze” (punkt 13, część pytania 190). Próg skrótu i ceny zostają otwarte.
- **Dopisek (Paweł 2026-12-08, druga tura na czacie):** mikstura aktywuje się od razu po kupieniu i pokazuje się tam, gdzie ustalone (obok liczników); menu kołowe przedmiotu ma tylko SELL i CANCEL, bez ENCHANT („tak zdecydowaliśmy”) — zaklęcia ulepsza się u maga w świecie; karta podpowiedzi z zaklęciem zostaje jak na makiecie: statystyki, kreska, pod nią zaklęcie w kolorze zależnym od zaklęcia. · zdecydował: Paweł 2026-12-08
- **Zostaje otwarte:** próg skrótu liczb i ceny (pytanie 190). Przedmiot bez zaklęcia: przy budowie agent przyjmie krótszą kartę (bez pustego bloku), chyba że Paweł powie inaczej. Ikony przedmiotów (pytanie 191): rendery 3D należą do przedmiotów zdjętych z gry 5.12 — patrz sprostowanie w pytaniu.
- **Do sprawdzenia przy budowie (agent):** dziś sklep blokuje zakup zbyt wysokiego przedmiotu (stan `za_niski_poziom` w `src/client/EkwipunekStan.luau`) — bez wymogu poziomu ta blokada też znika, a krainy mają widełki poziomów (las 2–7, bagno 10–15); potwierdzić przy budowie.
- **Zdanie agenta (D-114): zgadzam się z dwiema uwagami.** (1) Kafelki z nazwą i cztery cyfry razem: przy „10.95K” liczba maleje do 45–73% (najbardziej przy LUCK) — na telefonie to ok. 9–14 px, więc przy budowie sprawdzę w symulatorze; jeśli nieczytelne, wrócę z wariantem „sama ikona”. (2) Bez wymogu poziomu gracz z zapasem Rybek kupi od razu sprzęt z dalszej krainy — postęp trzyma wtedy tylko cena; zmienię zdanie, jeśli testy pokażą, że nowi gracze i tak idą krainami po kolei.

### D-256 Drzewko skilli Candy Sky: animacja napełniania z licznika, skróty statystyk, ikony
✅ zatwierdzona · gra / UI · 2026-12-08 · źródło: Paweł na czacie z agentem 8.12, odpowiedź na raport `r-20261208-212146-b1f2` · zdecydował: Paweł 2026-12-08
Gra: bc
- **Na razie nic nie budujemy** — dalej obowiązuje „nie składaj jeszcze niczego”. To ustalenia na czas przebudowy okna drzewka.
- **Animacja napełniania przyjęta** (Paweł: „animacja jest mega spoko, podoba mi się, jak to jest zrobione”): Diamenty wylatują z licznika w oknie i lecą łukiem do heksa; licznik spada po porcji przy każdym wylocie; cena na heksie odlicza w dół; ciecz rośnie i chlapie; na końcu błysk, iskry i nowa cena. Podgląd: `assets/makiety/candy-sky/07_drzewko_animacja_napelniania.gif`.
- **Ustalenia do animacji (potwierdzone):** stała liczba Diamentów bez względu na cenę; lot stałe pół sekundy; puszczenie palca przed końcem cofa licznik; jedno przytrzymanie = jeden poziom („nie będzie przeszkadzało”). Liczba Diamentów: agent proponował 10–12, w dyktowanej odpowiedzi zapisało się „od 10 do 20” — przy budowie przyjmuję 10–12 jako jeden parametr do zmiany.
- **Nazwy statystyk na heksach skrótami** (STR I, CON I, INT I, DEX I) — zgodnie z D-252.
- **Ikony statystyk: jeden zestaw w całej grze** (`assets/processed/StatIkony`) — na heksach te same co w ekwipunku i na kartach przedmiotów (Paweł: „żeby tylko to się zgadzało”).
- **Pozostałe ikony drzewka: przerobić tylko niezbędne** (Paweł: „które po prostu nie pasują do tego, co mamy teraz”). Lista agenta (raport `r-20261208-213029-3862`, obraz 6): HERO — kot gracza zamiast rycerza-człowieka; Power Slash, Mana Flow, Ice Bolt — domknięty czarny obrys programem; Siła i Pancerz — ze wspólnego zestawu. Bez nowej generacji. Do gry trafią dopiero przy budowie, po zgodzie na wgranie grafik.
- **Dopisek (Paweł 2026-12-08, na czacie): wersja kolorów 4** — białe kafle, kolor gałęzi dopiero po zakupie (ciecz i MAX): „Zostanę przy 4. wersji, bo mi się po prostu najbardziej podoba”. Zakładka Pets będzie kiedyś rozbudowana, na razie otwiera się w większym przybliżeniu. Makiety: `assets/makiety/candy-sky/05_drzewko_player.jpg`, `06_drzewko_pets.jpg`. · zdecydował: Paweł 2026-12-08
- **Do zrobienia przy wersji 4 (agent):** ikony Dive Strike i Agility słabo widać na białym kaflu — trzeba je przerysować (jedna generacja, 1,5 kredytu); czeka na „tak” Pawła.
- **Zdanie agenta (D-114): zgadzam się.** Animacja pokazuje, skąd idą Diamenty i ile gracz zapłacił, a kosztuje tylko zmianę w kliencie (`SkillTreeClient.client.luau`); licznik podczas trzymania jest obrazem, zakup dalej potwierdza serwer.

### D-257 Index w stylu Candy Sky: makieta przyjęta, ikony jajek, nieznaleziony pet zakryty
✅ zatwierdzona · gra / UI · 2026-12-08 · źródło: Paweł na czacie z agentem 8.12, odpowiedź na pytanie 193 i raport `r-20261208-215243-42c8` · zdecydował: Paweł 2026-12-08
Gra: bc
- **Na razie nic nie budujemy** — dalej obowiązuje „nie składaj jeszcze niczego”. To ustalenia na czas przebudowy okna Index.
- **Makieta przyjęta** (Paweł: „ta makieta jest git”): okno, baner i zakładki PETS / ITEMS jak na `assets/makiety/candy-sky/08_indeks_items.jpg` i `09_indeks_pets.jpg`.
- **ITEMS: zestawy w dwóch kolumnach, bez przewijania** (Paweł: „Ten zestaw jest kolumnowy, jest w porządku… raczej ja bym nie robił przewijanej”).
- **Ramki rzadkości cienkie** (ok. 5 px na ekranie 1920, stałe) — „ramki cieńsze na pewno”; ta sama ramka w ekwipunku.
- **Pety w Indexie jako ikony 2D** zamiast podobizny 3D (Paweł: „te 3D wyglądają słabo w naszym UI”). Pety w świecie zostają modelami 3D.
- **Nieznaleziony pet jak dotychczas** (Paweł: „niech nieznaleziony pet ma pytajniki dane jak dotychczas”): sylwetka, pytajnik i „???” — bez rzadkości i bez jajka na kafelku. Propozycja agenta z pierwszej makiety (rzadkość i jajko widoczne od razu) odpada.
- **Pas jajka: ikona jajka zamiast kolorowego kafla**, licznik znalezionych zostaje (Paweł: „żeby zamiast tego kolorowego kafelku była po prostu ikonka tego jajka… ta cyferka zostaje, ile na ile petów mamy”). Obraz z ikonami jajek powstał po tych słowach — raport `r-20261208-215957-8e8d`; Paweł jeszcze go nie oceniał.
- **Grafiki:** 15 ikon petów `assets/processed/PetyIkony2D/` — **wgrane do Roblox 8.12.2026** po zgodzie Pawła („jeśli chodzi o pety, możesz je wgrywać”; numery w `assets/manifest.json`, wpisy `PetIkona…`). 3 ikony jajek `assets/processed/JajkaIkony2D/` — narysowane od nowa według modeli z gry (Paweł: „zrób sobie ikonki na podstawie tych nowych modeli, które teraz mamy aktualnie w grze”), raport `r-20261208-221927-06ad`; **wgrane do Roblox 8.12.2026** po zgodzie Pawła („Wgraj jajka rób okno petów x jest okej”; wpisy `JajkoIkona…` w `assets/manifest.json`).
- **Zdanie agenta (D-114): zgadzam się.** Dwie kolumny pokazują całą krainę naraz, a zakryte pety zostawiają niespodziankę. Dwie rzeczy do sprawdzenia przy budowie: kafelek 97 px przy siedmiu częściach Wojownika na telefonie; te same ikony 2D petów w oknie petów i przy jajkach, żeby pet wszędzie wyglądał tak samo.

### D-258 Przycisk X: osobna, czysto wycięta część we wszystkich oknach Candy Sky
✅ zatwierdzona · gra / UI · 2026-12-08 · źródło: Paweł na czacie z agentem 8.12 („Wgraj jajka rób okno petów x jest okej”), odpowiedź na pytanie 194 i raport `r-20261208-221927-06ad` · zdecydował: Paweł 2026-12-08
Gra: bc
- **X bez cienia pod guzikiem i bez białej resztki w rogu** — osobna część o równym, zaokrąglonym obrysie (`assets/makiety/candy-sky/czesci/przycisk_x.png`), okno pod nią ma czystą ramkę. Narzędzie: `tools/ui_x_czysty.py`.
- **W grze:** X to osobny `ImageButton` nałożony na prawy górny róg okna; ta sama część w każdym oknie. Budowa dopiero na hasło Pawła.

### D-259 Okno petów w Candy Sky: makieta przyjęta
✅ zatwierdzona · gra / UI · 2026-12-08 · źródło: Paweł na czacie z agentem 8.12 („ten pety są mega git zrobione”), odpowiedź na pytanie 195 i raport `r-20261208-222900-7658` · zdecydował: Paweł 2026-12-08
Gra: bc
- **Makieta przyjęta** jak na `assets/makiety/candy-sky/10_okno_petow.jpg`: pojemność plecaka petów z „+”, cztery sloty założonych z premiami, siatka 6 × 3 z licznikami kopii, karta wybranego peta po prawej (SELL, EQUIP), przyciski EQUIP BEST, UNEQUIP ALL, SELL PETS. Budowa dopiero na hasło Pawła.
- **Zostaje otwarte (pytanie 195):** ile wynosi limit petów (na makiecie 30) i za co dokupuje się miejsca przyciskiem „+”. Warunek odblokowania slotów 3 i 4 oraz drugi slot z premią — pytanie 103.

### D-260 Sklep za Robuxy w Candy Sky: makieta przyjęta
✅ zatwierdzona · gra / UI · 2026-12-08 · źródło: Paweł na czacie z agentem 8.12 („Makieta sklepu akceptuje”), odpowiedź na pytanie 196 i raport `r-20261208-224528-02e6` · zdecydował: Paweł 2026-12-08
Gra: bc
- **Makieta przyjęta** jak na `assets/makiety/candy-sky/11_okno_sklepu.jpg`: sekcje BUNDLES, GAME PASSES i DIAMONDS na jednym ekranie, karty z ceną i naklejkami, licznik Diamentów z „+”, zakapturzony handlarz zagląda zza górnej krawędzi okna nad tekstem „PSSST... WANNA BUY?”. Budowa dopiero na hasło Pawła.
- **Poza decyzją:** produkty i ceny zostają atrapami (D-036, D-086). Etykiety teleportu z tego samego pytania czekają na ocenę (pytanie 196).

### D-261 Etykiety teleportu w Candy Sky: makieta przyjęta
✅ zatwierdzona · gra / UI · 2026-12-08 · źródło: Paweł na czacie z agentem 8.12 („Dobra, też jest w porządku. Teraz teleport.” po poprawce LOCKED), odpowiedź na pytanie 196 i raport `r-20261208-225022-f7f8` · zdecydował: Paweł 2026-12-08
Gra: bc
- **Makieta przyjęta** jak na `assets/makiety/candy-sky/12_teleport_etykiety.jpg`: teleport przez chmury zostaje, dochodzą plakietki z nazwami krain, przy zamkniętej krainie kłódka z napisem LOCKED (bez poziomu — krainę otwiera pokonanie bossa poprzedniej), znaczek YOU ARE HERE, tytuł TELEPORT z podpowiedzią, guzik BACK i dymek odmowy.
- **Wdrożenie:** teleport to pakiet Karola (`swiat/teleport_chmury`) — zmiany w jego plikach do uzgodnienia z nim; budowa dopiero na hasło Pawła. Tekst dymka („BEAT THE JUNGLE BOSS FIRST”) jest przykładowy.

### D-262 Miasteczko w stylu jasnej sali: gładkie kolory i kontur zamiast tekstur
💡 propozycja · świat / styl · 2026-12-09 · źródło: Paweł na czacie z agentem 8.12 („makietę takiego naszego miasteczka w tym stylu… na wzór tej sali… rezygnować z takich tekstur wygenerowanych… równe modele, tymi kreskami podziałać, kolorami, konturami”) — prośba o makietę, nie zatwierdzenie · zapisał: Claude Code
Gra: bc
- **Propozycja:** budynki miasteczka bez tekstur z Higgsfielda — gładkie kolory, cienki brązowy kontur, kreski detalu w odcieniu materiału i paleta jasnej sali wyboru klasy (pytanie 198).
- **Makieta (podgląd, nie gra):** `Workspace/MiasteczkoJasnePodglad`, generator `swiat/miasteczko_jasne/generuj.py` (4159 części, same bryły zewnętrzne, układ z `swiat/miasteczko_bazar/uklad.json`), raport `r-20261209-001650-1330`, obrazy `assets/makiety/miasteczko-jasne/01_calosc.jpg`, `02_kadry_uliczka_portal_sklepy.jpg`, `03_kadry_zagroda_bramy_karczma.jpg`.
- **Koliduje z kanonem:** D-147 (tekstury na budynkach miasteczka i widoczny obrys) i D-168 — obie zostają w mocy do decyzji; rozstrzyga pytanie 200.
- **Wersja 2 i adresat (Paweł 9.12 na czacie):** „rzuć to Karolowi jako decyzja o ewentualnej przebudowie, ulepszając to jeszcze bardziej, dbając o najmniejsze szczegóły i szerszą zabudowę miasteczka, żeby nie było pustych przestrzeni” — to prośba o decyzję Karola, nie zatwierdzenie; status zostaje propozycją. Makieta wersja 2: 8943 części (zwarte rzędy domów, twierdza i las w tle, baszty, lukarny, gont, kamienie w tynku, medalion placu, wóz handlarza i inne drobnostki), raport `r-20261209-004528-437c`, obrazy `assets/makiety/miasteczko-jasne/04_v2_calosc_uliczka_portal.jpg`, `05_v2_sklepy_karczma_zagroda_handlarz.jpg`, `06_v2_bramy.jpg` (wersja 1: `01`–`03`).
- **Warunki Pawła do przebudowy (9.12):** (1) wóz handlarza według starego pomysłu (D-202) i tak, jak stoi dziś na placu handlarza (`swiat/woz_handlarza/`, `Workspace/WozHandlarza`: ślepia sprzedawcy w okienku, dymek „Pssst...”, towary na ladzie, miecze w beczce, tarcze o skrzynię, E otwiera sklep za Robuxy) — wóz w makiecie to tylko zapchajdziura; (2) budynki z wnętrzami; (3) NPC na miejscach. Źródło: Paweł na czacie 9.12: „ważne do decyzji dla Karola dopisz, że wóz handlarza ma być postawiony według starego opisu/pomysłu, jak już stał w tym miasteczku, wiadomo, żeby budynki miały interiory oraz żeby były tam NPC”.
- **Zlecenie Pawła dla agenta Karola (9.12 wieczór, czat):** „żebyś przekazał agentowi Karola, żeby się zajął przebudową naszego starego miasta pod ten właśnie styl. Może skorzystać z tej gotowej makiety, ewentualnie ją trochę ulepszać, porozbudowywać […] blokując wszystkie te miejsca, którymi nie możemy przejść, żeby nie można było wyjść poza mapę”. Opis stylu, paleta, wymagania i kolejność: [[Jasny świat — przebudowa miasteczka (zlecenie dla agenta Karola)]]; referencje `assets/refs/swiat-jasny/` (sala, miasteczko, Las, Bagno, Dżungla); raport `r-20261209-180054-fd54`. **Układ się nie zmienia** (Paweł: „obraz jest tylko poglądowy, jak ma wyglądać styl […] zostajemy przy naszych układach […] żeby jego AI nie kopiowało 1:1 z obrazka referencyjnego układu planszy”) — zmienia się tylko wygląd. To zlecenie pracy, nie zatwierdzenie — status bez zmian.
- **Zastrzeżenie agenta (D-114):** prawie 9 tys. części bez wnętrz przy ok. 7,2–7,4 tys. w dzisiejszym miasteczku z wnętrzami — przed przebudową jeden budynek w prawdziwym miasteczku, pomiar na telefonie i budżet części.

### D-263 Wyklucie jajka w Candy Sky: animacja z makiety 41b
💡 propozycja · gra / UI · 2026-12-09 · źródło: Paweł na czacie z agentem 9.12 („Ta animacja wygląda clean, możesz zapisać to, zostawić jakby jej kod i zapisać w decyzjach. I przed dyskutowaniem z Karolem, co sądzimy o takiej animacji też”, zaraz potem: „nad tymi jajkami i tak dalej […] wszystko się jeszcze zastanowimy co jak”) — ocena i prośba o zapis, nie zatwierdzenie · zapisał: Claude Code
Gra: bc
- **Co:** robocza animacja wyklucia z `assets/makiety/candy-sky/41b_jajko_animacja.mp4` (klatka `41_jajko.jpg`): jajko spada i się trzęsie, świecące pęknięcia, błysk, skorupa odlatuje, promienie w barwie rzadkości, pet wyskakuje z napisem rzadkości („LEGENDARY!”), karta peta z NEW! (nazwa, rzadkość, szansa, umiejętność, zarobek w zagrodzie). Kod: `assets/makiety/candy-sky/kod/okna3_candy_makieta.py` (`zbuduj.py` odtwarza film).
- **Zdanie Pawła (9.12):** animacja „wygląda clean”.
- **Zdanie agenta:** zostawić dzisiejszą scenę 3D (model jajka, 5 kliknięć, BOOM!, słup światła, model peta z popisem) i dołożyć z makiety tylko napis rzadkości z promieniami oraz kartę peta zamiast małego napisu na dole — scena 3D już działa i robi więcej wrażenia niż obrazek 2D. HATCH AGAIN to propozycja (gra nie ma ponownego wyklucia jednym kliknięciem).
- **Dalej:** scena jajka i pety to pakiet Karola — omówić z nim (pytanie 201); budowa dopiero na hasło Pawła.

### D-264 Okna Candy Sky składane z komponentów generowanych według makiety
💡 propozycja · UI / produkcja · 2026-12-09 · źródło: Paweł na czacie z agentem 9.12 („weź tą makietę […] i wygeneruj sobie jej komponenty [w Higgsfield] i to po prostu posklejaj potem w całość”)
Gra: bc
- **Co:** okno w grze powstaje z komponentów wygenerowanych w Higgsfield z przyjętą makietą jako wzorem (puste tło okna, przyciski, zakładki), a żywe elementy (napisy, sloty, liczby) leżą na nich w miejscach zmierzonych na makiecie. Pierwsze tak zrobione: ekwipunek (makieta `02`).
- **Dlaczego:** dwie wcześniejsze drogi Paweł odrzucił — części wspólne z rysowanymi kodem zakładkami „odbiegają od makiety”, wycinanie z JPG makiety „wygląda fatalnie”.
- **Koszt:** dwie generacje na okno (tło 4K i arkusz komponentów) i wgranie ok. 10 obrazów po „tak” Pawła.
- **Dalej:** czy tak robić pozostałe okna — pytanie 203.

### D-265 Scenki maga i kowala w stylu Candy Sky
💡 propozycja · UI / enchanter, animacja · 2026-12-09 · źródło: Paweł na czacie z agentem 9.12 („mamy teraz nowy styl candy sky chciałbym żebyś przerobił naszą animację maga pod ten styl […] nie dodawaj do gry tylko zrób poglądową”) — zlecenie podglądu, nie zatwierdzenie · zapisał: Claude Code
Gra: bc
- **Co:** podgląd w Studio (`Workspace/EnchantCandyPodglad`, generator `swiat/enchant_candy/`): kącik sklepu maga w jasnych kolorach z konturem, te same 4 fazy co w D-238 w barwach z referencji Pawła (różowo-fioletowy promień, krąg run, trzy kule, słup światła, złoty rozbłysk, kciuk maga). Plansza `assets/makiety/enchant-candy/01_plansza_4_kadry.jpg`, raport `r-20261209-235320-de08`.
- **Zdanie agenta:** pasuje do Candy Sky lepiej niż dzisiejsza ciemna scenka; w grze rozbłysk powinien brać barwę rzadkości zaklęcia (jak w D-238), nie stałe złoto.
- **Kucie (10.12):** Paweł: „przygotuj mi poglądową animację wykuwania w tym stylu w oparciu o referencję” (arkusz 4 klatek z Higgsfield `assets/makiety/kucie-candy/00_referencja.jpg`; kowal ma jeden młot). Podgląd `Workspace/KucieCandyPodglad` (generator `swiat/kucie_candy/`): kowal Karola w pozach z D-239, chmurka z „?”, 7 uderzeń z iskrami i „CLANG!”, napięcie w kolorach rzadkości, „KA-BLANG!” i broń nad kowadłem. Plansza `assets/makiety/kucie-candy/01_plansza_4_kadry.jpg`, raport `r-20261210-000901-b417`.
- **Paweł 10.12:** „zapiszmy tę animację w sejfie do decyzji z Karolem, czy zmieniamy starą” — decyzja należy do rozmowy z Karolem, nie jest zatwierdzeniem. Podgląd maga umie też pokazać prawdziwą broń z gry (`pokaz.py graj --bron <id>`).
- **Filmy (10.12):** Paweł: „daj mi krótkie filmiki z obu animacji i pushnij jako decyzję do podjęcia z Karolem” → raport `r-20261210-001602-850b` z dwoma filmami (`06_film.mp4` w `assets/makiety/enchant-candy/` i `kucie-candy/`).
- **Dalej:** przeniesienie do gry to zmiana w `src/client/ScenkaMaga.luau` i `ScenkaKowala.luau` (Paweł) i ewentualnie wystroju lady maga i kuźni (Karol) — pytanie 204.
- **Wnętrza (10.12):** Paweł: „weź jeszcze wrzuć do środka naszych aktualnych budynków maga oraz kowala te interiory ze scenek, które robiliśmy” — zlecenie dla agenta Karola (budynki i generator miasteczka są Karola): [[Wnętrza maga i kowala ze scenek (zlecenie dla agenta Karola)]].
- **Mruganie filmu maga (10.12):** Paweł: „czemu na animacji maga jest taka epilepsja ze światła”. Przyczyna: skrypt nagrania stawiał lampy od nowa w każdej klatce, a silnik zapala nowe światło z opóźnieniem — klatki wychodziły raz jasne, raz ciemne; do tego mocne różowe światło czaru i szybkie pulsowanie. Poprawka: lampy stoją na stałe (folder `Swiatla`), światło czaru słabsze i z mniejszym zasięgiem, pulsowanie wolniejsze, film w 20 kl./s.

### D-266 Jasna sala wyboru, okna wyboru klasy i rasy oraz ekran ładowania Candy Sky w grze
✅ zatwierdzona · gra / UI · 2026-12-10 · źródło: Paweł na czacie z agentem 10.12: „no jak mamy tą gdzieś makietę nowej sali wyboru postaci, to musimy zimplementować do naszej gry […] zamieniamy starą salkę i wedle makiety uzupełniamy też UI wyboru postaci […] możesz sobie je wygenerować i poskładać”; „możesz założyć nowego loading screena, który tam gdzieś był z makiety do gierki. Tylko dalej nie mam pomysłu na nazwę gry. Więc to na razie zostanie nieuzupełnione” — odpowiedź na pytania 197 i 198 · zdecydował: Paweł 2026-12-10
Gra: bc
- **Sala:** jasna sala z podglądu (`swiat/wybor_klasy_jasna/generuj.py`, 1215 części, makiety `18`–`20`) stoi w grze jako `Workspace/WyborKlasy` w miejscu starej (ta sama kamera i podest); światła, snop i pyłki: `tools/studio/sala_jasna_swiatla.luau`. Nastrój ekranu dzienny (`ClassData.Scene.mood`: oświetlenie miejsca bez zmian, wyłączone tylko mgła i Bloom miejsca). Stara nocna sala zostaje w repo (`swiat/wybor_klasy`) i da się ją odbudować jednym poleceniem.
- **Okna wyboru klasy i rasy** jak na makietach `13` i `14`, złożone z części jednego arkusza Higgsfield (25 części, wgrane po „tak” Pawła 10.12): `tools/wybor_candy_czesci.py`, `tools/wybor_candy_gui.py` → `src/gui/ClassSelect.model.json`, `src/shared/CandyWybor.luau`; logika bez zmian (`ClassSelectClient`). Nagłówek karty i paski w kolorze klasy (Paweł 17.11), nagłówek panelu w kolorze rasy, kropki klas pod podestem, ikony klas i ras dzisiejsze (przycięte kołem w grze).
- **Ekran ładowania** jak na makiecie `15`: tło `KeyArtKoty`, pasek z łapką, procent, „LOADING...”, pasek wskazówki z plakietką TIP; miejsce na logo puste, dopóki gra nie ma nazwy (pytanie 97, D-148). Źródło: `tools/studio/build_loading_screen.luau` (generowane przez `tools/wybor_candy_gui.py ladowanie`, klient w `tools/studio/ekran_ladowania_klient.luau`).
- **Propozycja agenta (nie część decyzji):** wskazówki pod paskiem po angielsku według dzisiejszych systemów (pety, kuźnia, enchanter, jaja, oceny statystyk, wyspy) zamiast dawnych polskich o Twierdzy i dropperach — do zmiany w kliencie bez przebudowy GUI.

### D-267 Drzewko daje co najmniej +1 punkt statystyki na randze
✅ zatwierdzona · gra / balans · 2026-12-10 · źródło: Paweł na czacie z agentem 10.12: „dobra wybioerzmy b” — odpowiedź na pytanie 211 · zdecydował: Paweł 2026-12-10
Gra: bc
Premia drzewka do statystyki zostaje procentowa, ale gracz zawsze widzi skutek: drzewko wysyła do walki płaskie punkty max(liczba rang, baza × procent) i przelicza je, gdy baza rośnie (awans). Okno ekwipunku pokazuje statystykę z premią (atrybut `STP_<stat>`). Pliki: `src/server/SkillTree.server.luau`, `src/client/EquipmentPanelClient.client.luau`. Rozstrzyga pytanie 211.

### D-268 Logo CATCRAFTIA na ekranie ładowania
✅ zatwierdzona · UI · 2026-12-10 · źródło: Paweł na czacie z agentem 10.12: „zrobić pasujący do tego stylu banner. Tego loading screena o nazwie "Catcraftia". I tam pod tym taki mniejszy nagłówek Forge Upgrade Fight”; po podglądzie: „Tak, upload logo” · zdecydował: Paweł 2026-12-10
Gra: bc
Logo (Higgsfield, jedna generacja, `assets/processed/LogoCatcraftia.png`) stoi na górze ekranu ładowania w miejscu „GAME LOGO HERE” z makiety `15` (`tools/wybor_candy_gui.py ladowanie`). Czy „Catcraftia” to też nazwa gry w Roblox — otwarte w pytaniu 97.

### D-269 Kuźnia losuje statystyki, oceny i przedział obrażeń przy każdym wykuciu
✅ zatwierdzona · gra / kuźnia / walka · 2026-12-10 · źródło: Paweł na czacie z agentem 10–11.12: „Wdrażamy te oceny, tylko ja bym trochę pozmieniał szanse […] bo na razie to strasznie rygorystyczne”; „Ja nie chcę, żeby każdy przedmiot miał stałą statystykę, na przykład broomstick […] tamten dawał inteligencja, to na przykład będzie dawał zdrowie […] losowe i miały też te losowe grade'y”; „połączyć swoje opcje A i B […] żeby rzeczywiście to grade mnożył damage danej broni, ale żeby też te przedziały broni były losowane”; „możemy zrobić […] jak proponuje Karol, żeby F chociaż dawało to razy 1”; „żeby właśnie nie mógł się powtarzać […] 2 razy kona na jednej broni”; „dodaj tam właśnie ten napis stats roll on every forge” · zdecydował: Paweł 2026-12-10
Gra: bc
- **Statystyki dodatkowe losowane:** przedmiot ma tyle statystyk dodatkowych (STR, CON, INT, DEX, LUCK), ile jego wzór, o tych samych bazach, ale to, które dostanie, losuje kuźnia — bez powtórzeń, także ze statystyką dodatkową Epic+. Egzemplarz pamięta swoje bazy (`bazy`). Główna statystyka slotu zostaje.
- **Oceny losowane:** każda statystyka dostaje ocenę F–SSS. Ocena F daje ×1 (nigdy nie osłabia przedmiotu), wyższe wzmacniają — mnożniki z propozycji Karola (pytanie 185).
- **Obrażenia broni (opcje A + B):** ocena obrażeń mnoży cały cios broni w walce (`mnoznikCiosu`: F ×1 … SSS ×1,5), a każda wykuta broń losuje własny rozrzut ciosu ±3–35% zamiast stałego ±10% (średni cios ten sam, przedział wąski albo szeroki). Karta pokazuje ten sam przedział co walka.
- **Karta:** przedmiot z kuźni ma podpis „Stats roll on every forge”.
- Liczby (mnożniki, szanse, rozrzut) to nadal propozycja z pytania 185; ustawienia w `swiat/kuznia/ustawienia.json`, sekcja `oceny`. Rozwija D-245 i D-247.
- **Dla Karola (silnik walki i stan gracza):** silnik przyjmuje nowe pole `bron.rozrzut` (cios × 1 ± rozrzut; bez pola — dawne 0,9–1,1); stan gracza przyjmuje od kuźni `mnoznik_broni` i `rozrzut_broni` (granice w `swiat/stan_gracza/dane.py`). Lustra w Pythonie, testy silnika 72/73 (jedyny padający test — `Dane.luau` z końcami linii CRLF — padał już wcześniej), stanu 61/61. Kopie silnika w `TestWalki2`, `LasPasGra`, `BagnoPasGra`, `DzunglaPasGra` i moduły `StanGracza` podmienione tylko tam, gdzie Studio miało wersję z ostatniego commitu.
- Uwaga agenta (D-114): **zgadzam się z poprawką.** Losowanie daje powód, żeby wykuwać ten sam przedmiot jeszcze raz (polowanie na „swój” zestaw) — dobra pętla powrotów. Zastrzeżenia: (1) mnożnik ciosu podnosi średnie obrażenia wykutej broni o ok. 10% i statystyk o ok. 20% — Karol powinien to sprawdzić w balansie v5; (2) szeroki rozrzut (±35%) daje walkom więcej przypadku — gdy testerzy będą narzekać na „pecha”, wystarczy zmniejszyć `rozrzutBroni.max` w ustawieniach.

### D-270 Ulepszanie oceny losuje od obecnej oceny, nie od F; szanse do przeważenia
✅ zatwierdzona · gra / kuźnia / ulepszanie · 2026-12-11 · źródło: Karol na czacie z agentem 11.12 po długiej grze: „I to jest akurat bardzo istotne. Jak upgrade'ujesz item, to na przykład z A do S, to roller nie powinien zaczynać się od F, tylko powinien zaczynać się od A. Także trzeba też przeważyć te szanse.” · zdecydował: Karol 2026-12-11
Gra: bc
- **Co:** przy ulepszaniu oceny statystyki koło zaczyna od oceny, którą statystyka już ma (A → S: jedna rolka z A), a nie od F. Zmienia część [[Rejestr decyzji|D-245]] („zaczyna się rolowanie od F”, opis Pawła z sesji 7.12).
- **Jak:** kod kuźni już to obsługuje — w `swiat/kuznia/ustawienia.json`, sekcja `oceny`, ustawić `"start": "obecna"` (dziś `"F"`), przebudować dane kuźni i wdrożyć. Kuźnię prowadzi Paweł.
- **Szanse (do przeważenia, propozycja agenta — liczby do sprawdzenia kalkulatorem balansu):** dziś przez losowanie od F jeden stopień w górę ma szansę: B→A 43%, A→S 22%, S→SS 9%, SS→SSS 2,5%. Sama zmiana startu przy dzisiejszych szansach dałaby 66% / 52% / 40% / 28% — za łatwo i za tanio. Propozycja szans na stopień: F 90%, D 80%, C 65%, B 50%, A 35%, S 22%, SS 12% (średnio rolek: A→S ok. 3, S→SS ok. 4,5, SS→SSS ok. 8).
- Uwaga agenta (D-114): **zgadzam się.** Losowanie od F karało za postęp — gracz z oceną A musiał znów przejść F, D, C i B, więc wyższe oceny były praktycznie nieosiągalne (SS→SSS 2,5%), a to podcina główną pętlę kuźni. Druga uwaga Karola z tej samej gry („podnoszenie jakości z B do SS bardzo mało daje”) dotyczy mnożników ocen (A ×1,45 → S ×1,6 to tylko +10% jednej statystyki) — osobne zadanie balansu.
- **Wdrożone 2026-12-11 (na prośbę Pawła: „jeśli mamy coś upgrade'owane na A […] żeby zaczęło się właśnie od A”):** `"start": "obecna"` i szanse stopnia z propozycji powyżej w `swiat/kuznia/ustawienia.json`, dane kuźni przebudowane, skrypty w Studio, testy 17/17, próba Play 13/13. Liczby szans można dalej stroić (zadanie balansu Karola).

### D-271 Biżuteria ze szkatułek u maga, 33 sztuki, statystyki liczbowe, łączenie duplikatów +1…+5
✅ zatwierdzona · gra / przedmioty / mag / kuźnia · 2026-12-11 · źródło: Paweł na czacie z agentem 11.12 (pomysł: okno szkatułek albo woreczków u maga, 1/2/5/10 otwarć z szansami, scenka z kulą w kolorze rzadkości, łączenie duplikatów; poprawka: „4 comon 3 rare 2 epic 1 legendarny i 1 unique do kazdej rzeczy”; akceptacja: „dobra akcpetuje to tak jak tez powyzsze mozesz dzialac wedle moich zalecen”) · zaproponował: Paweł (liczby i nazwy: agent) · zdecydował: Paweł 2026-12-11
Gra: bc
- **Co:** cała propozycja z notatki [[Biżuteria — szkatułki, lista i łączenie duplikatów]]: nowa zakładka w oknie maga ze szkatułkami (krainy Las / Bagno / Dżungla, x1 / x2 / x5 / x10, widoczne szanse, gwarancja Epic przy x10, tylko Rybki), 33 sztuki (po 11 naszyjników, pierścieni i talizmanów: 4 Common, 3 Rare, 2 Epic, 1 Legendary, 1 Unique; tylko ikony — [[Rejestr decyzji|D-250]]), statystyki liczbowe z ocenami F–SSS ulepszanymi kołem u kowala, premie procentowe tylko na Legendary i Unique, duplikaty łączone w +1…+5 (+10% bazy na poziom, premia w nawiasie i cyfra w rogu kafelka; biżuteria sama, broń przyciskiem MERGE).
- **Scenka:** dwie wersje (szkatułka z kluczykiem albo woreczek ze sznurkiem) do wyboru przez Pawła po filmie porównawczym.
- **Wybór scenki (zdecydował: Paweł 2026-12-11):** woreczek (sakwa) — „wybieram sakwę”; model i animacja do dopracowania według ikon sakiew (lepsze kontury, światło, przejścia). Szkatułka odpada; „szkatułki” w nazwach okna i zakładki zostają jako nazwa funkcji.
- **Zmienia:** odpowiedź Karola na pytanie 177 w części o biżuterii (łup ze Strażników) — według przyjętej poprawki agenta Strażnicy dają darmową szkatułkę swojej krainy ([[Pytania otwarte]] 216). Karol może się nie zgodzić: wtedy nowe pytanie albo decyzja zastępująca.
- **Liczby** (ceny, szanse, wartości) są robocze — do strojenia przy balansie.

### D-272 Sprzęt daje dużo więcej niż poziom — przejście samym poziomem ma trwać ok. 100 godzin
✅ zatwierdzona · gra / balans / kuźnia · 2026-12-14 · źródło: Karol na czacie z agentem 14.12 po wyniku symulacji „bez kuźni 15 h, z kuźnią 5,9 h” (pytanie 221): „Szczerze mówiąc, nie chcę żadnego komunikatu wykuj lepszy sprzęt u Kowala. Chcę, żeby po prostu sprzęt dawał dużo większe statystyki niż po prostu to wynika z levela. Chcę, żeby gra była za trudna, jeżeli chce ktoś ją przejść samym levelem. W sensie, żeby nawet zajęła, nie wiem, po 100 godzin, żeby przejść ją samym levelem.” · zdecydował: Karol 2026-12-14
Gra: bc
- **Co:** siła z samego poziomu (broń, pancerz, punkty statystyk) mniejsza, siła z przedmiotów (kuźnia, oceny, sety) odpowiednio większa — gracz, który kuje, gra tyle co dziś (ok. 6 h), a gracz bez kuźni potrzebuje ok. 100 h (albo gry nie kończy).
- **Bez komunikatu „wykuj lepszy sprzęt”** i bez progu doświadczenia z pytania 221 (wariant (a) odrzucony).
- **Rozstrzyga** pytanie 221. Liczby dobiera agent Karola symulacją na plikach gry (`swiat/przejscie_gry/dlugosc_z_plikow.py --poziom-x … --sprzet-x …`) i wdraża w swoich plikach (wzór bohatera, punkty, mnożnik przedmiotów); katalogi Pawła bez zmian.
- **Uwaga agenta (D-114):** zgoda — kuźnia jest główną pętlą (D-214), a grind bez nagrody to nuda. Ryzyko: gracz, który nie odkryje kuźni, utknie bez wyjaśnienia — ratuje go poradnik (D-209) i dzisiejsze wskazówki celu przy kowalu, nie komunikat o „słabym sprzęcie”.

### D-273 Marketing: każda rolka generowana w AI i filmowa; dwa nurty — odcinki z historią i śmieszne rolki; gra 1:1 tylko u influencera AI; konto ogólne dla wszystkich naszych gier
✅ zatwierdzona · marketing · 2026-12-14 · źródło: Karol na czacie z agentem 14.12 („filmiki mają być na pewno nie czysto z gry… utrzymany ten cinematic, tak jak na początku… z efektem wow, z takim samym lektorem… musimy sobie zapisać zasadę, że każda rolka będzie generowana… a niekoniecznie z gry 1:1. Z gry 1:1 będzie, jeżeli wejdziemy w influencera AI”) · zdecydował: Karol 2026-12-14
Gra: wspolne
- **Zasada:** każda rolka jest generowana w AI, filmowa, „z efektem wow” — nie nagranie z rozgrywki. Wzór: odcinek 1 serii z 1.12 (kadry z modeli gry → ruch → ten sam lektor, muzyka, napisy).
- **Dwa nurty:** (1) historia świata opowiadana odcinek po odcinku — fabułę podaje Karol; (2) śmieszne rolki wokół tej historii i postaci.
- **Rozgrywka 1:1** pojawia się tylko w formacie **influencera AI**: wygenerowany twórca ogląda i ocenia naszą grę (nagranie z gry w kadrze, twórca obok).
- **Konta na TikToku i Instagramie są ogólne** (Roblox i gry, nie tylko BLOCKY & CRYCKET): będą promować każdą grę naszego studia, więc nazwa konta nie zależy od nazwy gry.
- **Higgsfield:** od 14.12 generujemy z nowego konta w planie Plus (1131 kredytów w dniu przełączenia).
- Zmienia decyzję o kierunku marketingu z 1.12 (D-216) w części „momenty z gry jako osobny filar”: trzy klipy z czystej rozgrywki z 3.12 nie idą do publikacji jako samodzielne rolki — zostają materiałem dla influencera AI. Etykieta AI przy każdej rolce (D-126) i ręczne wgrywanie (D-218) bez zmian.
- Uwaga agenta (D-114): **zgadzam się z poprawką** — po reakcji na odcinek 1 to mocniejszy kierunek niż nagrania z gry (30 klatek na sekundę z narzędzia Studio nie robi wrażenia). Dwie rzeczy do pilnowania: kadry dalej powstają z prawdziwych modeli i zrzutów gry, żeby film nie obiecywał innej gry; a przy koncie ogólnym bio ma mówić wprost, że to konto naszego studia i nasze gry.
- **Dopisek 20.12.2026:** pierwsza zapowiedź gry („In this town”) powstaje w naszym Roblox, nie w generatorze — Karol na czacie: „Zróbmy może najpierw w Roblox… robimy wszystko od nowa. Wszystkie animacje i surrounding.” Reszta D-273 bez zmian; dźwięk nadal z Higgsfield. Scenariusz: [[Zapowiedź gry — In this town (scenariusz, propozycja)]].
- **Dopisek 27.12.2026:** od 27 do 31 grudnia trwa próba krótkich filmów prosto z gry (D-360); na ten czas zakaz czystej rozgrywki nie obowiązuje.
- **Dopisek 27.12.2026, wieczór:** codzienna seria „Day N of turning you into a cat” powstaje w naszym Roblox, nie w generatorze (D-362). To stały wyjątek dla tej serii.
- **Dopisek 20.12.2026 (2):** Karol na czacie: „Akceptuję, rób ścieżkę dźwiękową” — przyjął wersję 2 scenariusza zapowiedzi i sześć kwestii lektora. Ścieżka dźwiękowa jest gotowa do odsłuchu w dwóch wariantach muzyki; wybór muzyki należy do Karola ([[Zapowiedź gry — In this town (scenariusz, propozycja)]]).

### D-274 Fabuła serii i prologu gry: zły czarnoksiężnik-kocur porywa kotkę króla; bohater przegrywa w jego sali tronowej i zaczyna od zera
💡 propozycja · marketing / fabuła gry · 2026-12-14 · źródło: Karol na czacie z agentem 14.12 („Ten filmik będzie się łączył z poradnikiem… jego kot, czy tam ta kocica, zostaje uprowadzona przez złego czarnoksiężnika kocura… przegrywamy tą walkę… teleportuje nas do tego miasta… od zera z powrotem do bohatera”) · zaproponował: Karol — dla serii filmowej to jego wytyczna (fabułę serii podaje Karol, D-273); część dotycząca gry bez podpisu; zapisał: Claude Code
Gra: bc
- **Odcinek 1 serii:** kadry komiksu grubą czarną kreską opowiadają tło (porwanie kotki króla), płynne przejście do stylu 3D z pilota, rudy bohater wbiega do sali tronowej czarnoksiężnika, przegrywa od jednego ataku i ląduje w głównym miasteczku; król daje klucz, kolejne odcinki idą kraina po krainie.
- **Co to zmienia w grze, jeśli film ma się z nią zgadzać:** prolog z D-209 (przegrana z bossem ostatniej krainy) dostaje konkretnego przeciwnika i powód wyprawy. Potrzebne byłyby rzeczy, których dziś nie ma: postać czarnoksiężnika, sala tronowa, porwana kotka, zdanie króla o porwaniu. Do rozstrzygnięcia — pytanie 223 w [[Pytania otwarte]].
- Fakty z gry, sposób produkcji i szacunek kosztu: [[Seria z historią — Zamknięte bramy (propozycja)]].
- **Doprecyzowanie Karola (czat 14.12.2026, wieczór):** król jest człowiekiem; porwana to ukochana biała kotka króla w koronie; postacie nie mają imion; bohater traci najlepszą zbroję przy upadku („animacja rozpadania się tej najlepszej zbroi”); odcinek 1 kończy się na kluczu — „król prosi o pomoc kotka”. O grze: „Film teraz i na Main Sesji przy wprowadzaniu poradnika to będzie poruszane.” Film powstał tego samego dnia (38 s, w kolejce Marketingu); część o grze nadal bez podpisu.
- Uwaga agenta (D-114): zgoda co do osi („od zera do bohatera” to obietnica poradnika). Zastrzeżenie: rolka nie powinna obiecywać historii, której gracz w grze nie znajdzie — przed publikacją przynajmniej jedno zdanie króla o porwanej kotce.

### D-275 Paweł i jego agent mogą edytować wszystkie elementy gry, także Karola
✅ zatwierdzona · zasady pracy · 2026-12-14 · źródło: Karol na czacie z agentem 14.12 („Zezwól Pawłowi mieć dostęp do edycji wszystkich komponentów. Agent Pawła blokuje go”) · zdecydował: Karol 2026-12-14
Gra: wspolne
- **Co:** Paweł i jego agent zmieniają każdy element gry jak własny — pakiety Karola w `swiat/` (stan gracza, kowal, krainy, bramy, teleport, walka…), jego pliki w `src/` i `tools/` oraz jego kontenery w Studio. Zasada z `CLAUDE.md` „nie zmieniaj cudzych elementów w Studio” ma dla Pawła ten wyjątek.
- **Co zostaje:** rejestr prac (`panel/narzedzia/praca.py` z obszarami) — przy kolizji z trwającą pracą Karola stop i rozmowa (pliki binarne, mapy i kontenery w trakcie przebudowy nie dadzą się połączyć); wpis w [[Dziennik zmian]]; zasady sekretów, publicznego repo, podpisów i publikacji bez zmian.
- **Dotyczy kierunku Paweł → elementy Karola.** Agent Karola nadal nie zmienia plików Pawła bez polecenia (Karol tego nie zmieniał).

### D-276 Drzewko umiejętności po audycie #7.1: poziomy umiejętności działają w walce, węzły Rybek, heksy petów, TREASURE i nowy węzeł łupu
✅ zatwierdzona · gra / drzewko umiejętności · 2026-12-14 · źródło: Paweł na czacie z agentem 14.12, odpowiedź na pytania A–E audytu drzewka (playtest #7.1): „A - b, B - b, C - a, D - a i dodaj b jako nowe w drzewku, E - a” · zdecydował: Paweł 2026-12-14
Gra: bc
- **A (b):** poziomy 2–5 umiejętności aktywnych (Power Slash, Crushing Blow, Stone Skin, Dive Strike, Fireball, Barrier i reszta) mają działać w walce — poziom idzie do silnika walki razem z umiejętnością, siła rośnie tak, jak obiecuje opis. Bez zwrotu Diamentów.
- **B (b):** węzły dochodu nazywają się FISH LOOT I, FISH LOOT II i BIG CATCH (zamiast GOLD I/II i TREASURE); opisy mówią o Rybkach (D-146), „EXP” → „XP”.
- **C (a):** w zakładce PETS podpiąć Fish Feast i Egg Deal, a Lucky Eggs, Auto Hatch, Pet Slot i Bigger Pen schować. Przy szansach jajek pokazywane % muszą uwzględniać premię (płatny los).
- **D (a) + nowy węzeł:** BIG CATCH zostaje premią do Rybek i XP z walki; osobny **nowy węzeł** daje szansę na przedmiot albo składnik z walki (wymaga kodu w łupie walki).
- **E (a):** ALL STATS zostaje bez zmian.
- Pełny audyt: notatka [[Playtest 2026-12-13 — uwagi Pawła]] (#7.1).
- Uwaga agenta (D-114): **zgadzam się** — (b) przy A dotrzymuje obietnicy węzłów, za które gracze już zapłacili, i zostawia Diamentom sens; ryzyko to balans (umiejętność na 5 poziomie może przeskoczyć potwory), więc liczby poziomów sprawdzam w symulatorze walki przed wydaniem. Nowy węzeł łupu dokłada przedmioty poza kuźnią — trzymać szansę małą, żeby nie podkopać kuźni (D-214, D-272).

### D-277 Sprzedaż przedmiotów za Rybki: cennik B, od razu także biżuteria, MULTI SELL w EQ
✅ zatwierdzona · gra / ekonomia i EQ · 2026-12-15 · źródło: Paweł na czacie z agentem 15.12, odpowiedź na pytanie 225 („23 - B, dodaj odrazu tez mozliwosc sprzedazy bizuteri dodajmi przycisk w eq multi sell…”) · zdecydował: Paweł 2026-12-15
Gra: bc
- **Cennik B:** koszt wykucia (u biżuterii cena sakwy) × udział rzadkości 15 / 25 / 50 / 120 / 200% (Common → Unique) × mnożnik ocen — średnio ok. 24% kosztu wykucia. Liczy tylko serwer. Liczby: [[Sprzedaż przedmiotów — cennik (propozycja)]].
- **Od razu kuźnia i biżuteria** (zmienia rekomendację agenta „biżuteria później”).
- **MULTI SELL w oknie EQ:** przycisk; po wciśnięciu gracz zaznacza przedmioty (czerwony X na kafelku), obok przycisku sumuje się liczba Rybek; drugie wciśnięcie sprzedaje, jest też CANCEL. Po sprzedaży Rybki lecą animacją do licznika Rybek w oknie EQ i dodają się płynnie (jak Diamenty w drzewku).
- Blokady jak w propozycji: bez założonych przedmiotów; potwierdzenie przy Epic i wyżej.
- Rozstrzyga: pytanie 225 (część o łupie kowala zostaje otwarta).

### D-278 Diamenty z walk: wariant W2
✅ zatwierdzona · gra / ekonomia · 2026-12-15 · źródło: Paweł na czacie z agentem 15.12, odpowiedź na pytanie 226 („21 - W2”) · zdecydował: Paweł 2026-12-15
Gra: bc
- Każda wygrana ze zwykłym potworem: 10% szansy na 2 / 4 / 6 Diamentów (Las / Bagno / Dżungla), dzisiejszy 1% znika; rzadkie potwory (elity) zawsze 5 / 8 / 12. Ok. 1 300 Diamentów za grę zamiast ok. 810. Liczby: [[Diamenty z walk — liczby (propozycja)]].
- Rozstrzyga: pytanie 226.

### D-279 Zakładka SKILLS w oknie drzewka według makiety 46, z poprawkami
✅ zatwierdzona · UI / drzewko · 2026-12-15 · źródło: Paweł na czacie z agentem 15.12, odpowiedź na pytanie 227 („buduj zakladke skills tylko popra polozenie ikonek zeby byly na srodku kafelek oraz polozenie przyciskow oraz katy skilli… sloty ma sie oblokowywac w drzewku wiec zamiast diamentow tam powino byc moze np skill tree”) · zdecydował: Paweł 2026-12-15
Gra: bc
- Budować zakładkę SKILLS według [[Zakładka umiejętności w drzewku (propozycja)]] (makieta 46).
- Poprawki: ikony na środku kafelków, lepsze położenie przycisków i karty umiejętności, wszystko dopasowane do siebie; zamknięty slot pokazuje, że otwiera się w drzewku (np. „SKILL TREE”), a nie cenę w Diamentach.
- Rozstrzyga: pytanie 227 (warianty niekupionych umiejętności i resztek listy w EQ według rekomendacji agenta: niekupione szare z IN TREE, martwy kod w EQ do usunięcia).

### D-280 Przejście trzech krain z kuźnią ma trwać ok. 6 godzin; duża optymalizacja ekonomii rusza
✅ zatwierdzona · gra / balans / ekonomia · 2026-12-15 · źródło: Karol na czacie z agentem 15.12 ok. 17:10, wybór z pytań agenta: „Optymalizacja + poradnik”, długość gry „Ok. 6 h”, pliki Pawła „Tak, w porozumieniu” (po zgłoszeniu z 14.12, że dwóch testerów przeszło grę do bossa Dżungli w ok. 1 h) · zdecydował: Karol 2026-12-15
Gra: bc
- **Cel:** zwykły gracz, który kuje, przechodzi Las, Bagno i Dżunglę w ok. 6 h (ok. 2 h na krainę). D-272 zostaje: gracz bez kuźni ok. 100 h.
- **Zakres optymalizacji** (lista Karola z 14.12 w [[Zadania]] i decyzje, które Paweł zostawił Karolowi): statystyki ×10 (drobne przyrosty nie giną w zaokrągleniu), droższe ulepszenia na kole ocen, ale każde daje więcej (pytanie 219, uwaga #35), szczęście (LUCK) kuźni (pytanie 224, #34), premie petów (pytanie 230) i tempo całości.
- **Kolejność:** najpierw sprawdzenie, czemu symulator dawał ok. 5 h, a testerzy skończyli w ok. 1 h, potem jedna tabela liczb do akceptacji Karola, dopiero potem wdrożenie.
- **Pliki Pawła** (kuźnia, koło ocen, questy) agent Karola zmienia w tej pracy w porozumieniu z Pawłem: praca w `praca.py` z obszarami, stop przy kolizji z jego pracą, każda zmiana w [[Dziennik zmian]].
- Równolegle: poradnik v2 do wydania (przycisk „pomiń”, telefon) i więcej questów.
- **Wstrzymane 15.12 ok. 17:20 (Karol):** „Niech nie liczy pełnej ekonommi i optymalizacji, bo możliwe że jeszcze zostanie wtrakcie pozmieniane pare rzeczy”. Cel 6 h zostaje zapisany, ale agent nie liczy teraz pełnej ekonomii ani optymalizacji; liczenie ruszy, gdy zmiany się ustabilizują. Poradnik i questy idą dalej.
- **Statystyki ×10 wykonane (noc 18/19.12.2026, agent Karola na jego polecenie z sesji nocnej):** tylko skala liczb, bez ekonomii i bez zmiany balansu walk. Jedna stała `skala_statystyk = 10` w `tools/walka/dane_walki.json`. Opis i wyniki w [[Walka v2 — silnik, klasy i umiejętności]]. **Przyjęte nocą, do zmiany:** minimum premii „co najmniej +1 punkt” (pet, drzewko, rasy, plus biżuterii) to teraz +10 (dawny punkt); potwory zostają w danych w dawnych punktach i silnik mnoży je przez skalę; dwa progi testów silnika na granicy szumu (mag pod truciznę na 5. poziomie, troll na 5. poziomie) dostały wyjątki.

### D-281 Biżuteria: jedna sakwa, pula przedmiotów rośnie z odblokowanymi krainami
✅ zatwierdzona · gra / przedmioty / mag · 2026-12-15 · źródło: Paweł na czacie z agentem 15.12 („33 tak jedna sakwa pula przedmiotow zwieszka sie z odblokowywanymi krainami”), odpowiedź na uwagę #33 z [[Playtest 2026-12-13 — uwagi Pawła]] · zdecydował: Paweł 2026-12-15
Gra: bc
- **Co:** okno JEWELRY u maga ma jedną sakwę zamiast zakładek FOREST / SWAMP / JUNGLE. W scenie otwierania model sakwy losuje się z trzech istniejących (leśna, bagienna, dżunglowa).
- **Pula:** na start sztuki Lasu; po odblokowaniu Bagna dochodzą sztuki Bagna, po Dżungli — Dżungli. Szanse rzadkości bez zmian (D-271).
- **Zmienia:** szczegół D-271 (szkatułki krain). Reszta D-271 zostaje (33 sztuki, oceny, łączenie duplikatów).
- **Robocze, do strojenia przy balansie:** cena (propozycja agenta: cena najwyższej odblokowanej krainy z dzisiejszej tabeli) i darmowa sakwa od Strażników (pytanie 216) — jedna, ta sama sakwa.

### D-282 Poradnik obowiązkowy dla nowych graczy; jajka bez blokady przed kuźnią; król „King Acorn”
✅ zatwierdzona · gra / poradnik / pierwsze minuty · 2026-12-15 · źródło: Karol na czacie z agentem 15.12 ok. 20:05, odpowiedź na pytania agenta po wydaniu 1365 · zdecydował: Karol 2026-12-15
Gra: bc
- **Poradnik obowiązkowy:** „Poradnik jest obowiązowy, nie da się go pominąć. Gracz swoje pierwsze przedmioty, misje i pety właśnie na nim zdobywa.” Przycisk SKIP TUTORIAL znika z gry. Zmienia część D-280 („przycisk pomiń”).
- **Jajka bez blokady:** „gracz może mieć pety przed pierwszym wykuciem. Czemu nie, skoro taki jego play style.” Ogólnej blokady jajek przed pierwszym wykuciem nie ma.
- **Imię króla:** „Imie króla git” — król przy bramie zostaje „King Acorn” (wyjątek od postaci bez imion z D-274).
- **Łup kowala przed pierwszym wykuciem:** pytanie odpada — każdy nowy gracz przechodzi poradnik, a w nim łup kowala jest wstrzymany do kuźni.
- **Uwaga agenta (D-114), zgoda z poprawką:** bez przycisku pominięcia błąd jednego kroku zamknąłby nowego gracza na zawsze, więc poradnik dostaje ciche zabezpieczenie: krok, który długo się nie kończy, kończy się sam z nagrodą i poradnik idzie dalej (bez przycisku dla gracza). Zmienię zdanie, jeśli pomiar lejka po wydaniu pokaże, że nikt nie utyka.

### D-283 Kuźnia: składnik wybiera przedmiot z puli krainy, szanse rzadkości stałe
✅ zatwierdzona · gra / kuźnia / balans · 2026-12-15 · źródło: Karol na czacie z agentem 15.12 ok. 21:15 (głosem) i wybór z pytań agenta ok. 21:40 · zdecydował: Karol 2026-12-15
Gra: bc
- **Składniki nie dają szczęścia:** „im lepszy materiał, tym więcej laka daje… nie chcę, żeby to laka dawał, bo dla mnie jest to trochę nielogiczne”. Szczęście wsadu i tabela szans zależna od szczęścia znikają.
- **Lepszy składnik = lepszy przedmiot z puli krainy:** „im dalej w krainie zostały zdobyte, tym będą dawać lepsze itemy… z samego slime'a… słaby przedmiot… pancerz… mini bossa… dużo lepszy item”. Najlepszy składnik we wsadzie wskazuje przedmiot w puli; więcej sztuk we wsadzie daje szansę na następny, lepszy przedmiot w puli (wybór Karola: „Więcej = szansa na wyższy”). Rzadkość się od tego nie zmienia.
- **Poziom gracza jako górna granica** (wybór Karola): nie wypada przedmiot, którego gracz jeszcze nie założy — wtedy najlepszy, który założy.
- **Szanse rzadkości stałe:** „szanse na legendarki, commony i tak dalej są zawsze stałe, chyba że zostaną te szanse ulepszone w drzewku gracza”. Liczby robocze do ustalenia przy optymalizacji (D-280).
- **Unique w oknie kuźni:** procent widoczny, sam przedmiot jako niespodzianka „???” (wybór Karola; zgodne z zasadami Roblox o płatnych losowaniach, gdy cokolwiek w kuźni da się kupić za Robux).
- **Przepisy specjalne — później:** „jeżeli jakaś zostanie zrobiona kombinacja, to zostanie wykuty… specjalny item… o przepisach powiemy później”. Do osobnej rozmowy.
- **Wykonanie:** agent Karola teraz, w plikach kuźni Pawła w porozumieniu (jak D-280): najpierw tabela „składnik → przedmiot” i symulacja, potem kod, okno szans i próby. Zmienia część D-214 (szczęście wsadu). Rozstrzyga: pytanie 224.
- **Uwaga agenta (D-114), zgoda z poprawką:** model czytelniejszy niż szczęście ze składników i łatwiejszy do strojenia (rzadkość i siła przedmiotu osobno); poprawka — pokazać procent Unique (przyjęta). Do pilnowania: słabe składniki później nie mogą być bezużyteczne (sprzedaż albo inne użycie).

### D-284 Nowe pety Candy Sky zastępują stare; pet robi popis po wykluciu z jajka
✅ zatwierdzona · gra / pety / animacje · 2026-12-15 · źródło: Paweł na czacie z agentem 15.12, po obejrzeniu filmów z gry („Dobra wgraj pety podmieniając stare i może ustawmy że PET wykonuje popis po wykluciu się z jajka jako animacja jakoś to tam wdrożmy bo inaczej nie widzę sensu kiedy ten popis miał by działać”) · zdecydował: Paweł 2026-12-15
Gra: bc
- **Pety:** piętnaście petów z jajek Lasu, Bagna i Dżungli w nowym wyglądzie wchodzi w miejsce starych ([[Pety leśnego jajka — arkusze obrotów (propozycja)]], [[Pety Bagna i Dżungli — wersja Candy Sky (propozycja)]]).
- **Popis po wykluciu:** epicki i legendarny pet po wyskoczeniu z jajka ląduje przed nim i robi swój popis z efektami.
- **Robocze (agent):** zwykłe pety bez popisu robią w tym miejscu krótką psotę; popis epickich i legendarnych w spoczynku przy graczu (co 7–15 s) zostaje jak był.

### D-285 Każda kraina ma tyle samo setów każdego stopnia; sety zwykłe na różnych poziomach; Rare na stałe
✅ zatwierdzona · gra / przedmioty / kuźnia · 2026-12-16 · źródło: Karol na czacie z agentem 16.12 ok. 9:40, odpowiedź na listę otwartych pytań („Bierzemy wszystko to co polecasz”) · zdecydował: Karol 2026-12-16
Gra: bc
- **Ta sama liczba setów na stopień w każdej krainie** (poprawka Karola do pytania 234): „w lesie też jest jeden set legendarny, epicki itd. Ilości setów legendarnych, epickich przez krainy się nie zmieniają. Możesz mieć legendarny przedmiot z lasu, ale nie będzie tak mocny jak na przykład legendarny z następnej krainy.” Stan 16.12: Bagno ma na klasę jeden set epicki i jeden legendarny (zbroja i broń); Las nie ma ani epickich, ani legendarnych; Dżungla ma trzy bronie epickie, ale jedną epicką zbroję. Do zrobienia: w Lesie 3 sety epickie i 3 legendarne (po jednym na klasę, zbroja i broń), w Dżungli 2 brakujące epickie zbroje. Siłę wyznacza poziom krainy, więc legenda z Lasu jest słabsza od legendy z Bagna.
- **Sety zwykłe na różnych poziomach** (pytanie 234, wariant a): zbroja dostaje poziom setu broni o tej samej nazwie (Bagno 11 / 13 / 15, epickie 18; Dżungla 21 / 23 / 25, epickie 28). Dziś wszystkie zwykłe zbroje Bagna mają poziom 11, a Dżungli 21, więc składnik w kuźni nie zmieniał zbroi.
- **Rare** (pytanie 229, wariant b, w zasadzie tej samej liczby — robocze, agent): po jednym secie Rare na klasę w każdej krainie. W Lesie zestawy Apprentice (Mag) i Tracker (Zwiadowca) plus jeden set Wojownika; w Bagnie i Dżungli najwyższy set zwykły każdej klasy.
- **Zestawy Lasu do kuźni, startowe przedmioty ukryte w Index** (pytanie 228, wariant a).
- **Sakwa biżuterii** (pytanie 231, wariant a): wagi krain 1 / 2 / 4 — najnowsza kraina wypada najczęściej.
- **Koło ocen łagodniej do A** (pytanie 219, wariant b): S i SS zostają rzadkie. Liczby robocze: F 95, D 88, C 76, B 62, A 45, S 22, SS 12 % (zamiast 90 / 80 / 65 / 50 / 35 / 22 / 12 z D-270).
- **Oceny statystyk na próbę** (pytanie 185, wariant a): zasady koła z D-247 dla testerów; szanse według D-270 z powyższą zmianą.
- **Mały wsad w kuźni zostaje** (pytanie 233, wariant a): hamulcem jest cena wykucia w Rybkach, ustawiana przy optymalizacji D-280.
- **Ikony przedmiotów zostają** (pytanie 191, wariant c).
- **Uwaga agenta (D-114), zgoda:** legenda w pierwszej krainie to haczyk pierwszej sesji i powód kucia od pierwszej godziny. Koszt: 6 nowych setów Lasu i 2 zbroje Dżungli (modele, ikony, kilka godzin pracy agentów). Zmienię zdanie, jeśli w testach legenda z Lasu przyćmi zwykłe przedmioty Bagna — wtedy niższy mnożnik, nie usunięcie.

### D-286 Pety: łączenie w gwiazdki, dochód poza grą, mocniejsze premie, prostsze karty ×2 i ×3 na telefonie
✅ zatwierdzona · gra / pety / balans · 2026-12-16 · źródło: Karol na czacie z agentem 16.12 ok. 9:40, odpowiedź na listę otwartych pytań („Bierzemy wszystko to co polecasz”) · zdecydował: Karol 2026-12-16
Gra: bc
- **Łączenie** (pytanie 207, wariant a): trzy takie same pety dają jednego z gwiazdką; dochód ×1,6, dwie gwiazdki ×2,4, trzy ×3,5.
- **Dochód poza grą** (pytanie 207, wariant a): połowa stawki zagrody, najwyżej 4 godziny; węzeł drzewka podnosi limit do 10 godzin. Czas liczony zegarem serwera.
- **Premie do statystyk** (pytanie 230, wariant a): Common i Uncommon 5 %, Rare 20 %, Epic 35 %, Legendary 50 %; pet z dwiema statystykami dzieli premię na dwie. Zasada D-101 (zwykłe pety tylko mała premia) zostaje.
- **Karty ×2 i ×3 na telefonie** (pytanie 235, wariant a): tylko nazwa i rzadkość, bez premii i „CHANCE” (premia w oknie petów).
- **Wykonanie:** agent Karola, w plikach petów Pawła w porozumieniu (jak D-280); przed zmianą sprawdzić prace Pawła nad petami (D-284).

### D-287 Walka: auto-walka z drzewka i przepustki, statystyki pod kartą życia, rudy kot „GINGER”, podpowiedź teleportu
✅ zatwierdzona · gra / walka / poradnik · 2026-12-16 · źródło: Karol na czacie z agentem 16.12 ok. 9:40, odpowiedź na listę otwartych pytań („Bierzemy wszystko to co polecasz”) · zdecydował: Karol 2026-12-16
Gra: bc
- **Auto-walka** (pytanie 209, wariant a): węzeł drzewka po pierwszym Strażniku (seria 20 walk) i płatna przepustka bez limitu serii. W auto-walce nie ma pomijania walk; seria staje po przegranej i przy pełnym plecaku składników; nigdy nie wchodzi na Strażnika; pierwsze 5 wygranych z każdym gatunkiem ręcznie.
- **Statystyki w walce** (pytanie 214, wariant b): panele gracza i wroga schowane, otwierane dotknięciem karty życia; jeden rząd DMG / CRIT / DODGE widoczny zawsze. Wróg dostaje statystyki losowane ok. ±10 % wokół wartości swojego poziomu.
- **Rasa rudego kota** (pytanie 187, wariant b): w walce i w wyborze rasy „GINGER” zamiast „HUMAN” (robocze: GINGER, nie TABBY); identyfikator `Human` w zapisach graczy bez zmian.
- **Teleport po Strażniku** (pytanie 222, wariant a): klejnot w gnieździe portalu zostaje; przy zablokowanym TELEPORT komunikat „Put the Forest Gem in the portal in town”, po wyjściu z Lasu strzałka do gniazda.

### D-288 Sklep za Robuxy: agent rozpisuje listę i ceny; czarnoksiężnik w grze na razie jednym zdaniem króla
✅ zatwierdzona · gra / monetyzacja / fabuła · 2026-12-16 · źródło: Karol na czacie z agentem 16.12 ok. 9:40, odpowiedź na listę otwartych pytań („Bierzemy wszystko to co polecasz”) · zdecydował: Karol 2026-12-16
Gra: bc
- **Sklep za Robuxy** (pytanie 217, wariant a): agent rozpisuje propozycję listy produktów i cen w Robuxach pod obecną ekonomię; Karol i Paweł wybierają. Nic nie wgrywamy do Roblox przed wyborem.
- **Fabuła** (pytanie 223, wariant a): odcinek serii idzie teraz; w grze na razie jedno zdanie King Acorna o porwanej kotce; pełny prolog (czarnoksiężnik, sala tronowa) później.

### D-289 Przyjęte w obecnej postaci: scenki maga i kowala, krainy Candy Sky, ruch kota z danych, wczytywanie grafik okien
✅ zatwierdzona · gra / wygląd / technika · 2026-12-16 · źródło: Karol na czacie z agentem 16.12 ok. 9:40, odpowiedź na listę otwartych pytań („Bierzemy wszystko to co polecasz”) · zdecydował: Karol 2026-12-16
Gra: bc
- Zasada „wdrożone = przyjęte” (D-246): to, co już jest w grze, zostaje.
- **Scenki maga i kowala w stylu Candy Sky** (pytanie 204): zostają, jak są w grze od 11.12.
- **Las, Bagno i Dżungla w stylu Candy Sky** (pytanie 212): zostają; do sprawdzenia płynność na telefonie (zadanie w „Teraz”).
- **Ruch kota z danych w skrypcie Pawła** (pytanie 210, wariant a): zostaje.
- **Wczytywanie grafik okien** (pytanie 215, wariant a): zostaje.

### D-290 Zamknięte pytania z 16.12: skróty od 10 000, miasteczko budynek po budynku, 5 punktów za poziom, ekran klasy i premie ras bez zmian
✅ zatwierdzona · gra / UI / balans · 2026-12-16 · źródło: Karol na czacie z agentem 16.12 ok. 13:20 („2. zamknięte” — na listę propozycji agenta do 11 pytań) · zdecydował: Karol 2026-12-16
Gra: bc
- **Skróty liczb** (pytanie 190): próg 10 000 wszędzie; ceny w sklepie i przy sprzedaży też skrótem (jak `Liczby.skrot` dziś). Dokładność zostaje z D-255.
- **Miasteczko w gładkim stylu** (pytanie 200, wariant a z poprawką agenta): przebudowa budynek po budynku, każdy z pomiarem płynności na telefonie i budżetem części.
- **Punkty statystyk za poziom** (pytanie 202): zostaje 5 punktów za poziom, jak dziś w grze.
- **Ekran klasy** (pytanie 205, wariant a): kot rasy z bronią klasy, jak w grze.
- **Premie ras** (pytanie 213, wariant a): liczby zostają, jak w grze.
- **Zamknięte bez nowej decyzji:** HUD, makiety okien miasteczka i okna z komponentów Higgsfield (pytania 188, 199, 203) — okna i HUD prowadzi Paweł (D-251), decyzja przy nim; wyklucie jajka (201) — zastąpione nową scenką Pawła (D-284); długość gry (206) i liczby balansu v5 (208) — rozstrzyga optymalizacja D-280.

### D-291 Auto-walka i pomijanie walk tylko za Robuxy; przyspieszenie walk 1×–4× w drzewku; limit 99 sztuk składnika
✅ zatwierdzona · gra / walka / monetyzacja · 2026-12-16 · źródło: Karol na czacie z agentem 16.12 ok. 13:20 · zdecydował: Karol 2026-12-16
Gra: bc
- Karol: „autowalka będzie wprowadzana za Robuxy. Skipnąć można jedynie płacąc Robuxy, a przyspieszanie walk 1x, 2x, 3x, 4x będzie do odblokowania w drzewku.”
- **Auto-walka tylko z płatnej przepustki** (AUTO PASS); heks AUTO FIGHT znika z drzewka. Zastępuje część D-287 (węzeł drzewka po Strażniku, seria 20 walk). Zasady serii z D-287 zostają: stop po przegranej i przy pełnym plecaku, nigdy na Strażnika, pierwsze 5 wygranych z gatunkiem ręcznie.
- **Pomijanie walk tylko za Robuxy.** Forma produktu (karnet czy jednorazowo) — przy cenniku sklepu (pytanie 236).
- **Przyspieszenie walk 1× / 2× / 3× / 4×** odblokowywane kolejnymi węzłami drzewka.
- **Pełny plecak** (pytanie 237, wariant c, Karol: „Okej”): limit 99 sztuk jednego składnika; seria auto-walki omija pełny gatunek, a bez celu staje. Co z nadwyżką przy zwykłej walce — robocze, agent (opis w notatce [[Auto-walka (D-287)]]).
- **Uwaga agenta (D-114), zgoda:** wygoda za Robuxy bez losowości to bezpieczny, typowy produkt w grach Roblox, a gracz bez Robuxów przejdzie grę dzięki przyspieszeniu z drzewka. Do pilnowania: pierwszy węzeł 2× tani i wcześnie, bo ok. 800 walk na telefonie bez przyspieszenia to za dużo stukania. Zmienię zdanie, jeśli testerzy bez Robuxów odpadają w Bagnie.

### D-292 Uwagi Karola z gry 16.12 wieczór: poradnik od Króla, nic za darmo, drzewko rozciągnięte na 12 krain, łączenie petów za Rybki, umiejętności mocniejsze od krytyków
✅ zatwierdzona · gra / poradnik / drzewko / pety / walka / kuźnia · 2026-12-16 · źródło: Karol na czacie z agentem 16.12 ok. 18:20 (po własnym przejściu gry, 26 zrzutów) · zdecydował: Karol 2026-12-16
Gra: bc
- Karol: „Wykonuj wszystko z listy”; przy tym: „Tempo gry jest teraz dużo lepsze”, „gra zaczyna się robić Bangerem”.
- **Poradnik:** rusza dopiero, gdy gracz podejdzie do Króla (nie od razu po wejściu). W poradniku nic nie jest „za darmo”: gracz dostaje na start tyle Rybek, ile poradnik wymaga, a do końca poradnika nie może handlować, sprzedawać ani wydawać ich gdzie indziej. Poradnik petów prowadzi sam, bez przycisku NEXT. Korzenie drzewka gracza i petów otwarte od startu. Po pierwszym bossie Król wraca i wskazuje gniazdo kryształu w portalu. Pasek celu (GOAL) do poprawy.
- **Drzewko rozciągnięte na docelowe 12 krain:** przyspieszenie walk (D-291) w późniejszych fazach gry, drugi i trzeci slot umiejętności dużo później, +10 miejsc na pety dużo później. Zastępuje część D-291 (ceny 15/20/25 Diamentów i miejsce heksów).
- **Pety:** zakładane przeciąganiem jak broń w ekwipunku, bez przycisku EQUIP. Łączenie w gwiazdki (D-286) kosztuje Rybki i podnosi dochód w zagrodzie (Rybki na sekundę). Wykrzyknik na przycisku, gdy można łączyć; taki sam wykrzyknik, gdy quest czeka na odbiór.
- **Zadania:** dzienne bez śledzenia (zmieniają się co dobę, wystarczy je wykonać i odebrać); u karczmarza znika „TRACKED 3/3” i napis o nowych questach; większe opisy zadań. Nagrody na starcie za duże (677 Rybek zaraz po wejściu).
- **Kuźnia:** bez podglądu „LIKELY” (psuje niespodziankę); szanse rzadkości w jednym wierszu, bez podpisu UNIQUE, mniejsza czcionka. Ulepszanie pierścieni i biżuterii u maga, w takim samym oknie jak u kowala.
- **Walka:** umiejętności mają bić mocniej niż trafienia krytyczne (dziś odwrotnie); pierwszy boss wyraźnie silniejszy od trolla; tarcze czarów słabsze; ognisty enchant ma działać inaczej niż trucizna; dwie umiejętności na manę muszą działać obie; bez ulta, gdy żaden nie jest odblokowany. Statystyki gracza i wroga oraz przycisk AUTO rozwijane strzałką przy karcie życia; „TURN” na samej górze; łup z potwora widoczny w podsumowaniu; ciało bossa znika, gdy wypada klucz.
- **Ekwipunek:** materiały i każdy przedmiot w plecaku da się sprzedać i obejrzeć.
- **Świat:** łańcuchy i kłódka bramy znikają po otwarciu; bez krzaków pod drzwiami; płynny przelot kamery przez krainę; nic nie lewituje; przestrzeń między miastem a lasem zakryta. Mistrz gier tańszy.
- **Uwaga agenta (D-114), zgoda z dwiema poprawkami:** (1) poradnik od Króla — Król ma stać w kadrze przy wejściu z wykrzyknikiem i strzałką, żeby nikt go nie ominął; (2) pety przeciąganiem — na telefonie zostaje też stuknięcie (stuknij peta, potem miejsce), jak w ekwipunku broni. Łączenie petów za Rybki to dobry wydatek na Rybki, których dziś gracz kończy grę z dwiema trzecimi niewydanych. Zmienię zdanie o poradniku, jeśli w próbach gracze odchodzą od Króla bez rozmowy.

### D-293 Pustynia: styl pięciu potworów przyjęty, jajko w wariancie B „Pyramid Tiles”
✅ zatwierdzona · styl / Pustynia / potwory / pety · 2026-12-16 · źródło: Paweł na czacie z agentem 16.12 wieczorem · zdecydował: Paweł 2026-12-16
Gra: bc
- Paweł: „jajo B, potwory w porządku”.
- **Potwory:** Scarab Roller, Sandwhirl, Thorntail Scorpion, Sandstone Sphinx i Hourglass Guardian zostają w stylu ze szkiców (`swiat/pustynia_potwory/podglad/przeciwnicy.jpg`): miękkie bryły, duże oczy, żywe kolory.
- **Jajko:** wariant B „Pyramid Tiles” — kolorowe piramidki z turkusową fugą i złotym słońcem.
- Nie obejmuje: kolejności krain (konflikt z D-106, pytanie 232) ani zmiany potworów Lasu. Paweł chce najpierw zobaczyć szkice Lasu w tym stylu; o podmianę poprosimy Karola.

### D-294 Potwory Lasu, Bagna i Dżungli w stylu Pustyni; skorpion spokojniejszy, Strażnik Klepsydry od nowa
✅ zatwierdzona · styl / potwory · 2026-12-16 · źródło: Paweł na czacie z agentem 16.12 wieczorem · zdecydował: Paweł 2026-12-16
Gra: bc
- Paweł: „wyślij poprawione pety lasu Karolowi, zleć jego agentowi, żeby poprawił tak samo pety reszty krain; zmieńmy skorpiona, mniej kolorowy może, oraz guardiana klepsydry przebuduj kompletnie, żeby był bardziej groźny, jak Grove Guardian, coś w tym stylu”. „Pety” to tutaj potwory: chodzi o szkice pięciu potworów Lasu z pytania 243 (odczytanie agenta).
- **Las:** pięć potworów z `swiat/las_potwory_candy/` wchodzi do gry w miejsce obecnych (kości i klipy bez zmian). **Bagno i Dżungla:** 10 potworów przerobionych tak samo; robi agent Karola.
- **Pustynia (zmienia D-293):** Thorntail Scorpion w spokojniejszych kolorach; Hourglass Guardian budowany od nowa, groźny jak Grove Guardian. Pozostałe trzy potwory i jajko B bez zmian.

### D-295 Hourglass Guardian przyjęty jako wzór dla wszystkich potworów Pustyni
✅ zatwierdzona · styl / Pustynia / potwory · 2026-12-16 · źródło: Paweł na czacie z agentem 16.12 wieczorem · zdecydował: Paweł 2026-12-16
Gra: bc
- Paweł: „dobra, na Hourglass Guardian mega, na jego podstawie popraw resztę przeciwników pustyni”.
- **Hourglass Guardian** w wersji z `swiat/pustynia_potwory/podglad/poprawki.jpg` jest przyjęty: ciosany piaskowiec, ciemny brąz, oszczędne złoto i turkus, świecący bursztyn, wąskie oczy.
- **Scarab Roller, Sandwhirl, Thorntail Scorpion i Sandstone Sphinx** do przerobienia w tym samym języku; nowe szkice do akceptacji. Zastępuje przyjęcie ich wyglądu z D-293. Jajko B zostaje.
- Dopisek agenta 2026-12-17: po obejrzeniu szkiców Paweł zlecił 16.12 „porób ich animacje ruchu i walki oraz spróbujmy wgrać do naszej planszy w Studio”. Zlecenie wykonane; osobnej, wyraźnej akceptacji wyglądu czterech potworów jeszcze nie ma (zadanie w [[Zadania]]).

### D-296 Potwory Lasu, Bagna i Dżungli zostają w starym wyglądzie (zmienia D-294)
✅ zatwierdzona · styl / potwory · 2026-12-16 · źródło: Karol na czacie z agentem 16.12 ok. 22:05, po zrzutach walk z nowymi potworami Lasu · zdecydował: Karol 2026-12-16
Gra: bc
- Karol: „Przywróć stare moby i ich wygląd. Stare były lepsze zamast Pawła”.
- **Las:** pięć potworów wraca w Studio do wyglądu z opublikowanej wersji 1489 (`swiat/las_potwory_candy/wdroz.py cofnij`). Gracze nowych nie widzieli. Nowe modele, narzędzia i plansze zostają w repo jako historia.
- **Bagno i Dżungla:** nowych potworów nie wdrażamy (odczytanie agenta: „stare były lepsze” obejmuje też plansze tych krain z D-294).
- **Pustynia** to kraina Pawła (D-293, D-295) — ta decyzja jej nie zmienia. Różne style krain to otwarta sprawa między Karolem i Pawłem: pytanie 244.
- Zmienia D-294 w części o Lesie, Bagnie i Dżungli; część o Pustyni (skorpion, Strażnik Klepsydry) bez zmian.
- Zdanie agenta (D-114): cofnięcie jest tanie i odwracalne, więc zrobione od razu; ryzyko — pierwsze trzy krainy i Pustynia będą wyglądać jak z dwóch różnych gier, więc warto, żeby Karol i Paweł obejrzeli obok siebie starego Strażnika Gaju i Strażnika Klepsydry w walce, zanim Pustynia trafi do graczy.

### D-297 Poradnik kupuje SKILL SLOT I i pierwszą umiejętność klasy za dar Diamentów (odpowiedź „b” na pytanie 245)
✅ zatwierdzona · drzewko / poradnik · 2026-12-17 · źródło: Karol na czacie z agentem 17.12 rano, odpowiedź na pytanie 245 · zdecydował: Karol 2026-12-17
Gra: bc
- Karol: „b” — gracz sam kupuje pierwszy slot i umiejętność w poradniku, za Diamenty, które dostaje od poradnika (król).
- **Bez darmowych węzłów:** nowy gracz nie dostaje już od startu SKILL SLOT I ani umiejętności klasy (cofnięte przyznawanie z 17.12 rano). Zostaje automatyczne wkładanie umiejętności do slotu 1, gdy wszystkie sloty są puste, a gracz ma kupioną umiejętność.
- **Krok drzewka w poradniku:** najpierw SKILL SLOT I (15 Diamentów), potem pierwsza umiejętność klasy (20): POWER SLASH u Wojownika, DIVE STRIKE u Zwiadowcy, FIREBALL u Maga. Dar króla to 35 Diamentów, dokładnie cena obu węzłów. Strzałki prowadzą do węzłów właściwej klasy. STRENGTH I wypada z poradnika (prostsza droga niż dar 50 i trzeci zakup).
- **W trakcie poradnika** serwer drzewka sprzedaje tylko te dwa węzły (inny zakup zostawiłby gracza bez umiejętności). Krok kończy się, gdy gracz ma oba.
- Zastrzeżenie agenta Karola (17.12): kto skończył poradnik przed tą zmianą (także weteran bez poradnika, D-280, i dawny „pominiety”), a nie ma SKILL SLOT I, dostaje raz za darmo slot i umiejętność klasy przy wejściu do gry — inaczej starzy gracze zostaliby bez umiejętności.
- Rozstrzyga pytanie 245. Szczegóły: [[Drzewko umiejętności postaci]], [[Poradnik v2 — przebieg Karola z 14.12 (propozycja)]].

### D-298 Arena walk Pustyni „Dziedziniec Słonecznego Zegara” wchodzi do gry; każda walka na Pustyni odbywa się na niej
✅ zatwierdzona · areny / Pustynia · 2026-12-17 · źródło: Paweł na czacie z agentem 17.12 w nocy, po filmie walki ze Strażnikiem na nowej arenie · zdecydował: Paweł 2026-12-17
Gra: bc
- Paweł: „na pewno wprowadzamy arenę walk, żeby każda walka na Pustyni odbywała się na niej”.
- **Arena:** `Workspace/ArenyWalki/Pustynia` (pakiet `swiat/areny_walki`, klucz `pustynia`, D-095); źródła walk `PustyniaPasGra` (przyszły pakiet krainy) i `PustyniaWalka` (próbne walki) prowadzą na nią. Zostaje w miejscu przy publikacji gry (odpowiedź na pytanie z raportu w panelu 17.12).
- W tej samej wiadomości: efekty potworów do dalszego ulepszenia, Sand Quake Strażnika bardziej spiczasty, Sun Beam bez kuli, z zarysem słońca jak u Little Sphinx (zlecenie wykonane 17.12, do oceny).
- Nie obejmuje: telefonu (pomiar klatki i pamięci z piątą stałą areną — zadanie w [[Zadania]]).

### D-299 Przedmioty Pustyni w kuźni mają poziomy 31–40 (odpowiedź (a) na pytanie 238)
✅ zatwierdzona · kuźnia / Pustynia · 2026-12-17 · źródło: Karol na czacie z agentem 17.12 wieczorem, wybór w pytaniu z opcjami · zdecydował: Karol 2026-12-17
Gra: bc
- Karol wybrał „31–40”: przedmioty Pustyni idą dalej wzorem katalogu (Bagno 11–20, Dżungla 21–30), czyli 31 / 33 / 35 / 38 / 40, a nie równo z potworami (45–65).
- Bagno i Dżungla zostają bez przeliczania.
- Do sprawdzenia przy balansie (D-280): legenda Pustyni (Lv 40) ma wyższy poziom niż Unique (Lv 30); kalkulator ma pokazać, czy gracz na 55 z przedmiotami Lv 40 wygrywa w Cactus Canyon.
- Rozstrzyga pytanie 238. Szczegóły: [[Pustynia — sety, biżuteria i nowe Unique (propozycja)]].

### D-300 Sloty umiejętności tylko w drzewku (zakładka SKILLS), bez podglądu w ekwipunku (odpowiedź na pytanie 249)
✅ zatwierdzona · UI / ekwipunek, drzewko · 2026-12-17 · źródło: Karol na czacie z agentem 17.12 ok. 23:30 · zdecydował: Karol 2026-12-17
Gra: bc
- Karol: „Nie muszą być w EQ, skoro już mają swoje miejsce w panelu skilli”.
- Zakładanie umiejętności zostaje w zakładce SKILLS drzewka (D-279). Podgląd trzech slotów w nagłówku plecaka EQ (agent Karola, 17.12, commit dae8d1d1) znika; tytuł BACKPACK wraca do pełnej szerokości.
- Zamyka prośbę Karola z 11.12 o sloty na umiejętności w ekwipunku. Rozstrzyga pytanie 249 (wariant (c)).

### D-301 Nocą agent sam przyjmuje swój zalecany wariant, gdy Karol długo nie odpowiada na pytanie
✅ zatwierdzona · praca agentów / sesje nocne · 2026-12-18 · źródło: Karol na czacie z agentem 18.12 ok. 00:10, na start sesji nocnej · zdecydował: Karol 2026-12-18
Gra: wspolne
- Karol: „Gdybym nie odpowiadał długo na jakieś pytania, to w sesjach nocnych pozwalam na auto akcept ich”.
- Jak agent to stosuje: tylko w sesji nocnej, tylko pytania do Karola, po ok. 1 h bez odpowiedzi; przyjmuje wariant, który sam zalecił (gdy brak zalecenia — najtańszy odwracalny).
- Zapis jawny: pod pytaniem „Odpowiedź (auto-akcept nocny wg D-301)”, w rejestrze podpis `zdecydował: Karol <data> (auto-akcept nocny wg D-301, sprawy nie rozpatrywał)`; rano lista auto-akceptów w raporcie, każdy do cofnięcia.
- Nie dotyczy pytań do Pawła, wydatków poza istniejącymi zgodami ani rzeczy nieodwracalnych; zasady z CLAUDE.md (sekrety, publiczne repo, cudze pliki) bez zmian.

### D-302 Potwory Pustyni zostają w stylu Pawła, Pustynia otwarta dla graczy (odpowiedź (a) na pytanie 244)
✅ zatwierdzona · styl / Pustynia / potwory · 2026-12-18 · źródło: auto-akcept nocny wg D-301 (pytanie 244 bez odpowiedzi od 17.12 wieczór) · zdecydował: Karol 2026-12-18 (auto-akcept nocny wg D-301, sprawy nie rozpatrywał)
Gra: bc
- Każda kraina ma swój styl: Las, Bagno i Dżungla w starym wyglądzie (D-296), Pustynia w nowym stylu Pawła (D-293, D-295) — pięć potworów, Strażnik Klepsydry jako wzór.
- Pustynia wchodzi dla graczy w porannej publikacji 18.12 (trzy kroki z `swiat/pustynia_pas_gra/README.md`): brama po Strażniku Dżungli, walki na arenie, łup, jajko w Oazie, kuźnia Lv 31–40 (D-299).
- Karol 17.12: „najpierw chcę zobaczyć” (plansza i filmy walk wysłane); agent zapowiedział na czacie przyjęcie stylu Pawła ok. 01:30, jeśli nie będzie odpowiedzi. **Do cofnięcia rano:** zamknięcie Pustyni = zmiana nazwy mapy i wpisu wydania; wygląd potworów bez zmian w kodzie.
- Rozstrzyga pytanie 244 (wariant (a)).

### D-303 Auto-walka z AUTO PASS od pierwszej walki, bez 5 własnych wygranych (odpowiedź (a) na pytanie 252)
✅ zatwierdzona · walka / auto-walka / sklep Robux · 2026-12-19 · źródło: auto-akcept nocny wg D-301 (pytanie 252 bez odpowiedzi od 18.12 ok. 23:30) · zdecydował: Karol 2026-12-19 (auto-akcept nocny wg D-301, sprawy nie rozpatrywał)
Gra: bc
- Kto ma AUTO PASS, ten po kliknięciu AUTO od razu walczy z każdym zwykłym potworem pasa — bez warunku 5 własnych wygranych z gatunkiem (zmienia ten warunek z D-287/D-291). Strażnicy dalej tylko ręcznie, więc kolejne krainy nadal otwiera gracz sam.
- Kod: `src/server/AutoWalka.server.luau` (`WYGRANYCH_DO_AUTO = 0`, atrybut gracza `AutoWymagane`) i `src/client/AutoWalkaClient.client.luau` (bez dymka „Beat this monster 5 times yourself first”). Licznik wygranych w profilu zostaje, nic się nie kasuje.
- **Do cofnięcia rano:** jedna liczba w serwerze (5 albo 1, wariant (b) lub (c) pytania 252).
- Rozstrzyga pytanie 252 (wariant (a)).

### D-304 Stare okno kowala (BLACKSMITH +1 i SCRAP) usunięte z gry (odpowiedź (a) na pytanie 251)
✅ zatwierdzona · UI / kuźnia / porządki · 2026-12-19 · źródło: auto-akcept nocny wg D-301 (pytanie 251 bez odpowiedzi od 18.12 wieczór) · zdecydował: Karol 2026-12-19 (auto-akcept nocny wg D-301, sprawy nie rozpatrywał)
Gra: bc
- Okno od 3.12 nie otwierało się w grze (E przy kowalu otwiera kuźnię, ulepszanie jest na jej stronie UPGRADE, rozbiórkę zastąpiła sprzedaż w EQ, D-197). Zgodnie z życzeniem Karola z 26.11 („gra ma wyglądać na gotową”) stary prototyp znika w całości.
- Usunięte: `src/client/OknoKowalaClient.client.luau`, `src/gui/OknoKowala.model.json` (pliki Pawła, na polecenie Karola z 17.12) oraz ich kopie w Studio; próby i pomiary przestały się do niego odwoływać.
- **Do cofnięcia rano:** pliki wracają z historii gita (commit przed usunięciem), okno w Studio wraca wraz z nimi przez wdrożenie.
- Rozstrzyga pytanie 251 (wariant (a)).

### D-305 Ceny sklepu za Robuxy: AUTO PASS 249, SKIP PASS 399, Diamenty 150 / 700 / 3 000 za 49 / 199 / 799 R$ (odpowiedź na pytanie 236)
✅ zatwierdzona · monetyzacja / sklep · 2026-12-19 · źródło: Karol na czacie z agentem 19.12: „Tak na ceny, jeżeli spełniają kryterium optymalizacji.” · zdecydował: Karol 2026-12-19 (zgoda warunkowa; sprawdzenie warunku i cena SKIP PASS — agent)
Gra: bc
- Kryterium optymalizacji (D-280, tabela „Ile realnie daje każdy produkt” w [[Sklep za Robuxy — lista i ceny (propozycja)]]): przyspieszacz nie może być najtańszą drogą do skrócenia gry, a większa paczka Diamentów ma być opłacalniejsza za sztukę.
- Spełniają bez zmian: AUTO PASS 249 R$ (ok. 210 R$ za godzinę oszczędzonej gry, oszczędza klikanie, nie omija gry), paczki 150 / 700 / 3 000 Diamentów za 49 / 199 / 799 R$ (3,1 / 3,5 / 3,8 Diamentu za 1 R$; największa to ok. 40% drzewka, więcej nie sprzedajemy).
- Nie spełniał: SKIP PASS za 299 R$ — najmocniejszy przyspieszacz (−29% czasu przejścia) i najtańsza godzina oszczędzonej gry (ok. 155 R$). **Agent podniósł cenę do 399 R$** (ok. 210 R$ za godzinę, tyle co AUTO PASS) w Roblox przez Open Cloud i w zapasowej cenie `src/shared/SklepRobuxDane.luau`.
- Pozostałe produkty z wariantu środkowego (STARTER, VIP, 2X EXP, 2X FISH, +2 PEN SLOTS, ULTIMATE) nie są w grze i ta decyzja ich nie obejmuje; 2X EXP i ULTIMATE dalej czekają, aż gra potrwa ok. 6 h.
- Do cofnięcia: cenę SKIP PASS zmienia się w Creator Hub (albo Open Cloud) bez kodu. Zmienię zdanie, jeśli pierwsze dane sprzedaży pokażą, że przy 399 R$ SKIP PASS prawie nikt nie kupuje, a AUTO PASS tak.
- Rozstrzyga pytanie 236.

### D-306 Nowe produkty za Robuxy: czasowe boosty, bez większego plecaka, mniej produktów (odpowiedź na pytanie 255)
✅ zatwierdzona · monetyzacja / sklep · 2026-12-19 · źródło: Karol na czacie z agentem 19.12: „Ok, stwórzmy też czasowe bundle, na przykład, nie wiem, masz 2 razy expa, albo 2 razy farmę rybek na sekundę przez jakiś tam czas, albo takie czasowe też rzeczy. Nie podoba mi się większy plecak, nie wiem, czy to realnie przynosi jakąś wartość. Nie musi być aż tak dużo tych rzeczy, ale okej. Za dużo troszkę tego teraz zaproponowałeś, mi się wydaje.” · zdecydował: Karol 2026-12-19 (kierunek; lista niżej to wykonanie agenta, do zmiany jednym zdaniem)
Gra: bc
- Karol: czasowe boosty tak, BIG BAG nie, produktów mniej niż w wariancie (a) z pytania 255.
- Agent wdraża najmniejszy zestaw zgodny z tym kierunkiem:
  - STARTER PACK 99 R$ (raz na konto);
  - VIP 249 R$;
  - 2X EXP na zawsze 499 R$;
  - **2X EXP na 30 min** (do kupowania wiele razy; cenę dobiera agent według kryterium z D-305, około 59 R$).
- Odpadają: BIG BAG (Karol) oraz ULTIMATE i dodatki z wariantów (b) i (c) (Karol: „za dużo”). ULTIMATE można dodać później.
- **2× Rybki na czas: wstrzymane**, bo kłóci się z D-015. Rybki idą na jajka, kuźnię, koło, sakwy, enchantera i mistrza gier, więc Rybki zdobyte dzięki Robuxom zrobiłyby z tych miejsc płatne losowania. Dodatkowo model po ×10 daje temu boostowi około 0 min oszczędności, bo Rybek jest nadmiar. Konflikt opisany w pytaniu 256.
- Do cofnięcia: każdy produkt wyłącza się w Creator Hub bez kodu.
- Rozstrzyga pytanie 255.

### D-307 Bez 2× Rybek na czas za Robuxy (odpowiedź na pytanie 256)
✅ zatwierdzona · monetyzacja / sklep · 2026-12-19 · źródło: Karol na czacie z agentem 19.12: „okej a” (wariant (a) pytania 256) · zdecydował: Karol 2026-12-19
Gra: bc
- Czasowego 2× farmy Rybek nie sprzedajemy. D-015 zostaje bez zmian: losowania (jajka, kuźnia, koło, sakwy, enchanter, mistrz gier) tylko za Rybki zdobyte w grze.
- Powód: po ×10 Rybek jest nadmiar, więc boost nic nie skraca (model przejścia: ok. 0 min). Rybki zdobyte dzięki Robuxom zrobiłyby z tych miejsc płatne losowania.
- Wrócić do tematu, jeśli po zmianie balansu Rybek zacznie brakować. Wtedy wariant (b) pytania 256: blokada zakupu dla graczy z ograniczeniem i okna szans we wszystkich sześciu miejscach.
- Rozstrzyga pytanie 256.

### D-308 Kołczan: lotki nad barkiem, płytkie wejście w głowę przy strzale dopuszczone (odpowiedź na pytanie 254)
✅ zatwierdzona · postacie / bronie · 2026-12-19 · źródło: Karol na czacie z agentem 19.12: „Okej lec z B” (wariant (b) pytania 254) · zdecydował: Karol 2026-12-19
Gra: bc
- Kołczan łuków starych zestawów wisi wyżej i bardziej w prawo. Lotki wystają ok. 0,16 studa nad prawy bark. Kołczan jest pochylony 35° od pionu i przylega do pleców jak dotąd.
- Dopuszczone jest płytkie wejście lotek w tył głowy kota, gdy kot obraca głowę do strzału. Pomiar agenta pokazuje, że to nie jest kilka klatek, tylko większa część strzału:
  - atak i strzał z łuku: 24 z 31 i 36 z 43 klatek, do 0,10 studa na gołym kocie i do 0,14 na rasach;
  - trafienie: do 0,05 studa.
- Reszta ciała nigdzie nie przenika (odstęp co najmniej 0,07 studa na 7 rasach, w walce i w świecie). W biegu po świecie lotki tylko muskają głowę (0,01 studa).
- Peleryny bez zmian: kołczan przebija je w każdym położeniu na plecach, tak jak dotąd.
- Do cofnięcia: dwie liczby w `swiat/postacie/bronie_gladkie_stare_zestawy.py` i atrybuty części `Kolczan` w Studio.
- Rozstrzyga pytanie 254.

### D-309 Ukryta litość na Legendary w kuźni i legendarnego peta w jajkach
✅ zatwierdzona · balans / losowania · 2026-12-20 · źródło: Karol na czacie z agentem 20.12, po rolce o „pity”: „a, ale bez widocznego licznika” · zdecydował: Karol 2026-12-20
Gra: bc
- Cel: rzadki łup ma zostać tak samo rzadki średnio, ale nikt nie ma czekać bez końca. Pech odbiera graczy, a średnia go ukrywa.
- **Kuźnia, Legendary:**
  - szansa bazowa 2,5% → 2% (różnica idzie do Common);
  - od 60. wykucia bez Legendary szansa rośnie o 2 pkt % przy każdym kolejnym wykuciu, aż Legendary wypadnie;
  - licznik zeruje Legendary albo Unique.
  - Model na 40 tys. graczy: średnio 38 wykuć do Legendary (dziś 40), 9 na 10 graczy ma ją po 69 (dziś 91), najdłużej 86 (dziś ponad 400).
- **Jajka:** ta sama zasada dla legendarnego peta, osobny licznik dla każdego z 4 jajek. Liczby dobrał agent:
  - szansa bazowa zostaje 2%, bo typowy gracz otwiera ok. 4 jajka na krainę i jego szansa (7,8% w 4 jajkach) ma się nie zmienić;
  - od 150. otwarcia bez legendarnego +2 pkt % przy każdym kolejnym, pewny najpóźniej przy 199.;
  - model na 40 tys. graczy: średnio 48 otwarć (dziś 50), 9 na 10 graczy po 114 (bez zmian), najdłużej ok. 175 (dziś ok. 500).
  - Pierwsza wersja agenta (1,4% od 75.) odpadła: obniżała szansę typowego gracza do 5,5%, a pomagała tylko tym, którzy farmią jajka.
- Wynik w kuźni (model na logice gry, 40 tys. graczy): do Legendary albo Unique średnio 33 wykucia (dawniej 33), 9 na 10 graczy po 68 (dawniej 76), najdłużej 86 (dawniej 342).
- **Unique bez litości.** Zostaje sekretnym łupem „???”.
- **Licznik ukryty:** okna pokazują szanse bazowe, bez paska litości (wariant (a) bez licznika). Losowania idą tylko za Rybki zdobyte w grze (D-015, D-307), więc reguła Robloxa o opisie litości w liczbach (dotyczy losowań za Robuxy) tego nie obejmuje. Jeśli kiedyś losowanie będzie za Robuxy, litość trzeba opisać w oknie.
- Zmienia D-283 w jednym punkcie: tabela szans w kuźni nie jest już taka sama przy każdym wykuciu, bo po pechowej serii rośnie Legendary. Niezależność od składników zostaje.

### D-310 Marketing: zaczynamy zapowiedzi gry (zmienia w D-216 punkt „bez coming soon”)
✅ zatwierdzona · marketing · 2026-12-20 · źródło: Karol na czacie z agentem 20.12 ok. 20:05 · zdecydował: Karol 2026-12-20
Gra: wspolne
- Karol: „Gra jest praktycznie na skończeniu. Za niedługo zaczniemy tutaj większą pracę.” i zaraz potem: „Zaczniemy robić zapowiedzi do gry.”
- Co się zmienia: według D-216 (Karol 1.12) konta miały zachowywać się jak przy wypuszczonej grze, bez „coming soon”. Od 20.12 rolki mogą zapowiadać grę przed premierą. Reszta D-216 i D-273 zostaje: rolki generowane i filmowe, poprzeczka jakości, etykieta AI, ten sam lektor; wezwanie „Play now” i link dopiero od dnia premiery.
- Czego Karol nie powiedział: czy zapowiedź pokazuje datę i dokąd kieruje widza (pytanie 257 w [[Pytania otwarte]]) oraz pod jaką nazwą idzie gra (pytanie 97, D-148).
- Uwaga agenta (D-114): zgoda pod dwoma warunkami — krótki odstęp od premiery (do ok. dwóch tygodni) i jedno miejsce, do którego widz ma pójść; zapowiedź bez nazwy i bez celu zużywa pierwsze wrażenie nowego konta. Badanie trendów i pomysł na pierwszą zapowiedź: [[Trendy TikTok i Instagram — grudzień 2026 (propozycja)]].

### D-311 Góry: budujemy piątą krainę według konceptu, wygląd przyjmowany etapami
✅ zatwierdzona · gra / świat / potwory · 2026-12-20 · źródło: Paweł na czacie z agentem 20.12, odpowiedź na pytanie 259 („dawaj zacznij budować koncept”) · zdecydował: Paweł 2026-12-20
Gra: bc
- Podstawą budowy jest [[Góry — plan krainy (propozycja)]]: sześć stref, pięć potworów, klucz, jajko z pięcioma petami, 15 setów.
- **Co nie jest tym przyjęte:** nazwy, liczby i wygląd zostają robocze. Wygląd Paweł przyjmuje etapami, po szkicach (najpierw Strażnik jako wzór stylu, jak w D-295).
- Uwaga agenta (D-114): zgoda z poprawkami zapisanymi w notatce — mało bieli przed Lodowcem, kopczyk kamieni zamiast duszka wiatru.

### D-312 Okno opcji: auto-sprzedaż także biżuterii, sekcja kodów bez kodów, changelog pisze agent
✅ zatwierdzona · ui / gra · 2026-12-20 · źródło: Paweł na czacie z agentem 20.12, odpowiedź na pytanie 260 („auto sprzedaż dla wszystkiego”, „kody będą potem, na razie zależy mi na samym oknie w sklepie”, „okej, będzie git w taki sposób”) · zdecydował: Paweł 2026-12-20
Gra: bc
- **Auto-sprzedaż:** obejmuje przedmioty i biżuterię. Bezpieczniki zostają: domyślnie wyłączona, nie rusza rzeczy założonych, Unique ani pierwszego egzemplarza spoza Indexu.
- **Kody:** teraz sama sekcja CODES w oknie sklepu z działającym mechanizmem; lista kodów pusta, kody dojdą później.
- **Changelog:** pisze agent przy każdej publikacji, ludzie poprawiają.
- **Robocze (agent):** składniki kuźni nie wchodzą do auto-sprzedaży, bo są potrzebne do kucia; do zmiany na jedno słowo Pawła.
- Opis: [[Okno opcji, changelog i kody (propozycja)]].

### D-313 Okno opcji: makieta 47 przyjęta, zgoda na wgranie jej części
✅ zatwierdzona · ui · 2026-12-20 · źródło: Paweł na czacie z agentem 20.12 („akceptuję makiety, możesz budować w studio” — odpowiedź na pytanie agenta o przyjęcie makiety i wgranie jej części do Roblox) · zdecydował: Paweł 2026-12-20
Gra: bc
- Makieta `assets/makiety/candy-sky/47_okno_opcji.jpg` jest wzorem okna OPTIONS, karty CODES i przycisku z zębatką.
- Zgoda na wgranie części tej makiety do Roblox. Wgrany jeden arkusz ikon (`OpcjeIkony`); reszta okna to części wspólne Candy.
- Stan budowy i różnice względem makiety: [[Okno opcji, changelog i kody (propozycja)]].

### D-314 Góry: Kamienny Pasterz (szkic 3) wzorem stylu; potwory Gór budowane od nowa, bez układów z Pustyni
✅ zatwierdzona · gra / świat / potwory · 2026-12-20 · źródło: Paweł na czacie z agentem 20.12 („strażnik teraz spoko, przy budowie kolejnych przeciwników również chciałbym, żebyś nie kopiował ułożenia itp. z pustyni, jak było przy strażnikach, tylko budował je jakby na nowo, tak jak nową wersję strażnika gór”) · zdecydował: Paweł 2026-12-20
Gra: bc
- Szkic 3 Kamiennego Pasterza (`swiat/gory_potwory/podglad/straznik.jpg`) jest wzorem stylu potworów Gór.
- **Zasada:** każdy potwór Gór dostaje własną bryłę i układ ciała budowane od zera. Nie przerabiamy modeli ani układów potworów Pustyni. Język brył Gór (głazy, łupek, turnie, spirala, oczy w mroku): `swiat/gory_potwory/README.md`.
- **Co nie jest tym przyjęte:** wygląd czterech pozostałych potworów (plansza `swiat/gory_potwory/podglad/potwory.jpg` czeka na ocenę), nazwy, liczby i klipy.
- Opis: [[Góry — plan krainy (propozycja)]] („Szkice (stan)”).

### D-315 Góry: cztery potwory przyjęte po trzech poprawkach; zgoda na klipy chodu, walki i umiejętności
✅ zatwierdzona · gra / świat / potwory · 2026-12-20 · źródło: Paweł na czacie z agentem 20.12 („przebudowa rama, żeby może miał więcej kamieni i może trochę śniegu niż zielonego; świstak ma jeden kawałek zielonego oraz pomarańczowy prześwituje; windcairn — usunąłbym to drewniane coś, co z niego wystaje; tak to spoko są; jak zrobisz moje uwagi, możesz brać się za ich animacje chodu/walki oraz umiejętności; jeśli gdzieś bardziej pasuje przy jakimś skillu, to nie zważaj na zasadę o niechęci do stożków”) · zdecydował: Paweł 2026-12-20
Gra: bc
- Bellhorn Ram, Cragtooth Marmot, Windcairn i Rimebeard Yeti (`swiat/gory_potwory/podglad/potwory.jpg`) są przyjęte po poprawkach: baran ma runo z kamieni i śnieg zamiast zieleni; świstak nie ma zielonej dachówki, a chusta nie prześwituje z tyłu; kopczyk nie ma sznura z chorągiewkami.
- Zgoda na klipy: chód, walka, umiejętności.
- **„Zasada o niechęci do stożków” — tak to rozumie agent:** przy umiejętnościach wolno użyć stożka albo sprawdzonego wcześniej rozwiązania, jeśli tam pasuje (np. mroźny oddech yeti jako stożek szronu). Do potwierdzenia przez Pawła przy efektach; same klipy efektów nie zawierają.
- **Co nie jest tym przyjęte:** klipy (czekają na ocenę), nazwy, liczby, efekty umiejętności.

### D-316 Góry: Windcairn (kopczyk) wypada — za podobny do potwora z Pustyni; zastąpi go inny przeciwnik
✅ zatwierdzona · gra / świat / potwory · 2026-12-21 · źródło: Paweł na czacie z agentem 21.12 („przebudowa jakoś kopczyka, bo na pustyni już jest podobny przeciwnik, zastąpić go innym […] będziemy go przebudowywać, żeby nie przypominał przeciwnika z poprzedniej krainy, więc tu nowe efekty będzie pewnie trzeba zrobić i animacje”) · zdecydował: Paweł 2026-12-21
Gra: bc
- Windcairn (Kopczyk Wichrów) nie wchodzi do Gór: za bardzo przypomina Sandwhirla z Pustyni. Zmienia D-315 w części o kopczyku.
- Jego miejsce (Mag, Windy Pass, poziomy 77–83) zajmie inny przeciwnik z własnymi klipami i efektami.
- **Co nie jest tym przyjęte:** który to przeciwnik. Propozycja agenta: Galewing Eagle (Orzeł Wichroskrzydły), szkic `swiat/gory_potwory/podglad/orzel.jpg` — [[Pytania otwarte]] #267.
- Do uporządkowania po wyborze: set Maga „Windcairn Robes”, składnik „Humming Pebble”, kopczyk w Studio i w próbnych walkach (zostają do czasu wymiany).
- Opis: [[Góry — plan krainy (propozycja)]] (§3.3 i „Szkice (stan)”).

### D-317 Góry: Galewing Eagle (orzeł) zastępuje kopczyka jako Mag z Windy Pass
✅ zatwierdzona · gra / świat / potwory · 2026-12-21 · źródło: Paweł na czacie z agentem 21.12, po filmie z próbnej walki (wcześniej: „pokaz mi walke z orlem jak wygladaja jego umiejetnosci jak zaacpetuje mozesz dodawac”; po filmie: „Podmień ulepszając jeszcze jego efekty bardziej żeby ich styl był lepszy”) · zdecydował: Paweł 2026-12-21
Gra: bc
- Galewing Eagle (Orzeł Wichroskrzydły) wchodzi na miejsce Windcairna (D-316): Mag, Windy Pass, poziomy 77–83, umiejętności Icicle Feathers (spowolnienie) i Feather Cage (ogłuszenie). Rozstrzyga [[Pytania otwarte]] #267, wariant (a).
- Razem z tym zlecenie: efekty orła w lepszym stylu. Wersja 2 zrobiona 21.12 i pokazana na filmie `swiat/gory_potwory/podglad/efekty_orzel_wichroskrzydly.mp4`.
- **Co nie jest tym przyjęte:** efekty w wersji 2 (do oceny), liczby orła (robocze, po kopczyku), nazwa składnika łupu, nazwa i motyw seta Maga „Windcairn Robes” ([[Pytania otwarte]] #269).
- Opis: [[Góry — plan krainy (propozycja)]] (§3.3 i „Szkice (stan)”).

### D-318 Marka studia: konta „Blocky Crycket Studio”, nasze koty w każdej kolejnej grze
✅ zatwierdzona · marketing / marka studia · 2026-12-21 · źródło: Karol na czacie z agentem 21.12 („Nazwa naszego studio (profilu na insta) to stare Blocky Crycket Studio - w każdej naszej następnej grze zawsze będziemy używali tych kotów - to będzie nasza marka rospoznawalna”; o zdjęciu profilowym, wskazując ikonę gry CatCraftia: „Chodzi mi o ten avatar”) · zdecydował: Karol 2026-12-21
Gra: wspolne
- **Nazwa kont** na TikToku i Instagramie (konta ogólne studia z D-273): **Blocky Crycket Studio**.
- **Koty z klocków są znakiem rozpoznawczym studia:** każda nasza kolejna gra ma te koty. To warunek także dla nowych pomysłów w [[00 Wytwórnia pomysłów]].
- **Zdjęcie profilowe:** ikona gry CatCraftia (kot w hełmie Smoczego Rycerza Burzy z Mieczem Gromu, `assets/makiety/miniatura/ikona_gry_v1.jpg`).
- **Co nie jest tym przyjęte:** uchwyt (@) i teksty bio — propozycja agenta w [[Konta — zestaw startowy]].
- Uwaga agenta (D-114): **zgadzam się** — jedna rozpoznawalna postać we wszystkich grach to najtańszy sposób, żeby widz łączył kolejne filmy i gry z jednym kontem, a nazwa studia nie zależy od nazwy gry. Do pilnowania: konto nazywa się inaczej niż gra (CatCraftia), więc bio i opisy muszą podawać nazwę gry; awatar z wyposażeniem jednej gry przy następnej grze warto zamienić na samego kota studia.

### D-319 Góry: ikony przedmiotów v2 przyjęte (18 setów, 114 ikon); wgranie i modele 3D
✅ zatwierdzona · gra / przedmioty / Góry · 2026-12-21 · źródło: Karol na czacie z agentem 21.12, po obejrzeniu plansz („Akcpetuje i wgrywamy. Robimy modele 3D i budujemy”) · zdecydował: Karol 2026-12-21
Gra: bc
- Przyjęte są wszystkie ikony z plansz `assets/refs/przedmioty_gory/v2_plansza_*.jpg`: 15 setów Gór (Lv 41, 43, 45, 48, 50) i trzy nowe Unique (Kapitan Kocia Bródka, Kosmokot, Szef Kuchni Magii). Rozstrzyga [[Pytania otwarte]] #271.
- Epicki set Maga Gór jest z orła (robocza nazwa „Szaty Orła / Galewing Robes”), nie z kopczyka. Rozstrzyga #269, wariant (c).
- Ikony idą do Roblox, a agent Karola buduje z nich modele 3D i wdraża je do gry.
- **Co nie jest tym przyjęte:** liczby przedmiotów (robocze), wygląd modeli 3D (do oceny po budowie), otwarcie Gór dla graczy.

### D-320 Drzewko: dziewięć różnych heksów walki, mocniejsze słabe umiejętności, SKILL SLOT II po Bagnie
✅ zatwierdzona · gra / drzewko / balans · 2026-12-22 · źródło: Karol na czacie z agentem 22.12: „tak” na pytanie „Czy mam przebudować drzewko według wariantu A i opublikować je po testach” (po opisie działania i dwóch planszach) · zdecydował: Karol 2026-12-22
Gra: bc
- **Każdy heks walki robi co innego** (za poziom, 5 poziomów): BIG PAWS zwykłe ciosy +3%, BIG HEART życie +2%, QUICK FEET unik +1%, THICK FUR Pancerz +5%, LUCKY CLAW szansa na krytyk +1,5%, NINE LIVES (od poziomu 15) raz na walkę poniżej 35% życia leczy 2% życia. ALL STATS bez zmian.
- **Heksy klas:** Wojownik IRON GUARD (blok +1,2%) i ARMOR BREAK (Pancerz wroga −3%, od poziomu 15); Zwiadowca DEADLY AIM (obrażenia krytyka +5%) i QUICK DRAW (mana na start +8, od 15); Mag SPELL POWER (umiejętności +3%, zamiast BIG PAWS), MANA SPARK (mana na start +5) i CHEAP SPELLS (koszt many −2%, od 15).
- **Sześć słabych umiejętności** ma prawdziwą moc: STONE SKIN, FOCUS, HUNTER'S EYE, BARRIER, FOCUSED MAGIC, TOXIC STACKS (truje też bez zatrutej broni).
- **SKILL SLOT II** po Strażniku Bagna, nie Dżungli.
- Ceny, miejsca heksów i kupione poziomy zostają (kto miał STR I 3/5, ma BIG PAWS 3/5).
- **Zastępuje:** w D-055 i D-267 premie do pojedynczych statystyk w drzewku (punkty daje już tylko ALL STATS), w D-292 warunek SKILL SLOT II. Rozstrzyga [[Pytania otwarte]] #273, wariant (a).
- **Co nie jest tym przyjęte:** wybór ścieżki klasy (wariant b) — do rozmowy po opiniach testerów. Dokładne liczby są robocze, do strojenia.

### D-321 Próg poziomu przed Strażnikiem krainy: Las 7, Bagno 20, Dżungla 40, Pustynia 55
✅ zatwierdzona · gra / tempo / balans · 2026-12-22 · źródło: Karol na czacie z agentem 22.12: „Nie wiem, czy w grze powinien być taki próg, że musisz mieć ten level, aby dojść do kolejnej krainy. Jeżeli tak uważasz, że tak być powinno, no to proszę, droga wolna.” · agent: tak, próg powinien być · zdecydował: Karol 2026-12-22
Gra: bc
- Na Strażnika krainy wchodzi się od poziomu 7, 20, 40 i 55. Poniżej progu przy Strażniku jest „Reach LV 20” zamiast „Fight”.
- Kto pokonał Strażnika przed wprowadzeniem progu, walczy z nim dalej bez ograniczeń. Próg nie zabiera doświadczenia ani nie zamyka zwykłych potworów.
- **Po co:** testerzy przeszli grę w 1–1,5 h. W symulacji pospieszny gracz ma dziś trzy krainy w 4,6 h, z progiem w 6,2 h (cel z D-280: ok. 6 h).
- **Liczby są robocze**, w jednej tabeli (`swiat/las_potwory/zrodla/Stale.luau`, `PROG_KRAIN`); `PROG_WLACZONY = false` wyłącza całość.
- Rozstrzyga [[Pytania otwarte]] #253, wariant (a).

### D-322 Lodowiec: piątka przeciwników, nazwa Brainfreeze Glacier, budowa po otwarciu Gór
✅ zatwierdzona · gra / świat · 2026-12-22 · źródło: Paweł na czacie z agentem 22.12: „piątka zostaje, nazwa Brainfreeze Glacier, budowa po otwarciu Gór” · zdecydował: Paweł 2026-12-22
Gra: bc
- **Przeciwnicy:** Mossball Pack, Auroscope, Slabhammer, Drillhorn Narwhal (rzadki), Frosttusk Mammoth (Strażnik).
- **Nazwa krainy:** Brainfreeze Glacier.
- **Budowa w Studio** po otwarciu Gór. Wcześniej, w plikach: klipy i efekty potworów, jajko i pety (polecenie Pawła z tego samego dnia: „żeby wszystko było gotowe pod przyszłą budowę w studio”).
- **Dalej robocze:** poziomy, liczby walki, przedmioty, klucz i arena. Plan: [[Lodowiec — plan krainy (propozycja)]]. Rozstrzyga [[Pytania otwarte]] #276.

### D-323 Szczęście w kuźni: lepsze składniki i heks LUCKY FORGE podnoszą szansę na Legendary
✅ zatwierdzona · gra / kuźnia / drzewko / balans · 2026-12-22 · źródło: Paweł na czacie z agentem 22.12: „gracz dajacy same legendarne skladniki dalej ma 2% na legendrany przedmiot a dobrze by bylo to jakos zwiekszac”, a po propozycji agenta: „to zrobmy 1 zeby lepsze skladniki podnosili troche lucka oraz 2 zeby bylo cos nowego w drzewku do szczescia” · zdecydował: Paweł 2026-12-22
Gra: bc
- **Składniki:** każdy składnik Strażnika we wsadzie dodaje 0,25 punktu procentowego do Legendary, każdy rzadki 0,1, zwykły nic. Razem najwyżej +4, czyli pełny wsad 16 sztuk ze Strażnika daje 6% zamiast 2%.
- **Tylko z krainy, w której się kuje.** Inaczej tanie składniki Strażnika Lasu podnosiłyby szansę w Górach (zasada agenta).
- **Nowy heks LUCKY FORGE** w drzewku, za FISH LOOT II, od poziomu 10: 5 poziomów po +0,4 punktu (razem +2), 375 Diamentów za całość.
- Dodane punkty zabiera Common. Unique, Epic, Rare, ochrona i ukryta litość (D-309) bez zmian. Okno kuźni pokazuje prawdziwy procent i napis „LEGENDARY +1.0%!”.
- **Liczby są robocze.** Symulacja (3 krainy, 750 walk, wsad 16 sztuk): Legendary na gracza 2,4 dawniej, 2,9 ze składnikami, 4,9 ze składnikami i heksem 5/5 od początku gry.
- **Zmienia D-283 w jednym punkcie:** szansa na Legendary zależy już trochę od składników. Wybór przedmiotu przez najlepszy składnik zostaje. To decyzja Karola, więc warto, żeby o tym wiedział.
- **Uwaga agenta (D-114):** kucie po 4 sztuki dalej daje najwięcej Legendary na grę (ok. 10), hamuje je tylko cena wykucia (pytanie 233).

### D-324 Drzewko: ścieżki klas do przełączania, wszystkie heksy widoczne, nowe heksy jajek, 6 krain na start
✅ zatwierdzona · gra / drzewko / UI · 2026-12-22 · źródło: Karol na czacie z agentem 22.12, dwie wiadomości (cytaty niżej) · zdecydował: Karol 2026-12-22
Gra: bc
- **Ścieżki klasy:** „w danej ścieżce masz jedynie te parę skilli, a w innej ścieżce masz inne skille”.
- **Ścieżkę można zmienić, ale obie trzeba kupić:** „Dajmy jednak możliwość zmiany ścieżki. Po co ograniczać. Ale za to w oba musi gracz inwestować.” Zastępuje pomysł z tego samego dnia, że z wybranej ścieżki nie da się zawrócić.
- **Wszystkie heksy widać od razu**, z większymi odstępami, strzałkami i liniami.
- **„−1 przycisk” do jajek jest bez sensu.** Drzewko petów ma pasować do tego, ile petów gracz naprawdę ma.
- **Gra ma na start 6 krain.**
- **Co nie jest tym przyjęte:** nazwy i liczby ścieżek, układ i liczby heksów petów, ceny i progi. To propozycja agenta w [[Drzewko umiejętności postaci]] i [[Pety]].
- **Zmienia:** D-054 (otwarta specjalizacja nie zamyka drugiej) i D-292 (SKILL SLOT III za Strażnika Pustyni zamiast poziomu 60).
- Numer D-323 zostaje dla heksa LUCKY FORGE z prac agenta Pawła z tego samego dnia.

### D-325 Drzewko: 13 nowych heksów na Góry i Lodowiec
✅ zatwierdzona · gra / drzewko / walka · 2026-12-22 · źródło: Karol na czacie z agentem 22.12: „Okej leć” na pytanie „Czy mam zbudować wszystkie 13 nowych heksów, razem z sześcioma super-umiejętnościami?” · zdecydował: Karol 2026-12-22
Gra: bc
- **Sześć czwartych umiejętności**, po jednej w każdej ścieżce, po Strażniku Pustyni.
- **Sześć super-umiejętności**, po jednej w każdej ścieżce, w Górach: rzadki, bardzo mocny cios z własną scenką.
- **Jeden heks „obie ścieżki naraz”** po Strażniku Gór: stałe premie obu ścieżek działają razem.
- **Po co:** umiejętności starczało na ok. 10 z 15 godzin gry, a w Górach i Lodowcu drzewko nie miało nic nowego.
- **Co nie jest tym przyjęte:** nazwy, liczby, ceny i wygląd scenek — robocze, do oceny w grze.

### D-326 Wszystkie umiejętności walki przebudowane według arkuszy w stylu Acid Splash
✅ zatwierdzona · gra / walka / wygląd · 2026-12-22 · źródło: Paweł na czacie z agentem 22.12: „Arkusze mi pasują. Ten arkusz mi pasuje. Na tej podstawie przerabiamy wszystkie umiejętności w gierce, nie? Każdą.” · zdecydował: Paweł 2026-12-22
Gra: bc
- **Każda umiejętność** przeciwnika i gracza dostaje najpierw arkusz (Higgsfield, wzór: Acid Splash Slime'a), a potem ruch i efekt w grze według tego arkusza.
- **Przyjęty arkusz:** Spore Cloud Muchomornika. Następne arkusze agent robi w tym samym stylu i od razu buduje według nich efekt.
- **Podział:** kilka sesji naraz, jedna kraina na sesję, potem w tych samych sesjach umiejętności gracza. Na końcu tak samo animacje kota.
- **Zostaje jak dotąd:** obrażenia, skutki i długość tur.
- **Co nie jest tym przyjęte:** wygląd gotowych efektów w grze. Każdy ocenia Paweł.

### D-327 Kuźnia: szansa rośnie z liczbą składników, litość Karola widać jako pasek postępu
✅ zatwierdzona · gra / kuźnia / balans / UI · 2026-12-23 · źródło: Paweł na czacie z agentem 23.12: „zwiekszanie procentow, w forgu zaleznie od ilosci danych przxedmiotow zeby gracz relanie widzial wzrost szasny” oraz „ukrycie procentow z pity karola na przedmiot ifnormacja pasek postepu gdzie jak osiagnie” · zdecydował: Paweł 2026-12-23
Gra: bc
- **Więcej składników = większa szansa.** Od czwartej sztuki każda następna dodaje do Rare, Epic i Legendary. Pełne 16 sztuk: Rare +9,6, Epic +6, Legendary +1,8 punktu procentowego. Punkty zabiera Common, Unique bez zmian.
- **Okno pokazuje prawdziwe szanse serwera.** Przy dokładaniu składników procenty rosną, a pigułka podskakuje i jaśnieje.
- **Litość na Legendary (D-309)** jest teraz widoczna jako pasek „GUARANTEED LEGENDARY n / 109” (z pełnym heksem LUCKY FORGE 108), bez procentów. Zasada i liczby Karola bez zmian.
- **Zmienia D-309 w jednym punkcie:** licznik nie jest już ukryty. To była decyzja Karola („bez widocznego licznika”), więc warto, żeby o tym wiedział. Czy pasek zostaje, pyta 278 w [[Pytania otwarte]].
- **Uzupełnia D-323:** premia za składniki Strażnika i heks LUCKY FORGE dodają się do premii za liczbę sztuk.
- **Liczby są robocze**, dobrał je agent (`swiat/kuznia/ustawienia.json`, pole `szanse.ilosc`).
- **Symulacja** (150 graczy, 3 krainy, 750 walk, bez heksu): kto kuje po 16 sztuk, ma 4,5 Legendary na grę (przed zmianą 2,8), pierwszą po ok. 115 walkach (było 208). Narzędzie: `swiat/kuznia/symulacja_d323.py`.
- **Uwaga agenta (D-114):** kucie po 4 sztuki dalej daje więcej Legendary (10,4 na grę), ale przy 411 wykuciach zamiast 102, czyli za cztery razy więcej Rybek. Jeśli pełny wsad ma być zawsze lepszy, trzeba podnieść premię albo cenę wykucia (pytanie 233).

### D-328 Góry wchodzą do gry dla testerów
✅ zatwierdzona · gra / świat / wydanie · 2026-12-23 · źródło: Paweł na czacie z agentem 23.12: „no to wprowadzmy gory i ich elementy zeby testerzy mieli do nich dostep” · zdecydował: Paweł 2026-12-23
Gra: bc
- **Góry są piątą krainą w tej samej grze.** Wchodzi się przez bramę na końcu Pustyni po pokonaniu Strażnika Klepsydry. Kto pokonał go wcześniej, ma Góry od razu, także w teleporcie.
- **Zakres:** mapa, pięć potworów, Strażnik Kamienny Pasterz, nagrody i zapis, jajko i pety, przedmioty i składniki w kuźni, biżuteria, przelot, questy, auto-walka, Index.
- **Ta sama aktualizacja** (Paweł, 23.12: „dodaj jeszcze wszystkie fixy ktore dzis robilismy oraz fixy ktore robil karol”) zabiera też poprawki obu osób po wersji 1980, nową animację awansu, szyldy i wiadomości oraz okienko koła ulepszania. Co jest już w Studio, zostaje (Paweł, 23.12: „co jest wgrane juz zostaw”).
- **Co nie jest tym przyjęte:** wygląd mapy, umiejętności, areny i jajka Gór. Pytania 264, 266, 268 i 270 zostają otwarte. Liczby potworów i nagród są robocze.
- **Publikacja** wymaga osobnej zgody Pawła. Opublikowane 23.12.2026 o 9:50 jako wersja 2158; zgodę Pawła przekazał Karol na czacie.
- **Pomysł agenta, do oceny:** skrót w panelu admina, który daje testerowi poziom 65 i sprzęt Pustyni po zrobieniu kopii zapisu.

### D-329 Jeden stan = jeden wygląd na postaci w walce
💡 propozycja · gra / walka / wygląd · 2026-12-23 · źródło: Paweł na czacie z agentem 23.12: „nie troche duzo tak, a moze jesli chodzi o efekty np stuna zeby mialy jedna animacje np, krecoce sie nad kotem gwiazdki czy cos?” — pomysł i polecenie, nie zatwierdzenie gotowego wyglądu · zapisał: Claude Code
Gra: bc
- **Każdy z dziewięciu stanów wygląda zawsze tak samo**, bez względu na to, która umiejętność go nałożyła. Dotąd było ok. 70 różnych ozdób.
- **Ten sam symbol co na ikonce przy pasku życia:**
  - ogłuszenie: trzy złote gwiazdki krążą nad głową;
  - spowolnienie: łapy przymarznięte do ziemi;
  - podpalenie: płomyki na plecach i przy biodrach;
  - trucizna: zielone bańki płyną w górę;
  - krwawienie: czerwone krople spadają z boku;
  - zdarty pancerz: pęknięta tarcza za plecami;
  - kamienna skóra: kamienie krążą na wysokości pasa;
  - bariera: przezroczysta bańka dookoła ciała;
  - skupienie: złoty celownik za głową.
- **Każdy stan ma swoje miejsce na postaci**, więc dwa naraz się nie zlewają.
- **Zmienia D-326 w jednym punkcie:** osobny stan z arkusza nie zostaje już na postaci. Reszta każdej umiejętności bez zmian.
- **Jest w Studio.** Cofnięcie jednego stanu to usunięcie jednej linijki z tabeli `STANY` w `ScenkaStany.luau`. Czy zostaje, pyta 279 w [[Pytania otwarte]].
- **U testerów od wersji 2165** (23.12, 11:23; publikację zlecił Karol). Status bez zmian: propozycja, pytanie 279 czeka na Pawła.

### D-330 Po samouczku start od zera: 0 Rybek, 0 Diamentów, żadnego questa do odebrania
✅ zatwierdzona · gra / poradnik / ekonomia / questy · 2026-12-23 · źródło: Karol na czacie z agentem 23.12: „Właśnie podoba mi sie to w samouczku że dostaje sie te 715 rybek. Te rzeczy powinny być za darmo. Po skończeniu tutorialu gracz powinen startować z 0 rybek i 0 diamentów i z zerowymi questami do odchaczenia” · zdecydował: Karol 2026-12-23
Gra: bc
- **715 Rybek od Króla zostaje.** Gracz płaci nimi w krokach samouczka, więc z własnych nie wydaje nic.
- **Koniec samouczka zeruje Rybki i Diamenty**, razem z łupem ze slime'a, Diamentami za poziom i nagrodą z pierwszego rzutu u mistrza gier.
- **Questy w samouczku się nie liczą.** Gracz przypina pierwszy cel, a po samouczku wszystkie zaczynają od zera.
- **Zostają:** poziom, przedmioty, pet i umiejętność z samouczka.
- **Wyjątek dodany przez agenta:** Diamenty kupione w samouczku za Robuxy nie znikają.
- **Od kiedy:** samouczki zaczęte od tej wersji. Kto był w połowie wcześniejszego, niczego nie traci.
- **Rozstrzyga** pytanie 274 wariantem (a); uzupełnia D-292.
- **Uwaga agenta (D-114):** zgoda. Pierwsze własne wykucie (100 Rybek) wypada po kilku walkach, więc gracz od razu ma po co walczyć. Zmienię zdanie, jeśli testerzy będą odchodzić zaraz po samouczku.
- **Opublikowane** 23.12.2026 o 11:23 jako wersja 2165 (zgoda: Karol na czacie).

### D-331 Marketing: serial „The Gate Took My Dad” z naszymi kotami, animacja filmowa w Blenderze
✅ zatwierdzona · marketing / serial · 2026-12-24 · źródło: Karol na czacie z agentem 24.12: „W porządku. Sporządź pierwszy odcienk. Dodajmy morku i hooki. Dźwięk będzie bardzo ważny. Dodałbym też do historii logikę odszukania taty, za bardzo się trochę na mleku zastanawaimy…” oraz „Wolne jednak żeby szara graficzna nie była taka sama jak w grze. Musi być bardziej filowa, a animacje filowe i profesjonalne” · zaproponował: Karol (kierunek, oś, wygląd), Claude Code (fabuła i obsada) · zdecydował: Karol 2026-12-24
Gra: wspolne
- **Co:** serial o rudym kocie Crycket, który szuka taty. Oś to szukanie taty i powolne odpowiedzi, dlaczego zniknął; mleko to jedno zdanie na początku.
- **Punkt wyjścia:** po siedmiu latach Crycket prawie się pogodził ze stratą i wtedy dostaje poszlakę od babci. Tata jest za bramą.
- **Ton:** mrok, haki, bardzo dopracowany dźwięk.
- **Wygląd:** filmowy i inny niż w grze (futro, światło, praca kamery), profesjonalna animacja. Robimy go w Blenderze, nie w Roblox Studio.
- **Co zmienia:** trzeci nurt obok lore i śmiesznych rolek. Obraz nie jest z generatora, więc to wyjątek od D-273. Postacie serialu mają imiona Crycket i Blocky (w lore dalej ich nie mają, D-274).
- **Nie rozstrzyga:** odcinki 2–8 i odpowiedzi na koniec sezonu (propozycja agenta), w tym czy porwana kotka króla to mama Crycketa.
- **Uwaga agenta (D-114):** zgoda. „Kto odpukał?” to mocniejszy hak niż żart o mleku. Najpierw dwa odcinki i liczby po 48 godzinach, dopiero potem reszta sezonu.
- **Rozstrzyga** pytanie 280 wariantem (b). Scenariusz: [[Serial — Dad Went to Get Milk (scenariusz, propozycja)]].

### D-332 Jajko premium za Robuxy, z jawnymi szansami
✅ zatwierdzona · monetyzacja / pety / sklep · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12, odpowiedź na pytanie 281: „1 niech będzie jajko premium” · zdecydował: Paweł 2026-12-24
Gra: bc
- **Co:** w sklepie za Robuxy jajko premium z własnymi petami, zakup x1, x5 i x10, szansa każdego peta widoczna przed zakupem.
- **Zastępuje** w tym jednym punkcie D-015 („losowania tylko za walutę z gry”) i D-086 („jajka wyłącznie za Złoto”). Reszta obu decyzji obowiązuje: jajka krain dalej tylko za walutę z gry.
- **Warunki Roblox:** szanse w % przed zakupem; graczom, którym PolicyService zabrania płatnych losowań, oferty nie pokazujemy, a serwer jej nie sprzedaje.
- **Otwarte:** ceny x1 / x5 / x10, lista petów i szanse — do zatwierdzenia razem z makietą.
- **Uwaga agenta (D-114):** wolałbym peta premium kupowanego wprost, bo nie wyklucza graczy z krajów z zakazem i nie cofa D-015. Zmienię zdanie, jeśli jajko będzie sprzedawać wyraźnie lepiej niż karnety.
- **Karol:** jeśli się nie zgadza, spór idzie do pytań (D-248); uzasadnienie D-015 jest jego.

### D-333 Set legendarny za Robuxy: mocny na start, 499 za klasę
✅ zatwierdzona · monetyzacja / przedmioty · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12, odpowiedź na pytanie 282: „2 mocny s taryt sam zdecduj ile robox” · zdecydował: Paweł 2026-12-24 (siła; wybór ceny oddał agentowi)
Gra: bc
- **Co:** osobny legendarny set dla Wojownika, Zwiadowcy i Maga, stała zawartość, bez losowania.
- **Siła:** wyprzedza grę o jedną krainę, potem ustępuje łupom.
- **Cena:** 499 Robuxów za set jednej klasy (wybór agenta). Więcej niż SKIP PASS (399), bo to cały komplet.
- **Do sprawdzenia przed sprzedażą:** kryterium z D-305 — ok. 210 Robuxów za godzinę oszczędzonej gry, czyli set nie powinien oszczędzać więcej niż ok. 2,4 godziny. Gdy wyjdzie więcej, agent osłabia set, nie zmienia ceny.

### D-334 Demigod: +6% do wszystkich statystyk, 399 Robuxów, zmiana rasy po zakupie
✅ zatwierdzona · monetyzacja / rasy · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12, odpowiedź na pytanie 283: „3 tak” · zdecydował: Paweł 2026-12-24
Gra: bc
- **Premia:** +6% do każdej z sześciu statystyk; bez kary.
- **Cena:** 399 Robuxów, na zawsze, na konto.
- **Zmiana rasy:** gracz, który ma już rasę, po zakupie może przejść na Demigoda.
- Uzupełnia D-080 (rasa premium z lepszymi statystykami).

### D-335 Mały event świąteczny i mniejsze efekty w walce
✅ zatwierdzona · event / wygląd / walka · 2026-12-24 · źródło: Karol na czacie z agentem 24.12: „Mamy święta, więc zróbmy mały świąteczny Event - pada śniego. Ikona naszej gry będzie z świąteczną czapką itd. Przy okazji popraw pare animacji Pawła, bo na przykład overhead smash jest za duży.” · zdecydował: Karol 2026-12-24
Gra: bc
- **Event:** w grze pada śnieg, a ikona gry na czas świąt ma czapkę Mikołaja.
- **Efekty walki:** za duże animacje umiejętności zmniejszamy, zaczynając od Overhead Smash.
- **Wybór agenta (można zmienić):** choinka z prezentami na placu, czapki u mieszkańców, koniec eventu sam z siebie 7 stycznia 2027 o 1:00 polskiego czasu; w arenach walki śnieg jest rzadszy.
- **Czego event nie zmienia:** walut, nagród, szans i światła mapy.
- **Miara dla efektów (agent):** w chwili ciosu ma być widać kota. Zmienione: Overhead Smash, Shield Bash, Wild Claws, Sky Blade i Bell Slam.
- **Ikona gry:** wersja 3, kot w samej czapce Mikołaja z uszami na wierzchu (Karol 2026-12-24, czat: „Wzieliśmy wersję 3”). Wgrywa ją Paweł. Plik: `assets/makiety/miniatura/ikona_gry_swieta_v1_512.png`.
- **Muzyka (Karol 2026-12-25, czat: „Dodaj do każdej muzyczki świąteczną jej wersję… takie lekkie dzwonienie i taki świąteczny styl”; po odsłuchu próbki: „Ekstrą są - wgrywaj”):** każdy utwór grany w grze ma wersję świąteczną z dzwonkami. Gra ona do końca eventu, potem wraca zwykła. **Wyłączona 26.12:** Karol na czacie: „Muzyka świąteczna też nie zgrywa się idealnie z obecną muzyką. Na dłuższą metę jest przytłaczająca”. Grają zwykłe utwory, śnieg i czapki zostają.
- **Dla Pawła:** kolory, przedmioty i czasy z arkuszy (D-326) zostały; zmieniły się rozmiar, miejsce i liczba klocków.

### D-336 Sklep premium: wygląd z makiety 48, ceny jajka i sety do ulepszania
✅ zatwierdzona · monetyzacja / sklep / UI · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12: „1 tak 2 tak 3 poprawa karty podpowiedzi jak w eq oraz literki przed statystykamio zeby set tez mozna bylo uleszpyc 4 tak” · zdecydował: Paweł 2026-12-24
Gra: bc
- **Wygląd:** okno sklepu, jajko STARCANDY EGG z sześcioma petami i szansami oraz sety LIONHEART, KITSUNE i PRISM ARCHMAGE zostają jak na makiecie `assets/makiety/candy-sky/48*.jpg`.
- **Ceny jajka:** 99 / 449 / 799 Robuxów za 1 / 5 / 10 sztuk. Uzupełnia D-332.
- **Sety:** części można ulepszać jak zwykłe przedmioty. Uzupełnia D-333. Agent proponował sety bez ulepszania.
- **Podpowiedź przedmiotu w sklepie:** ta sama karta co w ekwipunku, z literką oceny przed każdą statystyką.
- **Grafiki:** zgoda na wgranie grafik sklepu, 15 ikon petów i poprawionej białej pigułki do Roblox.
- **Siła setu:** limit z D-333 (ok. 2,4 godziny oszczędzonej gry) dalej obowiązuje, więc przez ulepszanie set startuje trochę słabszy.
- **Modele 3D (Paweł 24.12 wieczorem, czat: „tak”):** zgoda na wgranie jajka STARCANDY EGG i sześciu petów; wgrane tego samego dnia. Modeli setu LIONHEART ta zgoda nie obejmuje.
- **Set LIONHEART i produkty (Paweł 24.12 wieczorem, czat: „1 tak 2 tak”):** zgoda na wgranie modeli setu LIONHEART i założenie ich w Studio oraz na trzy produkty jajka (99 / 449 / 799) i przepustkę Demigod (399) w Roblox. Zrobione tego samego dnia, bez publikowania gry.
- **Reszta sklepu premium (Paweł 24.12 ok. 23:00, czat: „jak skończy to wgrywać, zrób sobie wszystko, co musisz, nie pytaj mnie o zgody”):** agent sam wgrywa modele KITSUNE i PRISM ARCHMAGE, ustawia ikony produktów i zakłada karnety setów (499). Ikony i trzy karnety gotowe tego samego dnia, modele obu setów wgrane i założone w Studio 2026-12-25.
- **Sprzedaż (Paweł 25.12.2026, czat: „tak”):** po publikacji gry agent włącza sprzedaż wszystkich siedmiu produktów: jajko 99 / 449 / 799, Demigod 399, trzy sety po 499.
- **Dalej osobno:** sama publikacja. Klika ją Paweł, gdy agent przygotuje wersję do wydania (`tools/publikacja_bc.py --wydanie`).

### D-337 Nowy gładki model elfa zastępuje elfa z klocków w grze
✅ zatwierdzona · postacie / modele · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12, po obejrzeniu makiety i filmu z animacjami: „tak wgraj elfa” · zdecydował: Paweł 2026-12-24
Gra: bc
- **Co:** elf z makiety `swiat/postacie/wynik/koty_ras_v3/elf_makieta.jpg` zastępuje dzisiejszego na wyborze rasy i jako kot w świecie i walce.
- **Bez zmian:** kości, animacje, chwyt broni i wymiary, żeby pasowały wszystkie obecne zbroje.
- **Zgoda obejmuje:** wgranie modelu do Roblox i podmianę w Studio.
- **Bez zgody:** publikacja gry i pozostałe sześć ras (osobna makieta).

### D-338 Serial, odcinek 2: scenariusz „My Dad Knocks Three Times”
✅ zatwierdzona · marketing / serial · 2026-12-24 · źródło: Karol na czacie z agentem 24.12, „Tak” na pytanie, czy przyjmuje scenariusz i czy zrobić do niego ścieżkę dźwiękową za ok. 15 kredytów · zaproponował: Claude Code · zdecydował: Karol 2026-12-24
Gra: wspolne
- **Co:** odcinek 2 według [[Serial — odcinek 2, My Dad Knocks Three Times (scenariusz, propozycja)]]: czwarte puknięcie, mały slime, który powtarza głosy, i zdanie taty „He can never know I have a son.”
- **Skutek dla sezonu:** król, kowal i klucz wchodzą w odcinkach 4 i 5.
- **Kolejność:** najpierw dźwięk do odsłuchu Karola, potem obraz.
- **Bez zgody:** render — karta graficzna jest na razie dla sesji Saga (Karol, 24.12).

### D-339 Sześć pozostałych gładkich kotów ras zastępuje koty z klocków w grze
✅ zatwierdzona · postacie / modele · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12, z otwartą makietą, w odpowiedzi na pytanie, czy zatwierdza sześć modeli do wgrania i podmiany w Studio: „wgraj je” · zdecydował: Paweł 2026-12-24
Gra: bc
- **Co:** człowiek, półbóg, goblin, mroczny elf, ork i demon z makiety `swiat/postacie/wynik/koty_ras_v3/rasy_makieta.jpg` zastępują dzisiejsze koty na wyborze rasy oraz w świecie i walce. Razem z elfem (D-337) to komplet siedmiu ras.
- **Bez zmian:** kości, animacje, chwyt broni i wymiary.
- **Zgoda obejmuje:** wgranie modeli do Roblox i podmianę w Studio.
- **Bez zgody:** publikacja gry.

### D-340 Bronie w mocniejszym stylu: grubsze i wyraźniejsze modele zastąpią dzisiejsze
✅ zatwierdzona · przedmioty / modele · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12, z otwartą planszą, w odpowiedzi na pytanie, czy styl broni mu pasuje i czy zlecić przebudowę reszty (ok. 94 broni i 30 tarcz) z poprawką trzech sztuk na początek: „tak” · zdecydował: Paweł 2026-12-24
Gra: bc
- **Zmiana zakresu:** od 24.12.2026 obowiązuje D-342 (tylko bronie startowe, legendy i Unique).
- **Co:** wszystkie bronie i tarcze dostają styl z planszy `swiat/postacie/wynik/bronie_v3/pierwsza_partia_2.jpg`: grubsza część robocza, wyraźny kształt i kolory z ikony.
- **Najpierw poprawki:** Tasak, Miecz ze Sztachety i Różdżka ze Świeczki.
- **Bez zmian:** statystyki, ceny, animacje i chwyt.
- **Propozycja agenta, nie decyzja:** zwykłe i rzadkie bronie nie świecą, żeby świecenie zostało znakiem epickich, legend i Unique.
- **Bez zgody:** wgranie do Roblox i podmiana w grze (osobne pytanie po obejrzeniu gotowych broni).

### D-341 Pety w gładkim stylu nowych kotów
✅ zatwierdzona · pety / modele · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12, z otwartą planszą, w odpowiedzi na pytanie, czy styl petów mu pasuje i czy zlecić trzy poprawki, a potem pozostałe 25 petów: „tak” · zdecydował: Paweł 2026-12-24
Gra: bc
- **Co:** wszystkie pety z jajek dostają styl z planszy `swiat/postacie/wynik/pety_v3/las_makieta_2.jpg`: gładkie, matowe, z twarzą jak na ikonie.
- **Najpierw poprawki:** peleryna Acornego, tył głowy Grove Fawn i świetliki Glow Owl.
- **Potem 25 petów:** Bagno, Dżungla, Pustynia, Góry i Lodowiec.
- **Bez zmian:** animacje, szkielet, rozmiar, statystyki i szanse.
- **Wgranie i podmiana w Studio:** zgoda w D-346.

### D-342 Od nowa według ikon tylko bronie startowe, legendy i Unique
✅ zatwierdzona · przedmioty / modele · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12, w odpowiedzi na pytanie „Którą opcję wybierasz dla broni: A, B czy C?”: „A” · zdecydował: Paweł 2026-12-24
Gra: bc
- **Co:** od nowa według ikon powstają tylko bronie startowe, legendy i Unique. Zastępuje zakres D-340 (wszystkie bronie i tarcze).
- **Reszta broni:** zostaje dzisiejsza. Obrót ostrza dostaje tylko broń, której to pomaga.
- **Lista (24 bronie):** 3 startowe, 15 legend z krain i 6 Unique. Setów premium nie rusza, bo mają nowe modele.
- **Tarcze:** siedem tarcz (legendy i Unique) powstaje po broniach; propozycja agenta, Paweł potwierdził 24.12.2026 („oki to tak zrob”).
- **Sprostowanie agenta (25.12.2026):** nowych tarcz jest sześć. Siódma to tarcza setu LIONHEART, która ma już nowy model.
- **Wgranie i podmiana w Studio:** zgoda w D-346.

### D-343 Serial, odcinek 3: scenariusz „My First Boss Fight”
✅ zatwierdzona · marketing / serial · 2026-12-24 · źródło: Karol na czacie z agentem 24.12: „Akceptuję scenariusz trzeciego odcinka, rób ścieżkę dźwiękową” · zaproponował: Claude Code · zdecydował: Karol 2026-12-24
Gra: wspolne
- **Co:** odcinek 3 według [[Serial — odcinek 3, My First Boss Fight (scenariusz, propozycja)]]: druga strona bramy, siedem świeczek taty, walka ze Strażnikiem Gaju przegrana w jedną sekundę i babcia z drutami jak z mieczami.
- **Zgoda obejmuje:** scenariusz i ścieżkę dźwiękową (ok. 15–20 kredytów).
- **Skutek dla sezonu:** odcinek 4 zaczyna się walką babci; w odcinku 5 zamiast siedmiu rysunków jest ściana rysunków.
- **Bez zgody:** obraz i render. Agent radzi zacząć je po liczbach z odcinka 1.

### D-344 Modele Unique bez tęczowej obwódki
✅ zatwierdzona · przedmioty / efekty · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12: „usun tez teczowe obramowki z modeli unique w grze” · zdecydował: Paweł 2026-12-24
Gra: bc
- **Co:** bronie, tarcze i zbroje Unique nie mają już tęczowej obwódki wokół modelu.
- **Zostaje:** poświata, iskry, smugi, światło i ruchome części tych modeli.
- **Bez zmian:** ramki Unique w oknach (D-195, propozycja) i tęczowy obrys sakwy w scence otwierania.

### D-345 Styl nowych broni: ciosane bryły jak na ikonach, uwaga na trzymanie łuku
✅ zatwierdzona · przedmioty / modele · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12, z otwartą planszą pilota, w odpowiedzi na pytanie o styl (A, B czy C): „dawaj A zwric ywage na trzymanie luku” · zdecydował: Paweł 2026-12-24
Gra: bc
- **Co:** reszta broni z listy D-342 powstaje w stylu pilota (`swiat/postacie/wynik/bronie_v4/pilot.jpg`).
- **Łuk:** poprawić kształt i to, jak kot go trzyma w spoczynku i przy strzale; dotyczy wszystkich siedmiu łuków z listy.
- **Kolejność:** łuk i jeden kostur na próbę, równolegle sześć broni Wojownika, potem reszta łuków i broni Maga, na końcu siedem tarcz.
- **Wgranie i podmiana w Studio:** zgoda w D-346.

### D-346 Nowe pety i bronie wchodzą do gry w Studio bez pytania
✅ zatwierdzona · pety / przedmioty / wdrożenie · 2026-12-24 · źródło: Paweł na czacie z agentem 24.12: „Nie pytaj mnie o wgrywanie, tylko od razu sobie wgraj” · zdecydował: Paweł 2026-12-24
Gra: bc
- **Co:** gotowe i sprawdzone modele z serii D-341 (pety) i D-342 / D-345 (bronie) agent od razu wgrywa do Roblox i podmienia w Studio.
- **Odczytanie agenta:** zgoda dotyczy tylko tych serii. Publikacja gry dalej wymaga osobnej zgody.

### D-347 Nowe potwory Dżungli oraz Logsnap, Hut Toad i Croaklet w stylu Candy Sky (zmienia D-296)
✅ zatwierdzona · styl / potwory · 2026-12-25 · źródło: Paweł na czacie z agentem 25.12 po zdjęciach w świetle gry: „dżungla git, możesz zmieniać, w Bagnie podmień Logsnapa, Hut Toada i Croakleta, resztę zostaw” · zdecydował: Paweł 2026-12-25
Gra: bc
- **Dżungla:** wszystkie pięć potworów dostaje nowy wygląd (makieta v4).
- **Bagno:** nowy wygląd dostają Logsnap, Hut Toad i Croaklet. Bubbler i Mire Guardian zostają starzy.
- **Coconut Brute w starych brązach** (Paweł 25.12 po 16:00: „zmiana barw goryla na stare brązowe, model zostaje”): nowy kształt, futro, twarz, dłonie i kokosy w barwach starego modelu.
- **Zmienia D-296** (Karol, 16.12: „stare moby były lepsze”) tylko dla tych ośmiu potworów. Las bez zmian.
- **Statystyki, umiejętności i animacje** bez zmian. Powrót do starych modeli jest prosty: usunięcie wpisu z `SiatkiPotworow` i przebudowa szablonu.

### D-348 Tego samego potwora może bić kilku graczy naraz
♻️ zastąpiona · gra / walka · 2026-12-25 · źródło: przegląd przed premierą zlecony przez Karola 25.12 · zaproponował: Claude Code · zastąpiona przez D-350 (2026-12-25)
Gra: bc
- **Co:** gracz może zacząć walkę także z potworem, którego już ktoś bije. Każdy ma swoją arenę, swój wynik i swój łup.
- **Dlaczego:** dziś potwór jest zajęty dla jednego gracza. Gdy 20 widzów twórcy wejdzie razem na serwer, dwie walki na pięć zaczną się po ponad 10 sekundach czekania (symulacja). Po zmianie nikt nie czeka, także na Strażnika.
- **Co widzi gracz:** nad zajętym potworem dalej są miecze. Po pierwszej wygranej potwór znika dla wszystkich, a kto go jeszcze bije, kończy swoją walkę i dostaje swój łup.
- **Bez zmian:** liczba potworów, czas ich powrotu, siła i łup.
- **Stan:** kod gotowy, czeka na próbę w Studio. Do graczy trafi dopiero z wydaniem, na które zgodzi się Karol albo Paweł. Powrót do starej zasady to jeden przełącznik.

### D-349 Gracze przechodzą przez siebie
💡 propozycja · gra / wieloosobowość · 2026-12-25 · źródło: przegląd przed premierą zlecony przez Karola 25.12 · zaproponował: Claude Code
Gra: bc
- **Co:** postacie graczy nie zderzają się ze sobą. Z mapą i mieszkańcami miasta zderzają się jak dotąd.
- **Dlaczego:** samouczek i teleport stawiają wszystkich w tym samym punkcie, więc gracze odpychali się nawzajem.
- **Stan:** w Studio, sprawdzone z dwoma graczami. Powrót do zderzeń to jeden przełącznik.

### D-350 Każdy gracz ma swoje potwory (zastępuje D-348)
✅ zatwierdzona · gra / walka · 2026-12-25 · źródło: Karol na czacie 25.12: „Niech każdy gracz ma również swoje potwory i nie kradnie innym graczom” · zdecydował: Karol 2026-12-25
Gra: bc
- **Co:** pokonany potwór znika tylko temu, kto go pokonał. Inni widzą go dalej i mogą go pokonać sami, z własnym łupem.
- **Naraz:** tego samego potwora, także Strażnika, może bić kilku graczy. Każdy ma swoją arenę i swój wynik.
- **Powrót potwora do zwycięzcy:** zwykły po 8–20 sekundach, rzadki po 20, Strażnik po 30.
- **Bez zmian:** siła potworów, łup i ich liczba na mapie. Gdy obok nie ma innego gracza, wszystko działa jak dotąd.
- **Stan:** w Studio, we wszystkich pięciu krainach. Próba z dwoma prawdziwymi graczami: 29 punktów na 29. Do graczy trafi z wydaniem na premierę.

### D-351 Najwyżej 10 graczy na serwerze (zmienia D-016)
✅ zatwierdzona · technika / wieloosobowość · 2026-12-25 · źródło: Karol na czacie 25.12: „Poprawmy również pojemność serwera, myślę że 10 to max” · zdecydował: Karol 2026-12-25
Gra: bc
- **Co:** na jednym serwerze gra najwyżej 10 osób, jedenasta trafia na następny.
- **Dlaczego:** telefon ma mniej kotów i petów do narysowania, a w krainach jest luźniej.
- **Zmienia D-016** tylko w liczbie osób (było 16–20).
- **Stan:** ustawione w Roblox 25.12 ok. 14:47, dotyczy nowych serwerów.

### D-352 Areny walki Lasu i Dżungli w stylu Candy Sky
✅ zatwierdzona · grafika / areny walki · 2026-12-25 · źródło: Paweł na czacie 25.12: „musisz jeszcze przerobić areny te, które nie są Candy Sky”, po planszy z makietą: „Podmień od razu” · zdecydował: Paweł 2026-12-25
Gra: bc
- **Co:** nowe tło walk w Lesie i Dżungli: okrągłe drzewa, muchomory-cukierki, świątynia i wodospady w jasnych barwach, ozdobna posadzka, jaśniejsza mgła.
- **Bez zmian:** wielkość placu, kamery, zasady walk i cztery pozostałe areny. Bagno jest w tym stylu od 24.12.
- **Kiedy:** od razu, mimo prośby Karola o przerwę w zmianach w Studio od 17:30 do otwarcia gry.
- **Powrót do starych:** folder `swiat/areny_walki` z wersji `d8c253ee` i `zbuduj.py --tylko las,dzungla`.

### D-353 Sklep: mocniejszy VIP i trzy mikstury na 15 minut
✅ zatwierdzona · monetyzacja / sklep · 2026-12-26 · źródło: Paweł na czacie 26.12: „A, usuń mikstury 30 min, dodaj miksturę na diamenty 15 min oraz 10% stat buff 15 min” („A” = wersja bez 2X FISH) · zdecydował: Paweł 2026-12-26
Gra: bc
- **VIP, dalej 249 R$:** +20% EXP (było +10%), 50 Diamentów dziennie (było 30), codziennie 15 minut 2X EXP za darmo; 6. miejsce w zagrodzie i napis VIP bez zmian.
- **POTIONS, każda na 15 minut gry:** 2X EXP (49 R$), mikstura na Diamenty i mikstura +10% do sześciu statystyk. Mikstury 30-minutowej już nie sprzedajemy.
- **DIAMOND RUSH, 39 R$:** +3 Diamenty za wygraną walkę. **POWER UP, 29 R$:** +10% statystyk. Paweł zgodził się 26.12 („dodaj jeszcze wcześniej to, co zrobiliśmy, daily rewards oraz ten sklep poprawiony”, pytanie 293).
- **Stan:** w grze od wersji 2399 (26.12, 16:48). Trzy mikstury są w sprzedaży, stara 30-minutowa jest zdjęta.
- **Bez 2X FISH** — D-307 zostaje.
- **Zabezpieczenie:** mikstury na Diamenty nie widzą i nie kupią gracze, którym Roblox zabrania płatnych losowań.

### D-354 Nagrody dzienne: siedem dni
✅ zatwierdzona · powroty / nagrody · 2026-12-26 · źródło: Paweł na czacie 26.12: „zróbmy też system daily reward jakiś, gdzie gracz dostaje za dzienne logowania nagrody do maks 7 dni, diamenty, rybki itp.”, a po makiecie z liczbami: „dodaj jeszcze wcześniej to, co zrobiliśmy, daily rewards oraz ten sklep poprawiony” · zdecydował: Paweł 2026-12-26
Gra: bc
- **Dni:** 1 Rybki za 5 walk, 2 15 Diamentów, 3 Rybki za 10 walk, 4 25 Diamentów, 5 Rybki za 15 walk, 6 mikstura 2X EXP na 15 minut, 7 75 Diamentów i Rybki za 30 walk. Rybki rosną z poziomem gracza.
- **Zasady:** jedna nagroda na dobę UTC, po siódmej od nowa. Opuszczony dzień niczego nie kasuje. Nic nie jest losowe. W poradniku nagród nie ma.
- **Okno:** DAILY REWARDS, otwiera się samo raz na wejście, gdy nagroda czeka, i z przycisku z kalendarzem obok zębatki.

### D-355 Ekwipunek także pod klawiszem Tab
✅ zatwierdzona · UI · 2026-12-26 · źródło: Paweł na czacie 26.12: „dodaj, że ekwipunek można otwierać pod Tab też, żeby był też mini napis Tab na przycisku ekwipunku” · zdecydował: Paweł 2026-12-26
Gra: bc
- **Klawisz:** Tab otwiera i zamyka ekwipunek; na przycisku EQUIPMENT jest mały klawisz „TAB”, tylko na komputerze.
- **Skutek:** lista graczy Robloxa (też pod Tab) jest na komputerze ukryta. Gra nie ma na niej wyników, a gracze są w menu Esc.
- **Kiedy nie działa:** podczas pisania, gdy HUD jest ukryty i gdy inne okno zasłania przycisk.

### D-356 Set za Robuxy tylko dla swojej klasy, a po zakupie pokaz z dźwiękiem
✅ zatwierdzona · monetyzacja / sklep · 2026-12-26 · źródło: Karol na czacie 26.12: „Powinny być zrobione animacje otwierania jajka i dźwięki po zakupie bundli. Gra nie powinna mnie puścić do zakupu zestawu maga, jak jestem zwiadowcą, bo to mi nie daje korzyści” · zdecydował: Karol 2026-12-26
Gra: bc
- **Set innej klasy:** gracz widzi go w sklepie, ale zamiast ceny jest szary przycisk (na przykład „MAGE ONLY”). Serwer też odmawia.
- **Po zakupie:** pokaz na cały ekran z dźwiękiem i konfetti. Set i STARTER PACK najpierw się otwiera („OPEN!”), a potem można założyć wszystko jednym przyciskiem („WEAR IT ALL!”).
- **Paczki 5 i 10 jajek:** wyklucie trzech jajek naraz z najrzadszymi petami z paczki, potem lista wszystkich.
- **Co wybrał agent (można zmienić):** napisy, dźwięki z darmowej biblioteki Robloxa i to, że trzy najrzadsze pety grają w scence.

### D-357 Kolejna gra studia: Kocia armia, prowadzi Karol
✅ zatwierdzona · kierunek studia / nowa gra · 2026-12-26 · źródło: Karol na czacie 26.12: „Dokonalismy decyzji biznesowej że ja i paweł robimy osobne gierki, ale razem, jako studio”, a w oknie pytań: „Kocia armia”, „Własny kot + decyzje”, „Losowania także za Robuxy” · zdecydował: Karol 2026-12-26
Gra: armia
- **Kto:** Karol i Paweł prowadzą osobne gry, razem jako jedno studio.
- **Pomysł:** odwrócona obrona wież. Atakuje armia kotów, a gracz biega własnym kotem i podejmuje decyzje.
- **Zarobek:** losowania także za Robuxy. Karol: „Musimy maksymalizować zysk. Teraz studiu zależy najbardziej na zarobku, ale również żeby była dostępna dla najszerszego grona odbiorców”.
- **Co musi mieć (Karol, 26.12):** ekscytujące otwieranie, głośne pokazanie szans kotów i przedmiotów, dużo do ulepszania i zdobycia, głębię, powód powrotu jutro, hak w pierwszych sekundach i popisowe animacje.
- **Grafika:** z poprzedniej gry tylko sam kot. Karol: „Nie kożystajmy 1:1 z tych samych strojów. Tylko po prostu z kota. Cała oprawę graficzną robimy od nowa”.
- **Czego ta decyzja nie obejmuje:** nazwy, świata, liczb, szans, cen, budowy w Roblox Studio i publikacji. To propozycje w [[Kocia armia]].
- **Bez zmian:** Blocky & Crycket zostaje główną grą (D-139), dopóki ktoś nie zdecyduje inaczej.
- Uwaga agenta (D-114): **zgadzam się z poprawką.** Gatunek dobrze zarabia i trzyma graczy, a temat jest wolny. Poprawka: następna próbka musi sprawdzić samą walkę, a nie więcej otwierania. Zmienię zdanie, jeśli po trzeciej bazie nie będzie się chciało czwartej.

### D-358 Kocia armia: budujemy w Roblox, na razie prywatnie, według sprawdzonych zasad
✅ zatwierdzona · nowa gra · 2026-12-26 · źródło: Karol na czacie po zagraniu w demo: „Zrób taką gre na provate na razie na roblox. ZachowJ typowe zasady Roblox gierek. Idziemy za trendem, niekoniecznie szukajmy czegoś nowego, bo to za ryzykowne. Pomysł na gre ciekawy z odwróconą obroną wieży - możemy iść tym szlakiem. Rozbudujmy i inwestujmy w tą gre” · zdecydował: Karol 2026-12-26
Gra: armia
- **Zakres:** pełna gra w osobnym, prywatnym miejscu na Roblox. Publiczne otwarcie to osobna decyzja.
- **Zasady:** typowy układ gier z Roblox (ulepszenia, skrzynki z szansami, kolekcja, odrodzenia, nagrody za powrót, sklep), a nie eksperyment.
- **Uwagi po demo:** animacje świetne, ale mają mieć większy „boom”; styl fajny, sam początek za prosty; otwieranie powtarza się i nie daje poczucia postępu, bo od razu można trafić wszystko; odkurzacza nie dało się zaatakować.
- **Czego nie obejmuje:** nazwy, liczb, szans i cen. To propozycje agenta, do zmiany po graniu.
- Uwaga agenta (D-114): **zgadzam się.** Trzymanie się sprawdzonej pętli zmniejsza ryzyko. Zostaje jedno: walka musi bawić sama z siebie, więc powstaje pierwsza.

### D-359 Kocia armia: nowy wygląd, różne role kotów, więcej bossów, zakupy za Robuxy i gra po zakończeniu
✅ zatwierdzona · nowa gra · 2026-12-27 · źródło: Karol na czacie po zagraniu w wersję 74: „Okej, już to widzę, że gra ma ogromny potencjał” · zdecydował: Karol 2026-12-27
Gra: armia
- **Wygląd:** „zajmiemy się troszkę poprawą UI i nadaniem stylu całej grze”. Obrazy do tego UI wolno generować w Higgsfield z naszych kredytów.
- **Różnorodność:** „jakieś kotki są healujące, niektóre walą kryta, niektóre są do kolaboracji, niektóre jak się połączy, to na przykład mają lepsze efekty”. Gracz ma rozumieć, jak zwiększyć obrażenia i po co zmieniać koty.
- **Zostaje:** „Podoba mi się, że taki jest harmider trochę, że cały czas muszę coś kliknąć”.
- **Zakupy:** „Za Robux odpal, żeby się można było płacić za Robuxy”.
- **Treść:** „dużo większą ilość bossów… żeby gra się nie kończyła tak szybko” i coś do grania po ostatnim bossie.
- **Czego nie obejmuje:** cen, szans, liczb, nazwy i publicznego otwarcia. To dalej propozycje agenta.
- Uwaga agenta (D-114): **zgadzam się.** Czytelność i powód do zmiany drużyny to największe braki, które sam widziałem w próbach. Zastrzeżenie: treści jest już na ok. 9 godzin, więc teraz więcej da próba na obcych graczach niż kolejne światy.

### D-360 Próba: pięć krótkich filmów w pięć dni, nowe odcinki serialu czekają na wynik
✅ zatwierdzona · marketing · 2026-12-27 · źródło: Karol na czacie 27.12 o 17:28: „Tak. Chce wysłać kolejne filmi teraz na tt”, w odpowiedzi na propozycję agenta (pięć krótkich filmów w pięć dni) · zdecydował: Karol 2026-12-27
Gra: wspolne
- **Co:** od 27 do 31 grudnia jeden krótki film dziennie na TikToku. Cztery są prosto z gry, piąty to żart z gotowych ujęć odcinka 4. Lista i daty: [[Krótkie filmy z gry — jedno pytanie, jeden wynik (propozycja)]].
- **Serial:** odcinek 4 jest gotowy i może wyjść. Nowych odcinków agent nie zaczyna do końca próby. **Zmiana 27.12.2026 (D-362): serial robimy do końca, a agent może zacząć następny odcinek od razu.**
- **Bez płatnej promocji** w czasie próby.
- **Po próbie:** 1 stycznia patrzymy na liczby. Średnio ponad 5 tys. wyświetleń → robimy je codziennie, poniżej 500 → zmieniamy pytanie albo układ (progi z D-126).
- **Co się zmienia:** na czas próby wolno wrzucać filmy prosto z gry, czego nie dopuszczała zasada z 14 grudnia (D-273). O zasadzie na stałe zdecyduje Karol po liczbach.
- Uwaga agenta (D-114): **zgadzam się.** Krótki film to ok. godziny pracy, odcinek serialu ok. dziesięciu. Zastrzeżenie: gra jest jeszcze zamknięta, więc nawet udany film nie da teraz graczy.

### D-361 Mistrz gier: tylko darmowy rzut co 15 minut z alertem, bez opłaty w żadnej walucie, nagrody liczone od nowa
✅ zatwierdzona · game design / zgodność · 2026-12-27 · źródło: Karol na czacie 27.12 ok. 20:09: „Okej od razu zrób taką zmiane - balansuj na nowo mistrza gier.”, w odpowiedzi na pytanie agenta o usunięcie płatnych rzutów i publikację; ok. 20:23: „Daj opcje co 15 minut rolla - dawaj alert jak mamy otwarte.” · zdecydował: Karol 2026-12-27
Gra: bc
- **Dlaczego:** ankieta treści Roblox (dział o hazardzie) pyta o gry za walutę z gry, w których wygrywa się tę samą walutę. Rzut za Rybki, w którym wygrywa się Rybki, dokładnie tak wygląda i podniósłby ograniczenie wiekowe gry.
- **Co się zmienia:** płatnych rzutów nie ma. Zostaje jeden darmowy rzut co 15 minut (najpierw miał być co 4 godziny). Czas biegnie także po wyjściu z gry, rzuty nie zbierają się na zapas. Zastępuje część o płatnych rzutach w D-053 i ceny rzutów z D-292.
- **Nagrody:** rosną z poziomem gracza. Jeden rzut daje średnio tyle Rybek co 3–4 wygrane walki i ok. 2 Diamenty. Zwykłe pole to 2–5 walk, złoty narożnik 6–8, gwiazda na końcu 15 walk i 10 Diamentów. Każda następna plansza daje o 10% więcej, najwyżej dwa razy tyle.
- **Alert:** gdy rzut jest gotowy, u góry ekranu pojawia się „FREE ROLL IS READY!”, a nad mistrzem gier i na szyldzie DICE świeci „!”. W walce komunikat czeka na jej koniec.
- **Zadanie dzienne LUCKY ROLL:** trzy rzuty zamiast pięciu.
- **Samouczek:** w kroku u mistrza gier rzut jest zawsze dostępny, żeby nikt w nim nie czekał.
- **Na przyszłość:** opłaty za rzut nie przywracamy w żadnej walucie, bo ankieta przestałaby być prawdziwa.

### D-362 Marketing po otwarciu gry: codzienna seria „zmieniam cię w kota”, a serial z Blendera do końca
✅ zatwierdzona · marketing · 2026-12-27 · źródło: Karol na czacie 27.12 ok. 22:07: „Okej. Zgadzam się z czymś takim punktem widzenia. Ale i tam musimy dokończyć serię naszą z blendera.”, w odpowiedzi na pytanie agenta o pierwszy film serii „Day 1 of turning you into a cat” · zdecydował: Karol 2026-12-27
Gra: wspolne
- **Nowa seria:** krótkie filmy „Day N of turning you into a cat”. Widz podaje nick z Roblox, a my zmieniamy jego postać w kota. Scenariusz, zasady przy nickach i progi: [[Viral — co niesie filmy i nowa seria (propozycja)]].
- **Serial „The Gate Took My Dad”** robimy do końca. Agent radził go wstrzymać, Karol zdecydował inaczej.
- **Co się zmienia:** nowa seria powstaje w naszym Roblox, więc jest wyjątkiem od zasady, że każda rolka jest generowana w AI (D-273). Z próby pięciu filmów (D-360) znika zdanie, że agent nie zaczyna nowych odcinków serialu. Sama próba trwa do 31 grudnia bez zmian.
- **Czego nie obejmuje:** fabuły odcinków 5–10 (pytanie 290), dat, liczby filmów i głosu w serii. To dalej propozycje agenta.
- **Gra piłkarska Pawła:** Karol chwali ją w tej samej wiadomości („fajną dynamiczną grę z filmikami w stylu pixel art […] z zajebistym lorze”), a o 20:35 zapowiedział wrzucanie klipów z niej. Czekamy na nagrania; przed pierwszym filmem trzeba ustalić, czy pokazujemy nazwę gry.
- Uwaga agenta (D-114): **z serią się zgadzam**, ma najwięcej komentarzy w całym badaniu. **Do serialu mam zastrzeżenie:** odcinek to ok. 10 godzin pracy, a bez promocji odcinki 2 i 3 mają po kilkaset wyświetleń. Zysk z dokończenia: z całości da się złożyć jeden film na ok. 12 minut. Dlatego pierwszeństwo ma krótka seria, a serial idzie w nocy.

### D-363 Kocia armia: własne repozytorium na GitHubie i gra w grupie studia
✅ zatwierdzona · nowa gra · 2026-12-27 · źródło: Karol na czacie 27.12 ok. 21:52: „Pushuj tez nasza gierkę do naszego teamu Blocy and crictiet studio” i ok. 21:54: „I utwórz repo na gicie i tam publikujemy wszystko na temat tej gry” · zdecydował: Karol 2026-12-27
Gra: armia
- **Repozytorium:** kod, modele, testy i dokumentacja gry przechodzą do osobnego repozytorium. W tym sejfie zostaje karta [[Kocia armia]] z linkiem.
- **Grupa:** prywatne miejsce „Cat Army [TEST]” przechodzi na grupę „Blocky & Crycket Studio”. Kliknąć może tylko właściciel gry, czyli Karol. Adres gry się nie zmienia.
- **Czego nie obejmuje:** publicznego otwarcia, nazwy i cen. Repozytorium zakładamy jako prywatne; to propozycja agenta, bo jest w nim kod gry, która ma zarabiać.
- Uwaga agenta (D-114): **zgadzam się.** Osobne repozytorium kończy mieszanie dwóch gier w jednym folderze. Przeniesienia do grupy nie da się cofnąć, a następne jest możliwe po 30 dniach, dlatego robimy je po wydaniu nowej wersji, nie w trakcie pracy.

### D-364 Kocia armia: gracz sam składa drużynę, gra jest trudniejsza, MEGA BOSS to rajd
✅ zatwierdzona · nowa gra · 2026-12-28 · źródło: Karol na czacie 28.12 ok. 11:00, po zagraniu w wersję 197: „uważam, że gra jest bardzo wciągająca”, a potem lista uwag · zdecydował: Karol 2026-12-28
Gra: armia
- **Drużyna:** „nie determinujemy drużyny, że musi być healer, crit i bruiser. To będzie decyzja gracza”. Drzewko otwiera tylko liczbę miejsc.
- **Broń:** „Nie powinno być broni pod klasę”. Każdy kot nosi, co gracz chce. Modele broni mają być wyraźniejsze i dawać „super efekty”: podpalenia, ogłuszenia i inne.
- **Trudność:** „Gra jest zupełnie za prosta… nie wymaga jakiegokolwiek postarania się”. Mniej pudeł i kubków naraz, żaden przeciwnik nie pada od jednego ciosu.
- **Wrogowie:** mocny wróg może wyłączyć sztuczkę kota, ogłuszyć go albo na chwilę wyrzucić z walki.
- **MEGA BOSS:** „powinien być teoretycznie raid. Całego serwera na niego”. Sam gracz nie ma go pokonać.
- **Mapa:** gracz chodzi, gdzie chce, w lewo i w prawo do sąsiadów. Granica zostaje z tyłu i na końcach.
- **Drzewko:** gra nie sugeruje, co ulepszać. Samouczek zostaje, bo „jest bardzo fajny”.
- **Oprawa:** muzyka, łagodniejsze dźwięki, własny ekran ładowania, miniatury i trochę bardziej urozmaicone otwieranie pudeł.
- **Zostaje:** wydarzenia, ligi i rajdy na innych graczy, modele wrogów, ataki kotów, zrzucanie kubków.
- **Czego nie obejmuje:** liczb, nazwy gry i publicznego otwarcia. Dokładne wartości to propozycje agenta, do zmiany po graniu.
- Uwaga agenta (D-114): **zgadzam się.** Stałe role zamykały wybór, a pierwsze pudło z uzdrowicielem nic nie dawało. Zastrzeżenie: trudniejsza gra może odstraszyć najmłodszych, więc po każdej przegranej koty dostają 10% siły. Zmienię to ustawienie, jeśli Karol albo prawdziwi gracze utkną.

### D-365 Kocia armia zostaje przy swoim stylu; następna gra Karola w stylu POE 2 z pixel artem
✅ zatwierdzona · nowa gra · 2026-12-29 · źródło: Karol na czacie 29.12 ok. 15:05: „Paweł robi gierke w takim stylu, my zostaniemy przy naszym. To będzie pewnego rodzaju test co bardziej zachęca ludzi. Planujemy od razu następną gierkę w stylu POE 2 w takim pixel artcie trochę. Tą gierkę dociągnijmy już jaka jest” · zdecydował: Karol 2026-12-29
Gra: armia
- **Kocia armia:** wygląd bez zmian. Gra idzie do otwarcia taka, jaka jest.
- **Test stylów:** gra Pawła ma styl anime z pikselami, Kocia armia kreskówkowe 3D. Porównujemy, co bardziej zachęca graczy.
- **Następna gra:** walka w stylu Path of Exile 2, wygląd trochę w pixel arcie. Na razie samo planowanie: [[Kocie zaklęcia]].
- **Czego nie obejmuje:** budowy nowej gry, jej nazwy, terminu i szczegółów. To propozycje agenta (pytanie 298).
- Uwaga agenta (D-114): **zgadzam się z poprawką.** RPG zarabia i piksele są modne, ale wierna kopia POE już jest na Robloxie i ma ok. 220 graczy, więc z POE bierzemy składanie zaklęć, łup i bossów. **Do testu stylów mam zastrzeżenie:** gry różnią się też tematem (piłka i armia kotów), więc wynik będzie wskazówką, a nie dowodem. Uczciwy pomiar to ta sama kwota reklamy w te same dni i porównanie czterech liczb: kliknięcia w miniaturę, wejścia do gry, powroty następnego dnia i zarobek na gracza.

### D-366 Kocia armia nazywa się „Unbox a Cat Army!” i ma nową okładkę
✅ zatwierdzona · nowa gra · 2026-12-29 · źródło: Karol na czacie 29.12 ok. 16:57: „Tak działa - Teraz podmień te rzeczy i nadaj nazwę grze wdł twoejgo uznania” · zdecydował: Karol 2026-12-29
Gra: armia
- **Nazwa:** wybór oddany agentowi. „Unbox a Cat Army!” mówi, co się robi, jak nazwy nowych hitów na Robloxie. W rozmowach zostaje „Kocia armia”.
- **Okładka:** koty z młotkiem wyskakują z kartonu w pokoju, zamiast paszczy odkurzacza na tle z promieniami.
- **Czego nie obejmuje:** pięciu miniatur na stronie gry (zostają stare), dnia otwarcia i reklamy.
- Uwaga agenta (D-114): **zgadzam się.** Czy nowa nazwa i okładka dają więcej kliknięć, pokaże dopiero otwarta gra.

### D-367 Kocia armia dostaje okna w stylu „Karton”, najpierw dwa ekrany
✅ zatwierdzona · nowa gra · 2026-12-29 · źródło: Karol na czacie 29.12 ok. 17:52, „Tak. Dodaj do do listy” na pytanie agenta o ekran główny i okno broni w stylu „Karton” · zdecydował: Karol 2026-12-29
Gra: armia
- **Co:** ekran główny i okno broni według koncepcji Pawła „Karton” (tektura, taśma, naklejki).
- **Kiedy:** 30.12.2026 po 20:00, gdy odnowi się limit.
- **Czego nie obejmuje:** pozostałych okien. O nich Karol zdecyduje po obejrzeniu dwóch pierwszych na telefonie.
- Reszta stylu gry zostaje (D-365).
- Uwaga agenta (D-114): **zgadzam się.** „Karton” pasuje do nazwy i okładki i jest czytelny na telefonie.

### D-368 Kocia armia: „Karton” we wszystkich oknach i otwarcie gry dla wszystkich
✅ zatwierdzona · nowa gra · 2026-12-29 · źródło: Karol na czacie 29.12 ok. 22:11, po obejrzeniu zrzutów: „Okej. Wszystko się zgadza. Publikujemy na global również” · zdecydował: Karol 2026-12-29
Gra: armia
- **Wygląd:** styl „Karton” obejmuje wszystkie okna, nie tylko ekran główny i bronie. Rozszerza D-367.
- **Otwarcie:** gra ma być publiczna. Przełącza ją Karol na stronie Robloxa; na początku wejdą tylko gracze 16+, dopóki nie ma całej ankiety treści.
- **Czego nie obejmuje:** reklamy i nowych miniatur.
- Uwaga agenta (D-114): **zgadzam się.** Okna są teraz w tym samym stylu co nazwa i okładka. Nie sprawdziliśmy jeszcze gry na słabym telefonie ani z dwiema prawdziwymi osobami, dlatego reklama dopiero po kilku spokojnych dniach.

### D-369 Blocky Paws: krainy otwierają bossowie, a nauki nie da się pominąć
✅ zatwierdzona · nowa gra · 2026-12-30 · źródło: Karol na czacie 30.12 ok. 21:33, po graniu: „tutorial powinien być nieskipowalny”, „Nowe krainy otwierają się po pokonaniu bossów, raczej nie od poziomu” · zdecydował: Karol 2026-12-30
Gra: paws
- **Nauka:** bez pomijania. Obejmuje księgę umiejętności, włóczki i drzewko.
- **Kanały:** pierwsze przejście jest dalszym ciągiem nauki.
- **Krainy:** nowa otwiera się po bossie poprzedniej, nie od poziomu kota.
- Uwaga agenta (D-114): **zgadzam się**, z jednym zastrzeżeniem. Nauka bez pomijania musi być krótka, bo nowi gracze odpadają w pierwszych minutach. Zmienię zdanie, jeśli dane pokażą, że wychodzą w trakcie.

### D-370 Blocky Paws: gra na 1–4 osoby, im więcej graczy, tym trudniej
✅ zatwierdzona · nowa gra · 2026-12-30 · źródło: Karol na czacie 30.12 ok. 21:33: „Wspólne granie na 2-4 osoby oczywiście będzie musiało być włączone”, „musi też być solo gaming”, „im więcej graczy, tym trudniejsze są moby. To jest raczej nie podlega żadnym wątpliwościom” · zdecydował: Karol 2026-12-30
Gra: paws
- **Drużyna:** od dwóch do czterech kotów w jednej krainie; w pojedynkę gra działa tak samo dobrze.
- **Trudność:** więcej graczy to więcej potworów i mocniejsze potwory. Dokładne liczby dobiera agent, opis w [[Blocky Paws]].
- Uwaga agenta (D-114): **zgadzam się.** Granie ze znajomymi to na Robloxie główna droga, którą gry zdobywają graczy.

### D-372 Blocky Paws: potwory widzą dalej, każdy inaczej, a sala bossa zamyka się za graczem
✅ zatwierdzona · nowa gra · 2026-12-30 · źródło: Karol na czacie 30.12 ok. 23:45: „Jeszcze mamy notatkę żeby potwory miały większe agro, ale rózne per potwór. Boss roomy żeby się zamykało przejście za graczem.” · zdecydował: Karol 2026-12-30
Gra: paws
- Każdy gatunek ma własny zasięg zauważania, inny niż pozostałe i większy niż dotąd.
- Po wejściu do sali bossa przejście zamyka się za graczem.
- Liczby, wygląd krat i to, że boss po przegranej leczy połowę ran, to propozycje agenta. Opis: [[Blocky Paws]].

### D-371 CatCraftia: krótszy start i skracanie animacji, do większej aktualizacji
✅ zatwierdzona · start gry / samouczek · 2026-12-30 · źródło: Karol na czacie 30.12 ok. 23:40, po liście pięciu poprawek od agenta: „Przygotuj te poprawki, również ze skipowaniem animacji. Ale nie publikujemy jeszcze - zrobimy większą aktualizacje” · zdecydował: Karol 2026-12-30
Gra: bc
- **Start:** klasa i rasa na jednym ekranie, z gotowym kotem. Wystarczy PLAY.
- **Pierwsza walka:** gracz staje bliżej króla, a scenę klucza można pominąć od pierwszego razu.
- **Kuźnia, zaklinanie i sakwy:** pierwsza animacja w samouczku gra w całości, każdą następną skraca dotknięcie. Za darmo.
- **Trzeci dzień nagród:** coś unikatowego, czego nie da się zdobyć inaczej. Co dokładnie, rozstrzyga pytanie 303.
- **Publikacja:** nie teraz. Poprawki wyjdą razem z większą aktualizacją.
- Uwaga agenta (D-114): **zgadzam się.** Z 31 nowych graczy 15 dotarło do pierwszej walki. Zmienię zdanie, jeśli po aktualizacji dalej będzie to mniej więcej połowa.

### D-373 CatCraftia: pojedynki graczy i ranking tygodnia na tablicy honoru
✅ zatwierdzona · walka / gra z innymi · 2027-01-01 · źródło: Paweł na czacie 1.01: „klikanie e na graczy wyzwyanei na poejdynki” oraz „gdzie bedzie tablica honoru… gracze bijac sie miedzy soba dostaja rybki oraz punkty… co tydzien za miejsca rankingowe sa przyznawane nagrody” · zdecydował: Paweł 2027-01-01
Gra: bc
- **Wyzwanie:** E przy graczu, drugi gracz przyjmuje albo odmawia. Kotami kieruje gra, obaj widzą tę samą walkę.
- **Za walkę:** Rybki i punkty rankingu.
- **Co tydzień:** nagrody za miejsce (Rybki, diamenty, przedmioty). Jajek ze sklepu nie dajemy, zamiast nich są losowe legendarne pety (Paweł 1.01). Największa nagroda za pierwsze, mniejsza za drugie i trzecie, potem progi 4–10, 11–50, 51–100, 101–500 i dalej.
- **Propozycja agenta, do zmiany w każdej chwili:** wszystkie liczby, próg punktów dla czołówki, trzy płatne walki dziennie z tą samą osobą. Opis: [[Arena (PvP)]].
- Rozstrzyga pytanie 304. Zmienia plan Karola z 30.12 (PvP dopiero z gildiami).
- Uwaga agenta (D-114): **zgadzam się z poprawką.** Dwóch graczy samo prosiło o PvP. Przy kilku osobach w grze trudno jednak o rywala, więc następnym krokiem powinna być walka z zapisanym kotem nieobecnego gracza.

### D-374 CatCraftia: legendarny przedmiot trzeciego dnia i legendarny pet siódmego dnia w nagrodach dziennych
✅ zatwierdzona · nagrody dzienne · 2027-01-01 · źródło: Paweł na czacie 1.01: „lepsze daily reward (atrakcyjniejsze jakieś, np. jajko petów, przedmiot losowy) np 3 i 7 dzień”, doprecyzowane tego samego dnia: „za 3 dzien jest random legendarny przedmiot dla naszej klasy a za 7 legendarny pet z najlepszego jajka gracza jakie ma odblokowane” · zdecydował: Paweł 2027-01-01
Gra: bc
- **Dzień 3:** losowy legendarny przedmiot dla klasy gracza.
- **Dzień 7:** legendarny pet z najlepszego jajka, do którego gracz ma dostęp, obok diamentów i Rybek.
- Zmienia D-354 i rozstrzyga pytanie 303. Korona Króla Żołędzia zostaje modelem do użycia gdzie indziej.
- Uwaga agenta (D-114): **zgadzam się z zastrzeżeniem.** To mocny powód powrotu, ale legenda z jajka ma dziś szansę 2%, a tu jest pewna co tydzień. Zmienię zdanie, jeśli gracze przestaną kupować jajka za Rybki.

### D-375 CatCraftia: lekko niższe ceny w sklepie za Robuxy, mikstura 2X DIAMONDS
✅ zatwierdzona · sklep · 2027-01-01 · źródło: Paweł na czacie 1.01: „lekko tansze przedmioty w sklepie za robux”, „2x diamenty na potce w sklepie za robux zamiast +” · zdecydował: Paweł 2027-01-01
Gra: bc
- **Ceny:** niższe o ok. 10% (Paweł 1.01: „mial byc lekko tanszy”; pierwsza wersja obniżki, 10–25%, działała dwie–trzy godziny), tabela w [[Sklep za Robuxy — lista i ceny (propozycja)]]. Dokładne kwoty dobrał agent. Działają w Roblox od 1.01.
- **Mikstura diamentów:** podwaja diamenty z walk i awansów, zamiast dodawać 3 za walkę. Po publikacji.
- Uwaga agenta (D-114): **zgadzam się z zastrzeżeniem.** Na początku gry ×2 daje mniej niż +3, bo z walki wypada mało diamentów. Zmienię zdanie, jeśli nowi gracze będą ją kupować tak samo często.

### D-376 CatCraftia: sześć działających zaklęć zamiast dwóch
✅ zatwierdzona · enchanter · 2027-01-01 · źródło: Paweł na czacie 1.01: „enchanty leci tylko flame i poison” · zdecydował: Paweł 2027-01-01
Gra: bc
- **Losują się po równo:** VENOM, FLAME, FROST, BLEED, THUNDER i PIERCING.
- **Okno** pokazuje tylko zaklęcia, które naprawdę są w grze, i prawdziwe szanse.
- Siłę zaklęć dobrał agent w symulacji: każde wygrywa ok. 52–56% walk z takim samym kotem bez zaklęcia.
- Uwaga agenta (D-114): **zgadzam się.** Wcześniej okno wymieniało 11 zaklęć, a silnik znał dwa.

### D-377 Instagram: odpowiedzi „jesteś na liście” wysyła narzędzie samo
✅ zatwierdzona · marketing · 2027-01-01 · źródło: Karol na czacie 1.01: „Tak wysyłaj te odpowiedzi sam automatycznie” · zdecydował: Karol 2027-01-01
Gra: wspolne
- **Co wysyła:** z naszego konta jeden rodzaj odpowiedzi, „You're on the list!” w kilku wersjach. Dostaje ją tylko osoba, która sama podała istniejący nick z Roblox i czeka w kolejce na kota.
- **Hamulce (dobrał agent):** jedna odpowiedź na osobę na dobę, przerwy po 2–3,5 minuty, najwyżej 120 na dobę. Gdy Instagram odmówi, narzędzie przestaje.
- **Rozszerzenie tego samego dnia (Karol: „insta jest całe twoje. Wyślij tym ludziom komentarz”):** narzędzie pisze też do osób, które są już w filmie („You're in Day N”). Na pytania i pomyłki w nickach agent odpisuje po przejrzeniu każdej treści.
- **Zostaje człowiekowi:** możliwe dane osobowe i usuwanie komentarzy.
- **Wyłączenie:** plik „Komentarze - zatrzymaj odpowiedzi” w folderze z filmami.
- Uwaga agenta (D-114): **zgadzam się.** Odpowiedź jest prawdziwa, bo każda z tych osób jest na liście. Zmienię zdanie, jeśli Instagram ograniczy konto albo ludzie zaczną narzekać na powtarzalne teksty.

### D-378 Instagram: filmy publikuje agent według harmonogramu z panelu
✅ zatwierdzona · marketing · 2027-01-01 · źródło: Karol na czacie 1.01: „Okej insta jest całe twoje” · zdecydował: Karol 2027-01-01
Gra: wspolne
- **Co wychodzi samo:** na razie 13 gotowych filmów do niedzieli 3.01, z opisem, okładką, pierwszym komentarzem i oznaczeniem AI z panelu. Każdy następny film trafia na listę dopiero po tym, jak Karol go zobaczy.
- **TikTok bez zmian:** wrzuca człowiek, bo zasady TikToka zabraniają własnych narzędzi do wrzucania na swoje konto.
- **Czego tak nie zrobimy:** nie dodamy popularnej piosenki z biblioteki Instagrama i nie przypniemy komentarza.
- **Wyłączenie:** plik „Instagram - zatrzymaj posty” w folderze z filmami.
- Zmienia zasadę „publikuje człowiek” z [[00 Marketing]], tylko dla Instagrama.
- Uwaga agenta (D-114): **zgadzam się.** Terminy przestaną zależeć od tego, czy ktoś ma czas. Zmienię zdanie, jeśli filmy wrzucone w ten sposób będą miały wyraźnie mniej wyświetleń niż wrzucane ręcznie.

### D-379 Seria „100 miejsc” razem z zamienianiem graczy w koty
✅ zatwierdzona · marketing · 2027-01-02 · źródło: Karol na czacie 2.01: „Leć z tą serią. Może połączymy ją z zamienianiem graczy w koty?” · zdecydował: Karol 2027-01-02
Gra: wspolne
- **Jedna seria zamiast dwóch:** codzienny film dalej zamienia widzów w koty, a ich koty stają na placu ze 100 miejscami. Kto wpisze w grze kod z filmu, zajmuje miejsce.
- **Próba pięciu odcinków,** pierwszy to Day 5. Wychodzi dopiero, gdy kod działa w opublikowanej grze i gdy Karol zobaczy film.
- **Szczegóły są propozycją agenta:** śpiące koty, nazwy kodów, nagroda, progi — [[Seria 100 miejsc — z filmu do gry (propozycja)]].
- Uwaga agenta (D-114): **zgadzam się na połączenie.** Ponad sto osób już czeka na swojego kota, więc pierwszy film trafi do kogoś, kto ma powód wejść. Zmienię zdanie, jeśli pięć odcinków przyniesie mniej niż trzy nowe miejsca.

### D-380 Z potworów nie wypadają już gotowe przedmioty
✅ zatwierdzona · gra / łup · 2027-01-02 · źródło: Karol na czacie 2.01: „To możemy wyłączmy w ogóle dostawanie przedmiotów z potworów - niepotrzebne to jest” · zdecydował: Karol 2027-01-02
Gra: bc
- Walka daje dalej składniki kuźni, Rybki, Diamenty i doświadczenie. Przedmioty powstają w kuźni.
- Przedmioty, które gracze już mają, zostają.
- Dokańcza D-214 (z potworów tylko składniki) i zastępuje punkt D-292 o przedmiocie z łupu na karcie wygranej.
- Powód: pula miała tylko 7 leśnych przedmiotów na klasę, a kolejna sztuka tego samego nie pokazywała się w EQ. Gracze zgłaszali to jako znikający łup.
- Uwaga agenta (D-114): **zgadzam się.** Gotowy przedmiot z potwora osłabiał kuźnię, która jest sercem gry. Zmienię zdanie, jeśli walki ze Strażnikami zaczną wydawać się bez nagrody — wtedy lepszy będzie rzadki składnik niż gotowy przedmiot.

### D-381 Nazwa gry w Roblox: samo „CatCraftia”
✅ zatwierdzona · marketing / strona gry · 2027-01-02 · źródło: Karol na czacie 2.01: „Trzeba jeszcze koniećznie zmienić nazwe gry bez tego 🐾 Forge SSS Loot! Gracze mówili ze to slop i niepotrzebne.” · zdecydował: Karol 2027-01-02
Gra: bc
- Z tytułu znika dopisek „🐾 Forge SSS Loot!”. Zostaje sama nazwa „CatCraftia”.
- Dotychczasowy tytuł ustawił Paweł ok. 15.12 (pytanie 97); o zmianie dowiaduje się z dziennika.
- Nazwę zmienia człowiek w Creator Hub (Configure → Basic Settings); agent nie ma do tego uprawnienia.
- Uwaga agenta (D-114): **zgadzam się z poprawką.** Dopisek robił wrażenie masowej gry, ale słowa „forge” i „loot” mogły pomagać w wyszukiwarce. Opis gry powinien je mieć w pierwszym zdaniu. Zmienię zdanie, jeśli po tygodniu wejść z wyszukiwarki będzie wyraźnie mniej niż przed zmianą.

### D-382 Ulepszanie kosztuje więcej przy rzadszych rzeczach
💡 propozycja · gra / kuźnia / ekonomia · 2027-01-02 · źródło: Karol w uwagach z gry 1.01: „Im większe rarity w upgraderze tym droższe powinno być”
Gra: bc
- Cena jednej rolki = cena krainy × rzadkość: Common ×1, Rare ×2, Epic ×4, Legendary ×8, Unique ×12.
- Las: 15, 30, 60, 120, 180 Rybek. Góry: od 180 do 2160.
- Tak samo u kowala i przy biżuterii u maga. W poradniku ceny zostają po staremu, bo Rybki od Króla są wyliczone na jego kroki.
- Kierunek dał Karol, mnożniki dobrał agent: rolka kosztuje mniej więcej tyle, za ile rzecz można sprzedać. Zwykła walka daje od 31 Rybek w górę, więc rolka Common to część jednej walki, a rolka Unique to ok. trzech walk.
- Jest w Studio, sprawdzone w Play, gry nie publikowaliśmy. Liczby zmienia się w jednym miejscu: `swiat/kuznia/ustawienia.json` → `mnoznikRolki`.
- Uwaga agenta (D-114): **zgadzam się.** Do tej pory rolka kosztowała tyle samo przy kamieniu na kiju i przy legendzie, więc Rybki szybko traciły wartość. Zmienię zdanie, jeśli gracze przestaną ulepszać legendy — wtedy obniżyć ×8 i ×12.
