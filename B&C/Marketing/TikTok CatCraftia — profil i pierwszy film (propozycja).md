---
status: propozycja
tags: [marketing, konta, tiktok, film]
źródło: "Paweł 2.01.2027 na czacie: profil TikTok dla CatCraftii i jeden krótki film po polsku w trendzie „In this town” z Patrykiem i Papa Fritasem; „zrob pod nasz styl zeby pasowalo wszysdtko do siebie”"
---
# TikTok CatCraftia — profil i pierwszy film (propozycja)

> [!info] W skrócie
> Teksty do założenia polskiego konta CatCraftii i scenariusz pierwszego filmu: 20 sekund, zając Patryk pilnuje kapustki w naszym miasteczku. Konto zakłada i film wrzuca Paweł. Czy osobne konto ma zostać obok konta studia (D-318), to pytanie 308 w [[Pytania otwarte]].

## Profil
| Pole | Tekst | Limit |
|---|---|---|
| Nazwa | `CatCraftia | Gra na Roblox` | 26 z 30 |
| Nazwa użytkownika | `catcraftia`, zapas `catcraftia.pl` | 2.01.2027 TikTok nie pokazywał takich kont; zajętość potwierdzi dopiero rejestracja |
| Bio | `Kuj miecze, bij potwory, zbieraj pety 🐱⚔️ Graj za darmo na Roblox: CatCraftia` | 77 z 80 |
| Zdjęcie | ikona gry `assets/makiety/miniatura/ikona_gry_v1.jpg` jako PNG 1080 × 1080 | sprawdzone jako małe kółko |

Konto twórcy, nie firmowe: firmowe nie ma dostępu do popularnych dźwięków. Rozgrzewanie konta i link w bio jak w [[Konta — zestaw startowy]].

## Film „Nigdy nie ruszaj kapustki Patryka”
| Czas | Obraz | Napis |
|---|---|---|
| 0,0–2,7 s | trzy koty biją glutki przed portalem | W TYM MIASTECZKU / KAŻDY WALCZY / Z POTWORAMI |
| 2,7–4,7 s | Patryk myje futerko | OPRÓCZ PATRYKA |
| 4,7–7,5 s | kot podaje kapustkę, Patryk się odwraca | PATRYK, KAPUSTKA? / PATRYYYK? |
| 7,5–9,9 s | kot pokazuje miecz, Patryk dalej nic | TO MOŻE LEGENDARNY / MIECZ? |
| 9,9–13,4 s | z portalu wyskakuje ziemniak i rozgniata kapustkę | PAPA FRITAS!!! / KAPUSTKA!!! |
| 13,4–15,3 s | Patryk powoli odwraca głowę, czerwone oczy | O NIE. |
| 15,3–16,7 s | jedno uderzenie | JEDEN CIOS. |
| 16,7–20,0 s | deszcz frytek, Patryk znów się myje; od 18,1 s logo | NIGDY NIE RUSZAJ KAPUSTKI PATRYKA / GRAJ ZA DARMO NA ROBLOX |

- **Opis posta:** „Nigdy nie ruszaj kapustki Patryka 🥬 Gra: CatCraftia, za darmo na Roblox”, hashtagi: `#patryk #papafritas #roblox #robloxpolska #catcraftia`.
- **Przypięty komentarz:** „Kto wygra rewanż: Patryk czy Papa Fritas? 🥬🍟 (Gra jest na razie od 16 lat, ze sprawdzonym wiekiem w Roblox)”.
- **Dźwięk:** w pliku są tylko nasze efekty. Dźwięk trendu („Patrick Kapustochka”) dodaje człowiek w aplikacji.
- **Patryk i Papa Fritas to postacie z memów, nie z gry.** Film ich nie obiecuje: w opisie jest tylko nazwa gry. Nie pokazujemy chłopca z oryginalnego nagrania.

## Jak powstał film
Całość jest kodem w `swiat/film_patryk/`: miasteczko z `swiat/miasteczko_bazar/czesci.json`, koty i miecz z modeli gry, Patryk i Papa Fritas z brył. Bez generatorów, 0 kredytów.
- Klatki: `blender -b --factory-startup --python swiat/film_patryk/film.py -- <repo> <folder klatek>` (gotowe klatki pomija, więc poprawka = skasować klatki ujęcia i puścić ponownie).
- Montaż: `python -B swiat/film_patryk/montaz.py <folder klatek> <film.mp4> --okladka <okladka.jpg>`. Napisy są w jednym miejscu, więc wersja angielska to podmiana tekstów, bez renderowania.
- Prawy pas (ok. 140 px) i dół kadru (ok. 360 px) zostają wolne: tam telefon pokazuje ikony i opis.

