---
status: propozycja
tags: [ui, sklep, monetyzacja, higgsfield]
źródło: "polecenie Pawła 2026-11-30 (czat z Claude Code); decyzja D-202; [[Sesja główna 2026-11-30 — zapis ustaleń]]"
---
# Okno sklepu Robux (propozycja)

## Opis
Okno zakupów za Robuxy z D-202 według polecenia Pawła z 30.11. To **makieta do akceptacji Pawła** — w grze jeszcze nic nie ma.

- **Wejście:** wagon handlarza na placu (D-202). W ciemnym oknie wagonu mrugają wielkie ślepia, przy podejściu pojawia się komiksowy napis „Pssst” z dźwiękiem; E otwiera okno.
- **Okno:** zakapturzona postać po prawej rozpościera płaszcz — podszewka płaszcza jest polem okna (grafika `SklepHandlarzOkno`). Napisy natywnie w Roblox.
- **Jedna przewijana lista** z sekcjami **BUNDLES / GAME PASSES / GEMS**. Trzy zakładki u góry nie przełączają widoku, tylko **przewijają listę do sekcji** (Paweł: „żeby to UI było rozwijaną listą”).
- **Karta produktu:** ikona, nazwa, krótki opis, zielony przycisk z ceną w Robuxach wprost. Bez losowań (D-015).
- **Makieta:** była w `assets/makiety/2026-11-30/makieta_sklep.jpg` — folder usunięty 8.12.2026 na prośbę Pawła (cały UI idzie pod Candy Sky); plik został w historii gita.

### Produkty na makiecie (atrapy — nazwy i ceny robocze)
| Sekcja | Produkt | Ikona |
|---|---|---|
| Bundles | Starter Pack · Mega Pack | `ShopIconStarter` · `ShopIconMega` |
| Game Passes | VIP · 2x Gold · 2x Luck · większy magazyn petów | `ShopIconVip` · `ShopIconGold2x` · `ShopIconLuck2x` · `ShopIconPetBag` |
| Gems | garść · worek · skrzynia | `ShopIconGemsS` · `ShopIconGemsM` · `ShopIconGemsL` |

## Grafiki (Higgsfield, Nano Banana 2.1, 1 wariant, 30.11.2026)
Format [[Instrukcja promptów — Glossy Ink|Glossy Ink]]: stały początek + środek niżej + stały koniec i negative. Referencja stylu `assets/refs/KeyArt_ref.jpg`. Obróbka: `tools/drzewko_sklep_assets.py` → `assets/processed/SklepRobux/`.

- **`SklepHandlarzOkno`** (16:9, 2k) — środek promptu: zakapturzony handlarz w fioletowej szacie ze złotą lamówką stoi po prawej, twarz w cieniu kaptura, widać tylko dwoje świecących żółtych oczu; jedną ręką rozpościera płaszcz w lewo jak kurtynę — rozpostarty płaszcz to jeden duży, pusty panel o ciemnogranatowej podszewce (trzy czwarte obrazu), bez kieszeni, przedmiotów i napisów.
- **`SklepRobuxCzesci`** (16:9, 2k; Paweł 30.11: przyciski i środek wygenerowane, nie rysowane) — arkusz części w stylu płaszcza: szyld z napisem „PSSST... WANNA BUY?” (napis w grafice na wyraźną prośbę Pawła), pigułka zakładki złota i fioletowa, zielony przycisk kupna, czerwony X, karta-kieszeń z klapką i szwem, wstęga nagłówka sekcji. Cięcie: `tools/drzewko_ikony_assets.py` → `Sklep*.png`. Napisy na zakładkach, kartach i cenach zostają natywne.
- **`SklepRobuxIkony`** (1:1, 2k) — arkusz 3×3: skrzynka startowa z mieczem i miksturą, złota skrzynia z klejnotami i jajkiem, korona na poduszce, monety z zieloną podwójną strzałką, koniczyna z podwójną strzałką, plecak petów, garść diamentów, worek diamentów, skrzynia diamentów.

