---
status: propozycja
tags: [marketing, seria, lore, klipy, ai]
źródło: "Karol 2026-12-01: „możemy prowadzić cinematyki, może zrobimy jakąś małą serię z lorem”; scenariusz i sposób produkcji: agent 1.12.2026"
---
# Seria z historią — Zamknięte bramy (propozycja)

> [!info] W skrócie
> Krótkie odcinki filmowe (12–25 s) o świecie gry: mały rudy kot, zamknięte bramy krain i Strażnicy, którzy ich pilnują. Poważny lektor, filmowa muzyka i puenta z humorem. Obraz powstaje z prawdziwych zrzutów i renderów gry, więc wygląda jak nasza gra. Tytuł roboczy serii: **THE LOCKED GATE**. Fabuła jest propozycją marketingową — **nie jest kanonem gry**, dopóki nie zatwierdzą jej Karol i Paweł.

## Powrót do serii (Karol 14.12.2026)
Seria wraca jako pierwszy z dwóch nurtów marketingu: historia świata opowiadana odcinek po odcinku, w pełni generowana, z tym samym lektorem co odcinek 1 (głos „Arthur”). Fabułę podaje Karol; historię odcinka 1 podał 14.12 (sekcja niżej). Generujemy z nowego konta Higgsfield (plan Plus).

## Odcinek 1 — nowa wersja: historia Karola (14.12.2026)
> [!quote] Karol na czacie 14.12.2026
> „Na pewno musimy się na niego bardzo postarać, bo będzie stanowił nasze pierwsze wrażenie… Ten filmik będzie się łączył z poradnikiem, jaki będzie do naszej gry.” · „Ta scena musi nam wyjść za pierwszym razem, to nie może być żadnego błędu.”

**Przebieg według Karola**
1. **Komiks** — „ciemną, mocną kreską komiksową, typu Spider-Man”: kadry, dymki i ostre czarne kreski pojawiają się jeden po drugim i opowiadają tło: kotkę króla („kocica”, „księżniczka”) porywa zły czarnoksiężnik-kocur.
2. **Płynne przejście** z ostatniego kadru komiksu do stylu 3D z pilota („to, co miałeś na samym początku”, brama i „for 100 years”).
3. **Scena 3D:** rudy bohater (ikona gry) wbiega do sali tronowej czarnego maga-kota; obok widać porwaną kotkę króla; mag jednym potężnym atakiem wygrywa i teleportuje bohatera do głównego miasteczka.
4. **Od zera:** w miasteczku król daje klucz; kolejne odcinki idą kraina po krainie — „od zera z powrotem do bohatera”.

**Co jest w grze, a czego nie ma** (odpowiedź sesji budującej grę, 14.12)
- Zbudowana jest tylko scenka „król daje klucz” przy Bramie Leśnej (`swiat/brama_klodka`): król rzuca klucz, kot łapie, brama się otwiera, przelot nad Lasem. Kwestie z gry: król „TAKE THIS KEY!”, kot „GOT IT!”, król „GOOD LUCK!”.
- Przegrana walka na starcie jest tylko opisana ([[Poradnik — pierwsze minuty gracza (propozycja)]], D-209): kot w najlepszym zestawie przegrywa od jednego ciosu z bossem ostatniej krainy, zbroja się rozsypuje, kot budzi się w miasteczku przed królem. Nie jest zbudowana.
- Czarnoksiężnika-kocura, jego sali tronowej i porwanej kotki króla **nie ma** w grze ani w sejfie — to nowa fabuła (propozycja D-274 w [[Rejestr decyzji]], pytanie 223 w [[Pytania otwarte]]).
- Król w grze jest człowiekiem (model `npc_krol`: biała broda, złota korona, czerwona szata, berło). Zasada „same koty” dotyczy postaci gracza; dla postaci z miasteczka nie ma decyzji.
- Miasteczko nie ma własnej nazwy (w teleporcie „TOWN”). Znaki rozpoznawcze: okrągły portal z turkusowym wirem i gniazdem na klejnot, plac z jasnoniebieskiego bruku, domy z szachulcem w jasnych kolorach z czerwonymi, fioletowymi i niebieskimi dachami, chorągiewki, fontanna, Brama Leśna z kłódką, zielone pagórki. Wzory obrazu: `panel/dane/raporty/r-20261210-110931-4d59/zrzut_1.jpg`, `panel/dane/raporty/r-20261210-093850-b705/` (trzy zrzuty), `swiat/brama_klodka/klatki/`.
- Bohater: rudy pręgowany kot w białej koszulce i niebieskich spodenkach (strój domyślny). Najlepsze zestawy: `swiat/postacie/wynik/klaty_nowe/_zbiorcza_legendy.jpg` i `_zbiorcza_unique.jpg`.

