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
Prośba Pawła z 2.01: każdy odcinek ma wstęp „W tym miasteczku…”, okrzyk PATRYYYK i piosenkę Papa Fritasa. Film 2 już tak wygląda, więc jest odcinkiem 1. Scenariusze czekają na akceptację Pawła.

**Stałe punkty:** wstęp z dziwną zasadą miasteczka (0–3 s) → kłopot → piosenka przy wejściu Papa Fritasa (3 s) → okrzyk kota (ok. 2 s) → reakcja Patryka → morał i logo.

### Odcinek 2: „Kapustka +10” (ok. 28 s)
| Czas | Obraz | Lektor |
|---|---|---|
| 0–3 s | kuźnia, kowal wali młotem | W tym miasteczku kowal potrafi ulepszyć wszystko. |
| 3–6 s | kot odbiera lepszy miecz, Patryk kładzie kapustkę na kowadle | Kot przyniósł miecz i dostał lepszy miecz. A Patryk przyniósł kapustkę. |
| 6–9 s | uderzenie, napis +1 | Kowal się zaśmiał, ale uderzył młotem i kapustka urosła. |
| 9–12 s | +5, blask, +10, paszcza | Patryk chciał jeszcze i jeszcze, aż kapustce wyrosły zęby. |
| 12–15 s | portal, Papa Fritas wchodzi tanecznie z workiem | PIOSENKA |
| 15–18 s | pakuje kapustkę do worka | Papa Fritas przyszedł ją ukraść i nie zauważył zębów. |
| 18–20 s | kot ostrzega na całe gardło | PATRYYYK! |
| 20–22 s | Patryk dalej myje ucho | Ale Patryk nawet nie wstał. |
| 22–23 s | ciemny ekran | CHRUP |
| 23–28 s | kapustka wypluwa frytki, Patryk śpi na niej, logo | Od tej pory to nie Patryk pilnuje kapustki. To kapustka pilnuje Patryka. |

Komentarz: „Co ulepszamy następne do +10? Napisz jedno słowo”.

### Odcinek 3: „Mama Fritas” (ok. 30 s)
| Czas | Obraz | Lektor |
|---|---|---|
| 0–4 s | koty bez strachu biją glutki, w oddali trzęsie się ziemia | W tym miasteczku nikt nie boi się potworów. Wszyscy boją się mamy. |
| 4–6 s | Papa Fritas z plastrem na głowie staje w portalu | Patryk pokonał Papa Fritasa, ale on wrócił. |
| 6–9 s | taniec pewnego siebie Papa Fritasa | PIOSENKA |
| 9–13 s | ogromny cień, Mama Fritas w wałkach i z torebką | I tym razem przyprowadził mamę. Była trzy razy większa i miała torebkę. |
| 13–15 s | koty za ławką, kot krzyczy | PATRYYYK! |
| 15–17 s | Patryk łapie miecz | Patryk złapał miecz, bo wiedział, że to już koniec. |
| 17–20 s | trzy zbliżenia, cisza | Mama spojrzała na Patryka. Na kapustkę. I na syna. |
| 20–22 s | mama łapie syna za frytkę | UKRADŁEŚ ZAJĄCZKOWI KAPUSTKĘ?! |
| 22–26 s | Papa Fritas sadzi kapustki, mama pilnuje z torebką | Papa Fritas przepraszał cztery godziny i posadził sto nowych. |
| 26–30 s | Patryk i mama razem jedzą frytki, logo | Więc nigdy nie zaczynaj z Patrykiem. Bo powie twojej mamie. |

Komentarz: „Kto przyjdzie następny: Dziadek Fritas czy Ciocia Frytka?”

- **Do zbudowania:** kowal z kowadłem, kapustka z zębami, Mama Fritas. Reszta jest z filmu 2.
- **Do sprawdzenia przed renderem:** czy przedmiot w grze da się ulepszyć aż do +10 (ulepszenie o +1 jest w D-187).
- **Dźwięki:** te same co w filmie 2. Jeśli TikTok wyciszy film 2, seria dostaje nasze zamienniki.

## Dlaczego teraz
- Mem z zającem był według opisów z przełomu roku nadal blisko szczytu ([GenZ Decoded](https://genzdecoded.com/blog/patrick-the-rabbit-meme)), a o „In this town” Washington Post pisał jeszcze 30.12.2026. Dźwięk trendu żyje zwykle 7–10 dni, więc film ma sens w najbliższych dniach.
- Danych o popularności tego memu w Polsce nie znaleźliśmy.

## Powiązane
- [[00 Marketing]] · [[Konta — zestaw startowy]] · [[Filmy w Blenderze — jak je robimy]] · [[Formaty klipów]] · [[Wyniki klipów]]