## Wersja Candy Sky — makieta 8.12.2026 (przyjęta: D-260, w grze od 9.12.2026)
Polecenie Pawła z 8.12 (czat z agentem): ostatnie okno z lewych przycisków HUD pod nowy styl. Raport `r-20261208-223932-fcfe`, pytanie 196, obraz `assets/makiety/candy-sky/11_okno_sklepu.jpg`.
- **Okno:** ta sama ramka, żółty baner „SHOP” i przycisk X co pozostałe okna (D-258); u góry po lewej tekst handlarza „PSSST... WANNA BUY?”, po prawej licznik Diamentów gracza z „+”.
- **Układ:** trzy sekcje na jednym ekranie, bez przewijania i bez zakładek — BUNDLES (2 duże karty), GAME PASSES (4), DIAMONDS (3). Gdy produktów przybędzie, lista przewija się w pionie, a nagłówki sekcji zostają.
- **Karta produktu:** ikona w polu, nazwa, krótki opis, zielony przycisk z ceną; naklejki ONE TIME, POPULAR, BEST VALUE. Znak waluty na makiecie jest zastępczy — w grze natywny znak Robuxa.
- **Poprawka 8.12 (Paweł: „tego handlarza charakterystycznego upchnąć, żeby to jakoś fajnie się wpasowywało”), raport `r-20261208-224528-02e6`:** zakapturzony handlarz ze świecącymi oczami zagląda zza górnej krawędzi okna, nad tekstem „PSSST... WANNA BUY?”. Głowa wycięta z `assets/processed/SklepRobux/SklepHandlarzOkno.png` — bez nowej generacji; w grze osobny obraz pod oknem (może mrugać jak ślepia w wozie).
- **Przyjęta 8.12 (D-260, Paweł: „Makieta sklepu akceptuje”)** w wersji z handlarzem. Produkty i ceny zostają atrapami; budowa dopiero na hasło Pawła.
- **Uwagi agenta (D-114):** (1) znika okno-płaszcz handlarza z 30.11 — z postaci zostaje tekst u góry i wóz na placu; zysk: jeden styl okien i cała oferta widoczna naraz; (2) naklejki są zwyczajem sklepów w grach Roblox, ale „ONE TIME” wymaga pilnowania zakupu po stronie serwera; (3) produkty i ceny to dalej atrapy (D-036, D-086).
- **Jak powstała:** bez nowej generacji — ikony `assets/processed/SklepRobux/ShopIcon*.png` z 30.11, części okna z arkusza drzewka; skrypt w `scratchpad` sesji (`sklep_candy_makieta.py`).

## Do ustalenia
- **Co naprawdę sprzedajemy** i za ile (D-036, D-086) — produkty na makiecie to atrapy; pakiet startowy nie może przeskakiwać Strażnika Lasu (uwaga przy D-202). Propozycja listy i cen w trzech wariantach (D-288, 16.12): [[Sklep za Robuxy — lista i ceny (propozycja)]], wybór w pytaniu 236.
- **Miejsce wagonu:** plac pod wózek jest w repozytorium od 30.11 (agent Karola: wolne 14 × 10 st, współrzędne `plac_handlarza` w `swiat/miasteczko_bazar/znaczniki.json`) — wóz stoi od 5.12 (środek 958,5; −672,3, okienkiem do uliczki).
- **Dźwięk „Pssst”:** z biblioteki Roblox albo wygenerowany (Paweł dopuścił oba).