## Film 2 „Ostatnia kapustka” (46 sekund)
Prośba Pawła z 2.01: większa historia, pojedynek Papa Fritasa z Patrykiem, koty i polski lektor, który czyta wszystkie napisy.

| Czas | Obraz | Lektor i napis |
|---|---|---|
| 0,0–4,3 s | koty biją glutki, Patryk myje futerko | W tym miasteczku każdy walczy z potworami. Oprócz Patryka. |
| 4,3–9,9 s | kot podaje kapustkę, Patryk jej pilnuje | Patryk, kapustka? On jej nie je. On jej pilnuje. |
| 9,9–15,1 s | legenda w starym, brązowym obrazie | Sto lat temu Papa Fritas ukradł wszystkie kapustki. Została tylko jedna. |
| 15,1–20,8 s | czerwony portal, wejście i taniec Papa Fritasa | I dzisiaj po nią wrócił. PAPA FRITAS!!! |
| 20,8–25,6 s | koty przegrywają, ziemniak gniecie kapustkę | Koty próbowały go zatrzymać. Nie wyszło. KAPUSTKA!!! |
| 25,6–29,4 s | kot krzyczy, Patryk odwraca głowę | PATRYYYYYYK! O nie. |
| 29,4–40,0 s | pojedynek: frytki, lutnięcie, kot rzuca miecz, jeden cios | Patryk kontra Papa Fritas. Patryk, łap miecz! Jeden cios. |
| 40,0–46,3 s | deszcz frytek, logo | I tak miasteczko dostało darmowe frytki. Nigdy nie ruszaj kapustki Patryka. |

