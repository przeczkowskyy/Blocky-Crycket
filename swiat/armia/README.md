# Kocia armia (nazwa robocza: Cat Army)

Następna gra Karola (D-357, D-358). Odwrócona obrona wież: gracz biegnie własnym kotem, wysyła armię i rozbija bazy domowych sprzętów. Opis, liczby i decyzje: `B&C/Wytwórnia/Pomysły/Kocia armia.md`.

**Stan:** gra działa w prywatnym miejscu Roblox „Cat Army [TEST]” (placeId `96470881820072`). To osobna gra, bez związku z miejscem CatCraftii.

| Folder | Co w nim jest |
|---|---|
| `gra/` | cały kod gry (Luau), jedyne źródło prawdy; w Studio nic nie poprawiamy ręcznie |
| `modele/` | wszystkie modele i ikony opisane kodem (three.js): koty, pudła, kuchnia, łazienka, przeciwnicy |
| `narzedzia/` | zamiana modeli na pliki do Robloxa, wysyłanie do Studio, budowa pokoi, tabela dźwięków |
| `testy/` | testy bez Studio: zasady, zapis, tempo gry |
| `testy/studio/` | bot i próby w prawdziwej grze (Play), filmy, telefon |
| `grafika/` | ikony i miniatury: `plakaty.py [nazwa …]` składa je z modeli gry (`modele/plakat.js`), 5 s, bez generatora obrazów; `sklep.py` robi ikony karnetów i produktów (`sklep/<id>.png`) |
| `pokaz/` | stary pokaz pierwszej minuty w przeglądarce |

## Kod gry (`gra/`)

| Folder | Gdzie trafia w Studio |
|---|---|
| `wspolne/` | `ReplicatedStorage.Armia` |
| `serwer/` | `ServerScriptService.Armia` |
| `klient/` | `StarterPlayerScripts.Armia` |
| `pierwsze/` | `ReplicatedFirst.Armia` (ekran ładowania) |

- **`wspolne/Dane.luau`** — wszystkie liczby: koty, pudła, szanse, bazy, ulepszenia, sklep, wydarzenia. Balans zmieniamy tylko tu.
- **`wspolne/Rachunki.luau`** — wzory: szanse po szczęściu, ceny, nagrody, kot dnia, fazy najazdu.
- **`wspolne/Bitwa.luau`** — walka, 10 kroków na sekundę. Liczy ją serwer; klient dostaje obrazki stanu przez `wspolne/Siec.luau`. Pełna armia: `B:rzucKota` (karta rzuca kotem w wieżę, liczby w `D.RZUT`), lot rysuje `Tor.luau`.
- **`serwer/Gra.luau`** — gracze, tory, otwieranie pudeł, wydarzenia, haki do prób. `Zapis.luau` — zapis postępu z blokadą sesji. `Sklep.luau` — zakupy.
- **`klient/Start.client.luau`** — łączy wszystko i prowadzi pętlę klatek.
- **Świat:** `Swiat`, `Pokoje`, `Scena`, `Tor`, `Dom`, `Kamera`.
- **Postacie i sprzęty:** `Kot`, `Armia`, `Baza`, `Bohaterowie`, `Szkielet`, `Ruch`, `Sztuczki`, `Modele`.
- **Ekrany:** `Ui`, `Hud`, `Panele`.
- **Sceny:** `Wstep` (początek z Królem), `Otwieranie` i `Bum` (pudła, półka, popisy kotów), `Wydarzenia` (deszcz ryb, złota minuta), `Najazd` (Król dla całego serwera).

## Jak wdrożyć zmianę
1. W Studio musi być otwarta tylko ta gra i zatrzymany Play.
2. `python -B swiat/armia/narzedzia/wdroz.py` wysyła skrypty i sprawdza, czy Studio ma to samo co dysk.
3. Zapisać miejsce (Ctrl+S) i opublikować (Alt+P). Dowodem publikacji jest nowa wersja miejsca z polem `published`.

**Nowe modele:** opis w `modele/*.js` → `narzedzia/koty2.py` (koty i pudła), `lazienka.py` albo `dodatki.py` → wgranie pliku GLB → numer do `narzedzia/zasoby.json` → `wdroz.py dodatki`. Podgląd bez Studio: `modele/podglad.html`. Po zmianie układu pokoju (`narzedzia/miejsce.luau`) trzeba `wdroz.py miejsce`.