## Stan implementacji
- [x] 2026-12-17 (agent Karola, Karol: „wiele komponentów miga i buguje się podczas otwierania sklepu”): **sklep nie miga przy otwarciu.** Pomiar na telefonie w Studio: przy pierwszym otwarciu 20 obrazków (tła kart, zielone guziki cen, handlarz) doczytywało się 0,4 s na oczach gracza. Rozgrzane wcześniej przez `PreloadUI`, wypadały z pamięci, gdy po nich rozgrzewało się ok. 1000 ikon. Teraz `CandyRama` ściemnia tło od razu, a płyta okna wyskakuje z kompletem grafik (czekanie 9–20 ms, najdłużej 0,6 s). `PreloadUI` po ikonach rozgrzewa okna drugi raz. To samo działa w Index, kuźni, Enchanterze i tablicy questów. Napisy kart na telefonie mają ok. 6 px: pytanie 246.
- [x] 2026-11-30: grafiki wygenerowane i obrobione (okno-płaszcz, 9 ikon, 7 części okna z szyldem), makieta okna w drugiej wersji
- [x] 2026-11-30: makieta przyjęta przez Pawła („wygląda naprawdę fajnie”), grafiki wgrane po jego „tak”
- [x] 2026-11-30 (noc): **okno w grze pod przyciskiem Shop w HUD** (Paweł: „żeby na razie otwierał się z przycisku”) — `src/client/SklepRobuxClient.client.luau`, oferta-atrapy w `src/shared/SklepRobuxDane.luau`; przewijana lista, zakładki przewijają do sekcji i podświetlają się przy przewijaniu; przycisk kupna na razie tylko odpowiada napisem handlarza
- [x] 2026-12-05: wóz handlarza na placu (`Workspace/WozHandlarza`, `swiat/woz_handlarza/`): ślepia mrugają i wodzą za graczem, dymek „Pssst...”, towary na ladzie, miecze w beczce i tarcze o skrzynię, E przy ladzie otwiera to okno (`src/client/WozHandlarzaClient.client.luau`)
- [x] 2026-12-09 (Paweł: „dajemy okno […] sklepu za robux”): **okno w stylu Candy Sky** według makiety `11` — części wygenerowane w Higgsfield z makietą jako wzorem (`assets/processed/CandyOkna/Skl*`), rama `CandyRama`, `SklepRobuxClient` i `SklepRobuxDane` przepisane: trzy sekcje na jednym ekranie, naklejki, licznik Diamentów z „+” (miga kartami Diamentów), handlarz zza okna, przycisk kupna dalej odpowiada tylko napisem. Próba Play na komputerze bez błędów; przy niskim oknie widać tylko kaptur handlarza — telefon do obejrzenia. Raport `r-20261209-224149-206d`.
- [x] 2026-12-23 (polecenie Pawła: „zakladka kody zamiast napisu pss bu smth w menu sklepu”): zakładka CODES stoi w nagłówku pod handlarzem, w miejscu „PSSST... WANNA BUY?”. Handlarz odzywa się tylko po zakupie albo kodzie. Przy zamkniętym oknie podziękowanie pokazuje wspólna pigułka ([[Wiadomości i szyldy Candy (propozycja)]])
- [ ] Prawdziwy dźwięk szeptu „Pssst” (dziś zastępcze magiczne „dzyń”)
- [x] 2026-12-18 wieczór (agent Karola, Karol: „Zaprojektuj i optymalizuj sklep roblox, tak aby faktycznie już można było w nim kupić fizycznie”): **prawdziwe produkty i zakupy na serwerze.** W oknie tylko to, co po zakupie działa: AUTO PASS i SKIP PASS (Game Passy), Diamenty 150 / 700 / 3 000 (Developer Products); atrapy usunięte. Numery i ceny robocze: [[Sklep za Robuxy — lista i ceny (propozycja)]], sekcja „W grze od 18.12”. Guzik pokazuje cenę z Roblox (cena w kraju gracza), kupiony karnet ma „OWNED”, po zakupie handlarz dziękuje („THANK YOU! +700 DIAMONDS”). Klient podaje serwerowi tylko id pozycji; okno zakupu otwiera serwer (`src/server/SklepRobux.server.luau`). Paczki Diamentów: jeden `ProcessReceipt` w całej grze, numer zakupu trafia do profilu gracza razem z Diamentami i profil zapisuje się od razu (`StanGracza/Sygnaly/ZapiszTeraz`), dopiero potem Roblox dostaje „przyznane” — ten sam zakup drugi raz nic nie daje, a przy kłopocie z zapisem Roblox ponawia. Karnety: sprawdzenie przy wejściu (z ponowieniami) i po zakupie (`src/server/Przepustki.server.luau`). Gracze z krajów z ograniczeniem płatnych losowań nie kupią Diamentów (węzeł LUCKY FIND w drzewku), karnety tak.
- [ ] Ikony karnetów i paczek w oknie zakupu Roblox (dziś domyślne) — wgrać w Creator Hub z `assets/processed` (`HexAutoFight`, `HexSkipFight`, `ShopIconGemsS/M/L`)
- [x] 2026-12-19 14:00 (agent Karola, D-306): **cztery nowe produkty w oknie.**
  - Sekcja BUNDLES: STARTER PACK (naklejka „ONE TIME”) i 2X EXP 30 MIN.
  - W GAME PASSES doszły VIP i 2X EXP.
  - Okno pokazuje tylko produkty, które Roblox ma w sprzedaży. Produkt zdjęty ze sprzedaży znika z okna, a pusta sekcja się chowa.
  - Graczowi bez prawa do Diamentów karty pokazują opis bez Diamentów.
  - Nad paskiem EXP w HUD jest plakietka „2X EXP mm:ss” z odliczaniem boostu.
  - Na telefonie opisy i naklejki mają ok. 12,6 px (było ok. 11), karty są wyższe: pomiar `ui_okna_telefon.py`, próg 12 px, wynik OK.
  - Produkty, ceny i działanie: [[Sklep za Robuxy — lista i ceny (propozycja)]], sekcja „W grze od 19.12 (D-306)”.
