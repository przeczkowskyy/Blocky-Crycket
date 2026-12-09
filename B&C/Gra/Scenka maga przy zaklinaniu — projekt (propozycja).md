---
status: propozycja
tags: [kuznia, enchanter, animacja, vfx]
---
# Scenka maga przy zaklinaniu — projekt (propozycja)

Prośba Pawła 5.12.2026: „zobaczmy, co można zrobić, ewentualnie skleić w designie, korzystając z referencji w internecie, lepszą animację czarowania maga przy zaklinaniu”. Decyzja: [[Rejestr decyzji]] D-238. Scenorys (plansza 4 kadrów, Higgsfield, nie do gry) jest w raporcie na panelu i w `assets/raw/ScenkaMagaStoryboard/v1.png`.

## Co jest dziś
- Po ENCHANT okno znika, kamera robi najazd na ladę maga (`src/client/KinoLosowania.luau`, Paweł), a bęben kręci się 3,3 s (`OknaLosowania.CZAS_BEBNA`).
- Klient scenek Karola (`swiat/kuznia/zrodla/KlientScenekKuzni.client.luau`) rysuje nad ladą fioletowy krąg z 24 kresek i 4 run, kulę rdzenia z iskrami i błysk w kolorze rzadkości na końcu.
- Mag gra klip `gest` (`swiat/postacie/npc_mag.py`, Karol): unosi kostur i zatacza dłonią kółko. Klip trwa 2 s i nie jest zgrany z bębnem.
- **Brakuje:** przedmiotu gracza na ladzie, czaru „w przedmiot”, napięcia w trakcie bębna i reakcji maga na wynik.

## Zasady z referencji
1. **Napięcie, kanał, wybuch.** Efekty w grach dzielą czar na trzy części: ładowanie (zapowiedź), wypuszczenie (szybkie, ostre) i trafienie. Ładowanie można przeciągać, wypuszczenie musi być krótkie.
2. **Trafienie liczone od dotarcia czaru,** nie od jego rzucenia. Błysk na przedmiocie zaczyna się, gdy promień go dosięgnie.
3. **Kolor mówi, co to za czar.** Zasada z przewodnika efektów League of Legends: barwy bez czystej bieli i czerni, żeby efekt nie zlewał się z UI.
4. **Odsłonięcie musi być zasłużone.** Wynik zna serwer od razu, a 2–3 s budowania napięcia sprawia, że wygrana „cieszy”. Rzadki wynik dostaje mocniejsze promienie i dźwięk.
5. **Dźwięk narasta razem z obrazem** (szum rośnie wysokością), a na końcu pęka krótkim „ding”.

## Scenorys (zgrany z bębnem 3,3 s)

| Czas | Kadr | Mag | Przedmiot i efekty | Kamera |
|---|---|---|---|---|
| 0,0–0,6 s | 1. Zapowiedź | Unosi kostur oburącz nad głowę, kryształ ładuje się (wir fioletowych iskier ściąga się do kryształu). | Prawdziwy model przedmiotu opada i kładzie się w kręgu run na ladzie. Krąg „zapala się” od środka. | Najazd z boku i przodu, mag i lada w kadrze. |
| 0,6–1,8 s | 2. Kanał | Celuje kosturem w przedmiot, lewą dłonią „pcha” czar. | Gruby, wygięty promień (Beam z teksturą płynącą) z kryształu w przedmiot. Przedmiot świeci. Z kręgu unoszą się runy. Każde przeskoczenie bębna wywołuje mały błysk na przedmiocie. | Lekki, powolny dojazd. |
| 1,8–3,0 s | 3. Napięcie | Pochyla się, kostur drży, broda i kapelusz targane wiatrem magii. | Trzy kule w kolorach zaklęć z bębna krążą coraz szybciej wokół przedmiotu. Słupy światła z kręgu. Promień trzeszczy. | Drżenie kamery rośnie. |
| 3,0–3,3 s | (bęben staje) | Szarpnięcie kosturem w górę. | Kule wpadają w przedmiot, promień gaśnie. | Krótka pauza. |
| 3,3–4,8 s | 4. Odsłonięcie | Cofa się zadowolony, kciuk w górę (przy Legendary radosny podskok). | Rozbłysk w kolorze **rzadkości zaklęcia**, przedmiot staje pionowo nad ladą w aurze tego koloru. Od Epic dochodzą słupy światła i drugi dźwięk. Potem karta wyniku jak dziś. | Krótki najazd na przedmiot. |

Kolory kul i aury biorą się z palety rzadkości, której już używa błysk scenek (`D.rzadkosci[...].kolor`), więc kolor mówi graczowi, jak dobre zaklęcie dostał. Kolor promienia zostaje fioletowy, bo to kolor maga.