**Jak to zrobić bez pomyłki** (propozycja agenta)
- Kolejność z bramkami: wygląd postaci → scenorys ze stopklatek (każdy kadr komiksu i każde ujęcie 3D jako obraz) → akceptacja Karola → jedno ujęcie próbne w ruchu → pozostałe ujęcia → montaż. Ruch nie rusza przed akceptacją stopklatek.
- Litery w dymkach i ramkach komiksu dodaje montaż, nie generator obrazu (generator myli litery).
- Przejście komiks → 3D: ten sam kadr w dwóch wersjach (tusz i 3D) jako pierwsza i ostatnia klatka jednego ujęcia.
- Lektor ten sam co w pilocie (głos „Arthur”), po angielsku; tekst pisze agent, zatwierdza Karol.
- Szacunek kosztu: stopklatki ok. 60 kredytów, ruch 150–250 (zależnie od modelu i powtórek), dźwięk ok. 10. Razem do ok. 300 kredytów — ponad limit 100 na tydzień, więc dopiero po zgodzie Karola.
- Szkice koncepcyjne z 14.12 (8 kredytów, katalog marketingu poza repozytorium, `kadry/ep01n/`): strona komiksu, sala tronowa, czarnoksiężnik z kotką, lądowanie w miasteczku.

**Uwagi agenta (D-114)**
- Zgoda co do osi: przegrana na starcie i droga „od zera do bohatera” to ta sama obietnica, co w poradniku, i gotowy powód do kolejnych odcinków.
- Ryzyko pierwsze: film obiecuje historię, której gracz w grze nie znajdzie (czarnoksiężnik, kotka, sala tronowa). Najtaniej: przed publikacją jedno zdanie króla o porwanej kotce w scence z kluczem; pełny prolog później.
- Ryzyko drugie: początek. Wstęp w rodzaju „dawno temu…” w krótkim filmie przegrywa z kciukiem. Pierwszy kadr komiksu musi uderzyć od pierwszej klatki, a cały komiks zmieścić się w ok. 9 sekundach.
- „Typu Spider-Man” czytam jako rodzaj kreski (gruby tusz, czarne cienie, raster), bez cudzych postaci i znaków.

**Pytania do Karola** (zadane na czacie 14.12; odpowiedzi dopisać tutaj): zbroja bohatera w sali tronowej, król człowiek czy kot, kim jest porwana kotka, imiona, gdzie kończy się odcinek, długość, kolory komiksu, ton, co z brakiem tej historii w grze, budżet.

## Założenia serii
- **Bohater:** rudy pręgowany kot w białej koszuli i niebieskich spodenkach, z drewnianym mieczem (wygląd z gry). Mały, zadziorny, nie czyta tabliczek ostrzegawczych.
- **Świat:** tylko to, co jest w grze: brama z kłódką i łańcuchami, Strażnik Gaju, potem Strażnik Topieli i Wąż Stu Lian, król z kluczem do pierwszej bramy (zob. niżej), krainy Las → Bagno → Dżungla → Pustynia.
- **Ton:** zwiastun wielkiego filmu, który w ostatniej sekundzie puszcza oko (humor w duchu gry).
- **Budowa odcinka:** hak w pierwszej klatce (historia od środka) → zagrożenie → zwrot z humorem → ostatnia klatka wraca do pierwszej (pętla). Bez planszy tytułowej i końcowej; mała etykieta serii u góry i plakietka „AI”.
- **Język:** angielski, lektor mówi co innego niż napisy na ekranie.

## Jak powstaje odcinek (sprawdzone 1.12)
1. **Wzór wyglądu:** zrzut z gry albo render postaci (`obsada/wzory/` w katalogu marketingu).
2. **Kadr kluczowy** każdego ujęcia: generator obrazu z naszym wzorem jako odniesieniem — 2 kr. za kadr.
3. **Ruch:** kadr → 5 s ujęcia (model Kling 4.0 Flash, 7,5 kr.). Model Veo wymaga wyższego planu Higgsfield — niedostępny w planie starter.
4. **Dźwięk:** lektor (ok. 0,15 kr. za kwestię), muzyka (ok. 3 kr. za 16 s), efekty (0,2 kr.) — dźwięk bez pytania o zgodę.
5. **Montaż:** `tools/marketing/montaz.py`, lista `ujecia`, lektor, efekty, napisy z animacją, etykieta serii.
6. **Koszt odcinka z trzech ujęć:** ok. 32 kr. (3 kadry, 3 ujęcia, dźwięk). Przy budżecie 100 kr. na tydzień: dwa odcinki i zapas na reakcje.