> Uwaga: nazwa `lodowka` należy do pudła Midnight Fridge **i** do mebla w kuchni. Pełny `eksport.py` nadpisałby mebel pudłem, dlatego nowe rzeczy dokładają osobne skrypty.

## Testy
Z folderu `swiat/armia`, potrzebny program `luau` (interpreter Luau):

- `luau testy/siec.luau` — sieć, szanse sumują się do 100%, umiejętności kotów w walce.
- `python -B testy/zapis.py <ścieżka do luau>` — zapis: awarie, dwa serwery naraz, przerwane zakupy.
- `python -B testy/tempo_mediana.py <ścieżka do luau> 200 '' 8` — ile trwa gra od zera, z wielu prób.

**W Studio (tylko Play):** gra wystawia haki `PlayerGui.ArmiaProba` (klient) i `ServerScriptService.Armia.ArmiaProba` (serwer). Działają wyłącznie w Studio. Przykłady: serwer `{ wydarzenie = 2, boty = 5 }` woła Króla z pięcioma udawanymi graczami, `{ etap = 11, rekord = 10, swiat = 2 }` przenosi do łazienki.

**Narzędzia prób** (`testy/studio/`, wynik w `testy/studio/wynik/`, poza gitem, bo zrzuty pokazują nazwę konta):

| Polecenie | Co robi |
|---|---|
| `play.py start czekaj`, `play.py stop`, `play.py stan '<json>'` | Play z wyciszonym Studio, start od podanego postępu |
| `bot.py <nazwa> <minuty>` | bot gra od zera prawdziwymi kliknięciami, arkusze zrzutów i dziennik |
| `kroki.py <nazwa> krok …` | kliknięcia po napisach i zrzuty na jeden arkusz |
| `popisy.py [nr pudła albo id kota …]` | popis każdego kota z bliska na jednym arkuszu |
| `film.py`, `odcinki.py`, `najazd_film.py` | nagrania z dźwiękiem i arkusze klatek |
| `glosnosc.py <film>` | głośność nagrania i przester; cel: ok. -16 LUFS, 0% obciętych |
| `plynnosc.py <urządzenie> <jakość>` | klatki na sekundę na symulowanym telefonie |
| `studio.py luau telefon.luau` / `komputer.luau` | symulowany iPhone i powrót; na telefonie `PRZES=59` |

**Bez dostępu do zapisu:** w Studio gra pisze „Saving is off”. To normalne, w opublikowanej grze zapis działa.

## Przed publicznym otwarciem
- [ ] `D.PROBA = false` w `Dane.luau`; dziś sklep rozdaje wszystko za darmo.
- [ ] Założyć 5 karnetów i 10 produktów, wpisać numery w `Dane.luau`. Ikony, nazwy, opisy i ceny są gotowe (`grafika/sklep/`, `Dane.luau`). Agent zrobi to sam, gdy Karol włączy w Studio uprawnienia asystenta do karnetów i produktów.
- [ ] Ustawić 8 graczy na serwer (jest 8 torów, a miejsce wpuszcza dziś 60).
- [ ] Próba z dwiema prawdziwymi osobami i próba zakupu.
- [ ] Nazwa, ikona, miniatury, opis i ankieta wiekowa (losowania płatne). Propozycje: `grafika/` i notatka „Kocia armia” w sejfie.
- [ ] Udostępnić asystentowi Studio folder `swiat/armia/grafika` (Assistant Settings → MCP Permissions → Local file access). Bez tego nie może wgrać ikon, miniatur ani obrazu `ladowanie.jpg`, który ma zastąpić tło ekranu ładowania.
- [ ] Włączyć automatyczne tłumaczenie w ustawieniach gry (Creator Hub), żeby grało więcej krajów.

## Pokaz w przeglądarce (`pokaz/`)
`python -m http.server 8899 -d swiat/armia/pokaz`, potem `http://127.0.0.1:8899`. Zrzuty bez człowieka: `narzedzia/seria.py` i `narzedzia/naczas.py` (Python z `playwright` i Edge).

## Licencje
three.js r170 (MIT), Luckiest Guy (Apache 2.0), Nunito (OFL 1.1). Dźwięki w grze: darmowa biblioteka Roblox (spis w `gra/klient/DaneDzwiekow.luau`).
