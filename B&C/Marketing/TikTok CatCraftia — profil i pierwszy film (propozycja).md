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

## Dlaczego teraz
- Mem z zającem był według opisów z przełomu roku nadal blisko szczytu ([GenZ Decoded](https://genzdecoded.com/blog/patrick-the-rabbit-meme)), a o „In this town” Washington Post pisał jeszcze 30.12.2026. Dźwięk trendu żyje zwykle 7–10 dni, więc film ma sens w najbliższych dniach.
- Danych o popularności tego memu w Polsce nie znaleźliśmy.

## Powiązane
- [[00 Marketing]] · [[Konta — zestaw startowy]] · [[Filmy w Blenderze — jak je robimy]] · [[Formaty klipów]] · [[Wyniki klipów]]