## Co trzeba zbudować
- **Nowy klip maga `zaklinanie`** (ok. 4,8 s, z pętlą fazy 3 do zatrzymania bębna) w `npc_mag.py` i przebudowa NPC (`przebuduj.py npc_mag`). To plik i obszar `model:npc_mag` **Karola**.
- **Efekty w świecie** (krąg, promień, runy, kule, słupy, aura), czyli rozbudowa `scenkaMaga` w `KlientScenekKuzni.client.luau`, też plik **Karola**. Drugie wyjście: robi je `KinoLosowania.luau` (Paweł), który już wstawia model przedmiotu, a klient Karola przy enchanterze wyłącza swój krąg.
- **Model przedmiotu w kręgu:** jest gotowy w `KinoLosowania` (z kuźni), trzeba tylko położyć go na ladzie w miejscu kręgu.
- **Dźwięk:** narastający szum i „ding” z biblioteki Roblox, bez nowych grafik. Tekstury promienia i run można zrobić z istniejących grafik albo dorobić jedną (wtedy upload po „tak”).
- **Budżet na telefon:** do 40 cząsteczek/s, promień jako 1–2 Beamy, bez dodatkowego światła u słabych urządzeń.
- Orientacyjnie ok. 2–3 h pracy agenta plus próba w Play.

## Uwaga agenta (D-114)
Zgadzam się, że to warto zrobić. Zaklinanie to moment hazardu, który gracze nagrywają, a mag, który „wkłada” czar w ich broń, daje wartość, której sama karta nie ma. Ryzyko jest to samo co w kuźni: przy seryjnym zaklinaniu 4,8 s za każdym razem może męczyć. Proponuję przycisk „pomiń” albo skróconą scenkę (sam kanał i błysk, ok. 2 s) od drugiego zaklęcia w ciągu minuty.

## Stan implementacji
- [x] 2026-12-05: zrobione po zleceniu Pawła — `src/client/ScenkaMaga.luau` (fazy, pozy maga, krąg run na SurfaceGui, promień z ciemną obwódką, kulki energii, unoszące się runy, kule rzadkości ze smugami, słupy światła, aura przedmiotu, podskok maga od Epic), `KinoLosowania.luau` (kadr z przodu i wyżej, najazd na krąg), `OknoEnchanteraClient` (id przedmiotu i kolory kul Rare / Epic / Legendary).
- [x] Mag: lokalna kopia NPC Karola sterowana kodem — pliki Karola (`npc_mag.py`, `KlientScenekKuzni`, `KlientNpc`) nietknięte; jego krąg i iskry przy enchanterze są na ten czas ukryte.
- [x] Karta wyniku wchodzi po odsłonięciu (1,1 s, od Epic 1,8 s), film z Play w raporcie na panelu.
- [ ] Przycisk „pomiń” albo skrót od drugiego zaklęcia z rzędu (uwaga D-114) — do decyzji Pawła po obejrzeniu.
- [ ] Dźwięki: dziś ładowanie i „dzyń” z okien losowania oraz dźwięki scenki Karola.

## Do ustalenia
- Czy Paweł chce tę wersję (albo co zmienić w scenorysie)?
- Kto buduje: Karol w swoich plikach, czy agent Pawła za zgodą Karola (pytanie w [[Pytania otwarte]]).

## Powiązane
- [[Kuźnia i enchanter — dane i balans (propozycja)]]
- [[Rejestr decyzji]] (D-214, D-236, D-238)
- [[00 Start]]

Źródła z sieci: przewodnik efektów League of Legends (VFX Styleguide, Riot), wpis 80.lv o dopracowaniu efektów, kamery i UI („game feel”), poradniki systemu zaklęć w Roblox (pacing odsłonięcia), wątek realtimevfx o fazie ładowania, Animation Mentor o tempie ruchu różdżką, Hive Workshop o trafieniu od dotarcia pocisku.

## Wersja w stylu Candy Sky (podgląd 9.12)
Paweł 9.12 zlecił podgląd scenki w nowym stylu Candy Sky, bez wstawiania do gry. Stoi w Studio w `Workspace/EnchantCandyPodglad` (generator `swiat/enchant_candy/`), plansza `assets/makiety/enchant-candy/01_plansza_4_kadry.jpg`. Przebieg bez zmian, zmienia się wygląd: jasny sklep z konturem, różowo-fioletowy promień, krąg run z pentagramem, złoty rozbłysk. Decyzja: D-265, pytanie 204 w [[Pytania otwarte]].