- [x] 2026-12-24 (agent Pawła, D-332, D-333, D-334, D-336): **sklep premium według makiety 48.**
  - Kolejność listy: STARCANDY EGG, set klasy, rasa Demigod, potem BUNDLES, GAME PASSES i DIAMONDS. Pasek przewijania po prawej.
  - Zakup x1: scenka wyklucia na wyspie w chmurach z modelem jajka i peta, potem powrót do sklepu. x5 i x10 dalej pokazują listę „YOUR NEW PETS”. Plansza z gry: `swiat/jajka_candy/filmy/premium_w_grze.jpg`.
  - Karta jajka: sześć petów z szansami i premią, ODDS z pełną tabelą, trzy przyciski x1 / x5 / x10. Karty nie widzi gracz, któremu Roblox zakazuje płatnych losowań.
  - Karta setu: zakładki WARRIOR / SCOUT / MAGE (pierwsza klasa gracza), baner z kotkiem i kwadraciki części. Najechanie albo stuknięcie pokazuje kartę przedmiotu z ocenami F.
  - Obrys: ciemna linia wokół całego pola okna (`CandyRama.obrysPola`) i całej karty setu. Ikona części zajmuje 62% kwadratu.
  - Pozycja bez produktu w Roblox ma szary przycisk COMING SOON.
- [x] 2026-12-26: jajka, Demigod i trzy sety są w sprzedaży (zgoda Pawła 25.12, prośba Karola 26.12). Trzy nowe mikstury czekają na wydanie nowej wersji.
- [x] Produkty w Roblox: jajko x1 / x5 / x10 i karnet Demigod (24.12, zgoda Pawła), do 26.12 wyłączone ze sprzedaży. Zakłada je i przełącza sprzedaż `tools/produkty_roblox.py`, numery są w `src/shared/SklepRobuxDane.luau`.
- [x] Karnety trzech setów i ikony wszystkich siedmiu produktów (24.12, zgoda Pawła). Ikony składa `tools/ikony_produktow.py`.
- [x] Włączenie sprzedaży — 26.12.2026 (jajka, Demigod, sety, trzy mikstury).
- [x] 2026-12-26 wieczór (agent Karola, D-356): **pokaz po zakupie i set tylko dla swojej klasy.**
  - Każdy zakup ma pokaz na cały ekran: „THANK YOU!”, ikona, dźwięk, konfetti (`src/client/OdslonaZakupu.luau`). Czeka, aż ekran będzie wolny; w walce się chowa.
  - Set i STARTER PACK: „OPEN!”, części wyskakują po kolei, potem „WEAR IT ALL!” albo „LATER”.
  - Rasa Demigod: „USE IT NOW!” od razu zmienia rasę.
  - Paczki 5 i 10 jajek: na wyspie pękają trzy jajka z najrzadszymi petami paczki, potem lista „YOUR NEW PETS”.
  - Cudza klasa: szary przycisk „MAGE ONLY” zamiast ceny; serwer odmawia z powodem `klasa`.
  - Pokaz wychodzi także przy otwartym sklepie; gdy zajęta jest tylko kamera, czeka najwyżej 8 sekund.
  - Dotknięcie wnętrza okna już go nie zamyka (dotyczyło wszystkich okien na `CandyRama`), zamyka X i dotknięcie obok.
  - Na telefonie pigułki mikstur u góry ekranu pokazują sam czas, bo z nazwą się nie mieścił.

## Powiązane
- [[Okno drzewka umiejętności]] · [[HUD]] · [[Retencja i monetyzacja — co wolno i co działa]] · [[Rejestr decyzji]] · [[Pipeline assetów]] · [[00 Start]]