## Odcinek 1 — „Didn't get the memo” (pilot)
> Pilot z 1.12 zostaje wzorem stylu. Założenie agenta (do potwierdzenia przez Karola): nie wychodzi jako odcinek 1 nowej historii; może wrócić później jako odcinek o Strażniku Gaju.

| Czas | Obraz | Lektor | Napis na ekranie |
|---|---|---|---|
| 0–4 s | kot stoi tyłem przed ogromną bramą z kłódką; powolny najazd, świetliki | „For a hundred years… no one opened this gate.” | „100 YEARS. NOBODY GOT THROUGH.” |
| 4–8,5 s | Strażnik Gaju budzi się nad małym kotem, kryształ pulsuje | „Because of him.” | „THE GROVE GUARDIAN” |
| 8,5–12,5 s | zbliżenie: kot mruży oczy, zadziorny półuśmiech, unosi drewniany miecz | „This cat… didn't get the memo.” | „…and one very small cat.” |
| 12,8–13,7 s | powrót na bramę (pętla) | — | — |

- Opis posta (propozycja): „The smallest knight in the kingdom vs. a 100-year-old problem. Ep. 1” + `#roblox #robloxgame #cats #lore`.
- Stan: zob. sekcję niżej.

## Pomysły na kolejne odcinki
- **Odc. 2 — „The key”:** król wręcza klucz z wielką pompą… do złej bramy.
- **Odc. 3 — „Round two”:** kot wraca do Strażnika z patelnią zamiast miecza (prawdziwa broń z gry).
- **Odc. 4 — „What's behind it”:** brama pęka; za nią bagno i coś, co mruga w wodzie.
- **Odc. 5 — „ROAR”:** jajko, groźny ryk w ciemności… i „mew”.

## Zmiany w grze ważne dla serii (2.12.2026, według sesji budującej grę)
- **Bramy — dwa rodzaje:** pierwszą bramę (z miasteczka do Lasu) otwiera **klucz od króla**, potem kamera przelatuje nad Lasem. Bramy między krainami nie mają klucza: po pokonaniu Strażnika kłódka drży, pęka i spada łańcuch, potem przelot nad nową krainą. Brama z kłódką i łańcuchami oraz Strażnik Gaju wyglądają jak w odcinku 1.
- **Bohater:** Wojownik i Zwiadowca walczą jako koty rasy gracza; atak zależy od broni (proca i łuk strzelają z miejsca). Domyślny rudy kot w białej koszuli zostaje; zbroje, hełmy i kocie nakrycia głowy widać tylko po założeniu.
- **Miasteczko:** przy portalu stoi gniazdo na gem, portal ma spiralę cząsteczek; w miejscu sali treningowej jest większa zagroda petów, obok kowala kuźnia; nowe niebo z konturami chmur.
- Pomysły na odcinki poniżej powstały przed tymi zmianami i przed decyzją, że historię piszą Karol i Paweł — traktować je jako luźne podpowiedzi.

## Stan (1.12.2026)
- [x] Kadry kluczowe odcinka 1 (brama, Strażnik, zbliżenie na kota) — wierne grze.
- [x] Lektor, muzyka i efekty odcinka 1.
- [x] Trzy ujęcia w ruchu i montaż odcinka 1: 13,7 s, 1080 × 1920, 24 klatki/s, głośność −15,6 LUFS; czeka w zakładce Marketing na akceptację. Koszt: 28,5 kr. obraz i ruch + ok. 4 kr. dźwięk.
- [x] Ocena Karola (1.12 wieczór): „Bardzo ładne, super animacja. Ja i Paweł jesteśmy giga zadowoleni… fantastycznie to wyglądało”. Seria idzie dalej; do głosu lektora i muzyki uwag nie było.
- [ ] **Historia serii od Karola i Pawła:** „dopiszemy ci lore… zrobimy sobie taki odcinkowy lore” — odcinek 1 był generacją próbną, fabułę kolejnych odcinków piszą ludzie (wystarczy kilka zdań na odcinek), agent zamienia ją w scenariusze. Do tego czasu agent nie dopisuje własnej historii.
- [ ] Odcinki ze sztucznymi streamerami (Karol 1.12) — po doładowaniu Higgsfield, według [[Obsada wirtualnych streamerów]].

## Powiązane
- [[Formaty klipów]] · [[Studio marketingowe — plan]] · [[Obsada wirtualnych streamerów]] · [[00 Marketing]] · [[Koncepcja i Core Loop]]