- **Lektor:** ElevenLabs z Higgsfield, głos „Mark”. Opowiada ciągłą historię, prawie bez przerw, ok. 7 sylab na sekundę (ok. 1,5 raza szybciej i wyżej niż w nagraniu). Wzór od Pawła: [film robblox_stories](https://www.tiktok.com/@robblox_stories/video/7721137886371777831). Paweł 2.01: „teraz lektor jest idealny”.
- **Oryginalne dźwięki z TikToka:** [piosenka Papa Fritas](https://www.tiktok.com/music/Originalton-7718918144773589799) i [Patrick Kapustochka](https://www.tiktok.com/music/Originalton-7720660908988517153). CapCut na komputerze nie pokazał ulubionych z TikToka, więc Paweł sam dostarczył pliki („Brega Do Petryck” jako okrzyk) i zdecydował o wstawieniu ich w film. Ryzyko: TikTok może wyciszyć film, wtedy wrzucamy zapas z naszymi dźwiękami.
- **Zapas za 0 kredytów:** `glos_lokalny.py`, czyli [Supertonic 3](https://huggingface.co/Supertone/supertonic-3) liczony na komputerze. Licencja wymaga oznaczenia, że głos jest z AI.
- **Dwie wersje pliku:** pełna z naszą piosenką o Papa Fritasie (ElevenLabs Music, własny tekst i melodia) i `--pod-tiktok` z pustymi miejscami na oryginalne dźwięki: piosenka 17,8–20,8 s, krzyk „Patryk” 25,6–27,5 s.
- **Oryginalne dźwięki** dodaje człowiek w aplikacji albo wgrywamy je do pliku po zgodzie autora. Krzyk to dźwięk „Patrick Kapustochka” muzyka [@artyon444](https://www.tiktok.com/@artyon444) ([dźwięk na TikToku](https://www.tiktok.com/music/original-sound-7714382602555558663), za [SongSeek](https://songseek.com/sound/patrick-kapustochka)). Autora piosenki Papa Fritasa nie ustaliliśmy.
- **Pliki:** `czasy2.py` (ujęcia i kwestie), `film2.py` (klatki), `lektor2.py` (cięcie i przyspieszenie lektora), `montaz2.py` (napisy i dźwięk).
- **Przy publikacji** włączyć etykietę treści z AI.

## Seria „W tym miasteczku” (propozycja)
Prośba Pawła z 2.01: każdy odcinek ma wstęp „W tym miasteczku…”, okrzyk PATRYYYK i piosenkę Papa Fritasa. Film 2 już tak wygląda, więc jest odcinkiem 1.

**Stałe punkty:** wstęp z dziwną zasadą miasteczka (0–3 s) → kłopot → piosenka przy wejściu Papa Fritasa → okrzyk kota (ok. 2 s) → reakcja Patryka → puenta i logo.

**Ton:** absurd i czarny humor bez krwi. Paweł 2.01: „ma nie być takie grzeczne”. Odrzucone: pomysł z mamą („Mama Fritas”) i grzeczna „Kapustka +10”.

**Hashtagi od odcinka 2 (2.01):** `#patryk #papafrita #inthistown #roblox #robloxpolska`. Dobrane po tym, co powtarza się pod filmami z tego mema; zwykła pisownia to „papa frita”, bez S ([przykład](https://www.youtube.com/shorts/S00kIqVcl-M), [GenZ Decoded](https://genzdecoded.com/blog/papa-frita-meme/)). W filmach zostaje „Papa Fritas”. Liczb wyszukiwań TikTok poza aplikacją nie pokazuje.

### Odcinek 2: „Nigdy powyżej +9” (ok. 33 s)
Scenariusz przyjęty przez Pawła 2.01 ze zmianą zakończenia: „wszyscy mieszkamy w wielkiej kapuście”. Stopklatki przyjęte 2.01 („dobra dawaj film lektor niech bedzie taki jak poprzednio”). Pełny film zbudowany 2.01, czeka na jego ocenę.

| Obraz | Lektor |
|---|---|
| kuźnia z tablicą „Nigdy powyżej +9”, kowal ulepsza miecz, frytki i kota | W tym miasteczku kowal ulepszy ci wszystko, ale nigdy powyżej plus dziewięć. |
| kapustka na kowadle rośnie po każdym ciosie | Patryk przyniósł kapustkę. Plus jeden. Plus pięć. Plus dziewięć. |
| kowal zasłania kowadło | Kowal powiedział: stop. |
| Patryk zabiera mu młot i uderza, +10 | Patryk nie powiedział nic. |
| kapustka ma oczy i zęby, łyka kowala, ławkę i dwa koty | Kapustka zjadła kowala. Potem ławkę. Potem dwa koty. |
| Papa Fritas wchodzi tanecznie, chrup, zostaje jedna frytka | PIOSENKA ucięta w pół słowa |
| ostatni kot trzyma się latarni | PATRYYYK! |
| Patryk podnosi młot, oczy mu się żarzą | I wtedy Patryk zrozumiał, co musi zrobić. |
| cios, +11, kapustka rośnie nad miasteczko i łyka kamerę | cisza |
| wnętrze wielkiej kapusty: mieszkają w niej wszyscy, Papa Fritas kończy piosenkę, logo | W tym miasteczku wszyscy mieszkamy w wielkiej kapuście. |

Przypięty komentarz: „Co TY byś ulepszył do +11?”.

- **Lektor:** ten sam głos i to samo przyspieszenie co w odcinku 1. Ostatnie zdanie zaczyna się tym samym nagraniem „W tym miasteczku” co pierwsze, więc film się zapętla.
- **Pliki:** `czasy3.py` (ujęcia i kwestie), `film3.py` (klatki), `lektor3.py` (cięcie lektora), `montaz3.py` (napisy, dźwięk, okładka). Kuźnia, kowal, ławka i latarnia pochodzą z gry. Kapustka z zębami i wnętrze kapusty to nowe bryły.
- **+9 to żart z filmu, nie zasada gry:** kowal w grze podnosi oceny statystyk od F do SSS, plusów nie ma. Opis i komentarze nie obiecują ulepszania do +9 ani wyżej.
- **Dźwięki:** te same co w odcinku 1. Jeśli TikTok go wyciszy, seria dostaje nasze zamienniki.

### Odcinek 3: „Ktoś zjada nam dom” (ok. 35 s)
Dalszy ciąg zakończenia odcinka 2: miasteczko mieszka w kapuście i ktoś ją zjada. Scenariusz przyjęty przez Pawła 2.01 („dobra dawaj budujmy to”), gotowy film też 2.01 („git”). Wrzuca go Paweł, po odcinku 2.

| Obraz | Lektor |
|---|---|
| wnętrze kapusty z wielką dziurą, za dziurą widać uszy | W tym miasteczku mieszkamy w kapuście. I ktoś ją w nocy zjada. |
| trzy razy CHRUP: ściana za kowalem, dach nad kowalem, pół łóżka z Markiem (zostaje szlafmyca) | W poniedziałek zniknęła ściana. We wtorek dach. W środę Marek. |
| tłum z widłami, z tyłu Patryk z pełnymi policzkami | Zwołaliśmy zebranie. Patryk nie powiedział nic. |
| kopniak w drzwi, Papa Fritas wchodzi tanecznie | PIOSENKA, która nagle staje |
| widły dookoła, kot odgryza mu frytkę | Papa Fritas był nowy. I podejrzanie chrupiący. |
| deska nad frytkownicą, plusk, fontanna frytek | Więc był winny. |
| noc, wszyscy jedzą frytki, coś chrupie | Tej nocy znowu coś chrupało. |
| kot z lampą, przyłapany Patryk, pół domu nie ma | PATRYYYK! |
| Patryk przełyka, oczy mu się żarzą | Patryk nie przeprosił. |
| ostatni gryz, ściana pada, za nią wielkie oczy | cisza, huk |
| mały Patryk i Patryk wielki jak góra żują w tym samym rytmie | W tym miasteczku każdy Patryk ma większego Patryka. |
| paszcza łyka kamerę; pole kapust, piosenka gra z brzucha, za olbrzymem wschodzi jeszcze większy Patryk, logo | CHRUP |

Przypięty komentarz: „Kto był winny: Patryk czy ten większy Patryk?”.

- **Pliki:** `czasy4.py` (ujęcia i kwestie), `film4.py` (klatki), `lektor4.py` (cięcie lektora), `montaz4.py` (napisy, dźwięk, okładka). Marek to mroczny elf z gry, kowal i koty też są z gry. Frytkownica, łóżko, drzwi i ogryzki ścian to nowe bryły.
- **Dwie wersje:** z oryginalnymi dźwiękami od Pawła i zapas z naszą piosenką oraz okrzykiem.

### Pomysły na dalsze odcinki (niezaakceptowane)
- **„Skąd są frytki”:** Patryk sprzedaje frytki „Papa Fritas, duży”.
- **„Zdrajca”:** kot sprzedaje kapustkę za legendarny miecz i sam zostaje kapustką.

## Druga seria: „Marek ginie codziennie” (scenariusz odcinka 1 przyjęty przez Pawła 2.01)
Prośba Pawła z 2.01: „zupelnie inna serie zwiazana z nasza gra, w tym miescie bez papa frityt i patryka”. Bohater to Marek, mroczny elf z gry. W każdym odcinku ginie inaczej i od razu wstaje w swoim łóżku, tak jak gracz po przegranej walce. Bez krwi i bez cudzych dźwięków. Po scenariuszu odcinka 1 Paweł napisał: „dobra dawaj budujmy to o marku”.

- **Stałe punkty:** „W tym miasteczku Marek ginie codziennie” → licznik → okrzyk MAREEEK → łóżko → puenta. Przypięte pytanie: „Jak ma zginąć Marek jutro?”.
- **Odcinek 1, „Marek przeżył” (28,8 s, zbudowany, czeka na ocenę Pawła):** Marek ginie od maczugi trolla, galarety, kowala i jajka, a licznik rośnie. Potem cały dzień nie ginie, miasteczko się niepokoi, a o północy wszyscy z radości go uściskują i przez to ginie. W łóżku budzi się dwóch Marków, a spod kołdry wygląda trzeci.
- **Skąd obraz i dźwięk:** Marek, koty, kowal, troll, galareta i jajko to modele z gry, a ciosy trolla to jego klip z gry. Ten sam lektor co w pierwszej serii, głos Marka i okrzyk tłumu z tego samego nagrania (ok. 1,2 kredytu). Marsz żałobny Chopina jest w domenie publicznej i gra go nasz syntezator.
- **Pliki:** `swiat/film_patryk/czasy_m1.py`, `marek1.py`, `lektor_m1.py`, `montaz_m1.py`, `potwory_blend.py`. Gotowy film, okładka i opis leżą poza repo w folderze „MAREK 1 - DO WRZUCENIA”.
- **Odcinek 2, „Trzech Marków” (pomysł):** trzy takie same łączymy w jednego lepszego (MERGE petów).
- **Odcinek 3, „Kowal ocenia Marka” (pomysł):** skala od F do SSS z kuźni.

## Dlaczego teraz
- Mem z zającem był według opisów z przełomu roku nadal blisko szczytu ([GenZ Decoded](https://genzdecoded.com/blog/patrick-the-rabbit-meme)), a o „In this town” Washington Post pisał jeszcze 30.12.2026. Dźwięk trendu żyje zwykle 7–10 dni, więc film ma sens w najbliższych dniach.
- Danych o popularności tego memu w Polsce nie znaleźliśmy.

## Powiązane
- [[00 Marketing]] · [[Konta — zestaw startowy]] · [[Filmy w Blenderze — jak je robimy]] · [[Formaty klipów]] · [[Wyniki klipów]]
