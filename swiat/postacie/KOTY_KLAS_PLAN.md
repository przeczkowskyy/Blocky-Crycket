# Koty klas — plan do „same koty” (D-207)

> **Status: propozycja (plan agenta, 1.12.2026).** Cel: gracz każdej klasy jest kotem w świecie i w walce, ze swoją
> bronią i strojem, a każde nakrycie głowy jest kocie. Ludzkie modele zostają w repo, ale nie w grze.

## Stan na 1.12.2026 (sprawdzone w repo i w Studio)

| Obszar | Stan | Czyje |
|---|---|---|
| **Świat — postać gracza** | **Gotowe dla wszystkich trzech klas.** Po wyborze klasy i rasy każdy gracz chodzi kotem swojej rasy (7 wzorów `KotyRasSwiat.Race_*`, wspólny szkielet i klipy Kota-Maga: spoczynek, chód, bieg, skok, spadanie, upadek). W łapie broń startowa klasy (`Weapon_<Klasa>_Kot`: kij z kamieniem, proca, kostur) albo broń od kowala; slot „1” ją wyjmuje i chowa. | Paweł (`KotRasySwiat`, 26.11) |
| Świat — ludzki bohater klasy | Pakiet `swiat/bohater_swiat` (Rycerz i Zwiadowca z ciałem człowieka, Kot-Mag) stoi w Studio; w czasie gry wyłączał go serwer kotów ras, a wróciłby po wyłączeniu podglądu kotów. **Od etapu 1 wyłączony na stałe** (zostaje w repo). | Karol |
| Wybór klasy | Koci Rycerz i koci Zwiadowca (`kot_klasy.py`) w selektorze; ludzkie wzory `*_ludek` leżą nieużywane w `WyborKlasyModele`. | Paweł |
| **Walka** | Mag = kot rasy gracza (29.11). **Rycerz i Zwiadowca walczą ciałem człowieka** — inny szkielet, ich klipy (cięcie, tarcza, strzał) są na ludzkim szkielecie. Największa luka. **Od etapu 2 (1–2.12) wszystkie trzy klasy walczą kotem** (niżej). | Karol (`test_walki2`) |
| Bronie na kocie | Kowal: 5 broni Maga i 5 Zwiadowcy (`BronieKlas`). **Brak broni Wojownika** — 5 mieczy z puli wojownika istnieje tylko jako modele w Blenderze. | Karol |
| Zbroje i stroje na kocie | `StrojeKota`: zestawy Ucznia (Mag), Tropiciela (Zwiadowca) i 8 zestawów Lasu (4 Maga, 4 Zwiadowcy). **Brak zbroi Wojownika** — 5 zestawów na kocie gotowe w Blenderze (`pula_wojownika*.py`), nie w grze. | Paweł (moduł), Karol (modele) |
| Nakrycia głowy | Hełmy wojownika już kocie (osłony uszu). Kapelusze i kaptury w `StrojeKota` — do przeglądu pod D-207; czapka Zwiadowcy do lekkiej poprawy. | Paweł / Karol |
| Strój w oknie ekwipunku | Dziś przymierzalnia (`stroje_proba`) i kowal piszą atrybut `StrojProba_<klasa>`; okno ekwipunku stroju nie zmienia. | Paweł (okno), Karol (umowa atrybutu) |
| Klipy w prawdziwej grze | Klipy kota rejestrowane sposobem działającym **tylko w Studio** — przed wydaniem trzeba je wgrać jako animacje (łączy się z pytaniem 90). | wspólne |

## Etapy

| # | Etap | Kto | Czas | Tokeny |
|---|---|---|---|---|
| 1 | **Ludzki bohater zdjęty ze świata** (wyłącznik pakietu domyślnie wyłączony, także po odbudowie) + próba w Play: trzy klasy chodzą jako koty z bronią | agent | ok. 1 h | 0,2–0,3 mln |
| 2 | **Kot-Wojownik i Kot-Zwiadowca w walce** (wariant A): aktor walki na szkielecie kota z bryłami rasy i bronią klasy; klipy umiejętności Wojownika i Zwiadowcy na kocim szkielecie (cięcie, blok, strzał z procy i łuku, unik) generowane kodem jak klipy ruchu kota; choreografie bez zmian w danych umiejętności. Próba walki 111 punktów. Wariant B (pełni aktorzy z Blendera) — 10–14 h, nie polecam przed wydaniem | agent | 4–6 h | 0,6–1 mln |
| 3 | **Bronie i zbroje Wojownika w grze**: 5 mieczy puli → `BronieKlas` (wgranie modeli — zgoda Karola z 14.11), 5 zestawów zbroi na kota → dane strojów kota (moduł Pawła: dopisek za jego zgodą albo osobny moduł czytany przez klienta kotów) | agent + Paweł | 3–5 h | 0,4–0,6 mln |
| 4 | **Każde nakrycie głowy kocie**: przegląd kapeluszy, kapturów i hełmów (uszy w materiale, D-156, D-183), poprawka czapki Zwiadowcy | agent | 2–3 h | 0,2–0,4 mln |
| 5 | **Strój w oknie ekwipunku, bez przymierzalni**: okno Pawła zapisuje założone przedmioty w tym samym atrybucie co dziś kowal; przymierzalnia wyłączona, jej moduł ubierania zostaje dla walki | Paweł (okno), agent (wyłączenie przymierzalni) | 2–4 h | 0,2 mln po stronie agenta |
| 6 | **Sprzątanie i regresja**: ludzkie aktory walki i wzory `*_ludek` poza grą (zostają w repo), wgranie klipów kota przed wydaniem, regresja całości w Studio | agent + osoba z prawem wgrania animacji | 2–3 h | 0,3 mln |

**Kolejność:** 1 → 2 → 3 → 4 (można razem z 3) → 5 (gdy Paweł ma okno) → 6. Etap 2 przed 3, bo D-207: zbroje modelować raz, na kocie,
który już walczy. Razem ok. 14–22 h pracy i 2–3 mln tokenów — przy limicie tygodniowym rozłożyć na kilka dni.

## Etap 1 — wynik (1.12.2026)

- **Zrobione:** wyłącznik ludzkiego bohatera w Studio ustawiony na `false` (punkty historii przed i po), `zbuduj.py`
  buduje pakiet domyślnie wyłączony; testy pakietu bez Studio 36 × OK, `--sucho` OK. Miejsce zapisane (wersja 764),
  nie opublikowane.
- **Próba w Play — nie przeszła do końca, z powodu Studio, nie gry:** okno Studio było zminimalizowane, po
  przywróceniu bez fokusu widok gry miał 1 × 1 piksel i nie rysował klatek (0 klatek rysowania na sekundę). Klient
  kotów ras składa kota w pętli rysowania, więc bez rysującego widoku kot nie powstaje i zrzutów nie ma. Sprawdzone
  w Play: zapis próby wyłączony (prawdziwy zapis nietknięty), wybór Wojownika i rasy Człowiek zdalnymi zdarzeniami
  jak z ekranu wyboru, ludzki bohater się nie pojawił (0 bohaterów), konsola klienta bez błędów (jedno ostrzeżenie HUD o ekranie
  ładowania, poza naszymi pakietami). Sprawdzone
  w Edit: 7 wzorów ras ma zaczep broni i klipy ruchu, broń kota każdej klasy jest (Wojownik 29 brył, Zwiadowca 21,
  Mag 62).
- **Do powtórzenia** przy widocznym oknie Studio z widokiem gry: trzy klasy jako koty, ruch, broń, kamera, nazwa.

## Etap 2 — wynik (1.12–2.12.2026, wariant A)

- **Zrobione:** aktor walki Wojownika i Zwiadowcy to kot na szkielecie Kota-Maga — ten sam mechanizm co u Maga
  (bryły rasy gracza przenoszone na kości aktora, broń startowa ze świata `Weapon_Warrior_Kot` / `Weapon_Scout_Kot`
  w łapie, broń od kowala jak u Maga). Moduły `kot_walka.py` (wspólne), `kot_wojownik.py`, `kot_zwiadowca.py`; tabela
  `swiat/test_walki2/aktorzy.py` (`AKTORZY_KOTY`, `AKTORZY_GRY`), dane `dane/kot_wojownik.json`, `dane/kot_zwiadowca.json`
  (bez Blendera — klipy kodem z kluczem w każdej klatce). Ludzcy aktorzy zostają w repo (`AKTORZY`, `dane/wojownik.json`,
  `dane/zwiadowca.json`) jako dane odniesienia innych pakietów; w Studio i w grze ich nie ma.
- **Klipy (30 kl./s):** Wojownik — `atak` cięcie 0,8 s (trafienie 0,33 s), `ciecie` 1,0 s (0,5), `miazdzacy_cios`
  1,47 s (wyskok, uderzenie z góry 0,8), `kamienna_skora` 1,2 s (tupnięcie 0,47), `blok` parada kijem 0,8 s (cios
  w kij 0,3); Zwiadowca — `atak` szybki cios 0,67 s (0,27), `uderzenie_z_gory` 1,2 s (0,73), `strzal` (zatruta
  strzała) 1,4 s (wypuszczenie 0,9 — kot staje bokiem, bo łapy są za krótkie na procę oburącz), `skupienie` 1,2 s
  (0,47); wspólne z Kotem-Magiem: `wiwat` 1,0, `unik` 0,93, `trafienie` 0,67, `upadek` 2,0 (broń wypada z łapy),
  spoczynek 2,0 i chód 0,67 na pozie klasy. Choreografie, liczby walki i silnik bez zmian.
- **Tarczy nie ma** (kot w świecie jej nie nosi): blok Wojownika to parada kijem; odtwarzacz bez punktu `Tarcza` sam
  pokazuje paradę przy broni.
- **Wynik prób:** patrz „Etap 2 — próby” niżej.

### Etap 2 — próby (2.12.2026)

- **Bez Studio:** `test_aktorow.py` 20 × OK (w tym 5 nowych testów kotów: szkielet jak Kot-Mag, klip każdej
  umiejętności z silnika, chwile wewnątrz klipów, punkt Bron na broni w każdej klatce, broń poza głową);
  `test_odtwarzacza.py` 20 × OK (4644 dzienniki); silnik `tools/walka/test_walki.py` 73 × OK (bez zmian);
  `zbuduj.py --sucho` i `--sucho --publikacja` OK (blok prób wycięty). Kontrola przenikania na ciałach kotów ras
  ze świata (Człowiek, Elf, Ork): czysto, poza muśnięciami włosów elfa i koszulki ≤ 0,08 studa.
- **Studio, Edit:** pełna budowa kontenera TestWalki2 (wersja do prób, bez `--publikacja`); `test_rasy_edit.py`:
  7 ras × 3 klasy OK — bryły rasy na kościach (odchylenie 0), szkielet i punkty jak w szablonie, broń startowa na
  `StaffPivot` w tym samym miejscu co broń szablonu, broń od kowala Maga i Zwiadowcy (łuk z wieszaka).
- **Studio, Play** (`testy/proba_kotow_play.py`, znacznik próby — zapis wyłączony): 4 walki w Lesie z Leśnym
  Slime'em — Wojownik/Człowiek, Zwiadowca/Człowiek, Wojownik/Elf, Zwiadowca/Mroczny elf: aktor gracza jest kotem
  (21 kości z Tail, uszami i StaffPivot, atrybut rasy, 153–309 brył rasy), broń startowa w łapie (spaw do
  StaffPivot, mediana odległości od łapy 0,10–0,15 studa), zagrane klipy z dziennika aktora (idle, atak, blok,
  ciecie, trafienie, uderzenie_z_gory, unik, wiwat, upadek), staw ramienia w ruchu, wynik klienta = wynik serwera
  (3 wygrane, 1 przegrana Zwiadowcy poz. 1), niezgodności many i pasków 0, błędy obsługi 0. Wszystkie klipy obu
  kotów zagrane ręcznie w Play z długościami z tabeli; konsola bez błędów naszych pakietów. Widok rysował 15 kl./s
  (okno przywrócone w tle) — próby oparte na danych z gry.
- **Obraz:** zrzuty z 2 walk w Lesie (Wojownik/Człowiek: spoczynek, cięcie, „Cięcie”; Zwiadowca/Elf: spoczynek,
  cios, „Uderzenie z góry”) w raporcie panelu r-20261202-002145-efbe; reszta klipów sprawdzona tylko danymi.
  Miejsce zapisane (wersja 767), nieopublikowane.

## Etap 3 — wynik, część 1 (2.12.2026): ruch ataku według broni (D-222) i miecze Wojownika

- **Rodzaj broni** — jedno miejsce `swiat/postacie/kot_bronie.py` (jawna lista id → rodzaj + zgadywanie po nazwie dla
  broni spoza listy); w katalogu kowala `bronie_klas_sklep.json` nowe pole `rodzaj`. Startowe: kij z kamieniem —
  `mlot`, proca — `proca`, Mag — `kostur`. Miecze: Sztacheta, Kordelas, Giermek — `miecz`; Tasak Rzeźnika — `topor`
  (tasakiem się rąbie); Pogrzebacz z Kominka — `dzida` (kłuje). Zwiadowca: nóż — `miecz`, sztylet — `sztylet`,
  łuki — `luk`. Mag zawsze `kostur` (klipy bez zmian).
- **Klipy rodzaju** (kod, 30 kl./s, chwila trafienia / wypuszczenia): Wojownik `atak` cięcie 0,8 s (0,33), `atak_mlot`
  uderzenie z góry 0,8 s (0,40), `atak_topor` rąbnięcie z zamachu 0,93 s (0,50), `atak_pchniecie` 0,73 s (0,37);
  Zwiadowca `atak_proca` 0,9 s (0,53), `atak_luk` 1,0 s (0,60), `strzal_luk` („Zatruta strzała” z łuku) 1,4 s (0,90),
  `atak_ciecie` (nóż) 0,67 s (0,33), sztylet — dawny `atak` (pchnięcie, 0,27). Łuk w LEWEJ łapie (jak w danych broni):
  łuk pionowo przed kotem, lico do celu, prawa łapa naciąga cięciwę do barku (ułożenie dłoni liczone z ułożenia łuku,
  `kot_walka.luk`); z łukiem własny spoczynek i chód (`idle_luk`, `chod_luk`) i wersje `_luk` klipów wspólnych
  (radość, unik, trafienie, upadek, uderzenie z góry, skupienie) — inaczej łuk wchodził w tułów do 0,45 studa.
  Klipy wspólne z Kotem-Magiem: broń odchylona od głowy (miecze wchodziły w głowę do 0,37). Skille Wojownika bez
  nowych klipów (cięcie, miażdżący cios, kamienna skóra, blok — sprawdzone z każdym mieczem).
- **Odgrywanie:** aktor walki zna rodzaj broni w łapie (broń od kowala → tabela `rodzajeBroni`, bez niej broń startowa
  klasy), gra klip rodzaju; proca i łuk strzelają z miejsca (choreografia `pocisk`, bez doskoku) — kamyk / strzała
  leci z broni i dolatuje w chwili trafienia z dziennika; z procy „Zatruta strzała” to zatruty kamyk. Proca od kowala
  w walce trzymana jak proca startowa (tak liczone są klipy). Liczby walki, silnik i dzienniki bez zmian.
- **Miecze w grze:** 5 modeli z `pula_wojownika` wgranych jako zasoby Model (moderacja Approved, prawo Use dla gry),
  akcesoria w `ReplicatedStorage/BronieKlas` (15 broni), katalog kowala z liczbami roboczymi (Lv 1/3/5/7/10,
  40–650 Rybek, Broń + Siła), dane przymierzalni (korekta kota w katalogu) — broń od kowala trafia na `StaffPivot`
  w walce i do łapy w świecie (klient kotów Pawła bierze ją z `BronieKlas` bez zmian). Ikon mieczy w Roblox jeszcze nie
  ma (rendery z Blendera w `wynik/pula_wojownika_<zestaw>/ikony/`).
- **Kontrola przenikania** (`kot_wojownik.py --kontrola --bron <id>`, łuk: `test_aktorow.py` KlipyWedlugBroni):
  ruch własnego rodzaju czysty dla każdej broni; zostaje: blok z tasakiem 1 klatka 0,17 studa w głowie, kamienna skóra
  z Mieczem ze Sztachety do 0,10, łuk w upadku (leżący kot) do 0,7 w ziemi, muśnięcia włosów elfa ≤ 0,08.
- **Próby (2.12.2026):** bez Studio — `test_aktorow.py` 22 × OK, `test_odtwarzacza.py` 21 × OK (4644 dzienniki),
  silnik `tools/walka/test_walki.py` 73 × OK (bez zmian), testy kowala 36, przymierzalni 30 i kuźni 14 × OK (liczby
  przedmiotów +5), `publikacja_bc.py --sprawdz` — wszystkie pakiety gotowe do wydania. Studio, Edit: `test_rasy_edit.py`
  OK. **Play** (`testy/proba_broni_play.py`, znacznik próby, broń daje haczyk kowala „daj”): 7 walk w Lesie z Leśnym
  Slime'em — kij (`atak_mlot`), Miecz Giermka (`atak`), Tasak (`atak_topor`), Pogrzebacz (`atak_pchniecie`), proca
  startowa i Proca z Gałęzi (`atak_proca`, kamyk był w scenie i zniknął, zwykły cios w stylu „pocisk”, przesunięcie
  aktora ≤ 0,42 studa), Łuk z Wieszaka (w lewej łapie, `idle_luk` i `atak_luk`, strzała była i zniknęła, 0,33 studa);
  w każdej: atrybut `RodzajBroni` jak w tabeli, broń przyspawana do `StaffPivot` (łuk do `LeftHand`), wynik klienta =
  wynik serwera, niezgodności many i pasków 0, błędy obsługi 0, konsola czysta. **Obrazu brak:** widok rysował 59 kl./s,
  ale zrzuty narzędzia Studio miały czarną scenę 3D (sam interfejs) — dwie próby (`testy/zrzuty_broni.py`), więc
  wszystko sprawdzone danymi. Miejsce zapisane (wersja 780), nieopublikowane. Kuźni w Studio nie przebudowano (strona
  Pawła): miecze są w jej danych w repo, w Studio dojdą po `swiat/kuznia/zbuduj.py --skrypty`.

## Po stronie Pawła

- Okno ekwipunku: zakładanie stroju i broni (atrybut `StrojProba_<klasa>`, ten sam co dziś kowal) — etap 5.
- Zgoda na dopisanie zbroi Wojownika do modułu strojów kota albo decyzja o osobnym module — etap 3.
- Wzory `*_ludek` w `WyborKlasyModele` — usunąć z gry albo zostawić (nieużywane).
- Klient kotów ras: broń po wejściu jest schowana (slot „1”) — czy kot ma ją mieć od razu w łapie.
- (etap 2) Strój z `StrojeKota` (zestawy Ucznia, Tropiciela, Lasu) w walce: walka pokazuje kota rasy z bronią, bez
  zestawu stroju — tak jak u Maga od 29.11. Czy strój ma być widać w walce (moduł Pawła, razem z etapem 5)?

## Zostaje po etapie 2

- ~~Łuki od kowala: klipy grają procą w prawej~~ — zrobione w etapie 3 (klipy łuku w lewej łapie, D-222).
- ~~Strzała Zwiadowcy leci z procy~~ — z procy leci zatruty kamyk (D-222). Kadr „miażdżącego ciosu” nadal liczy
  zamach 3,5 studa nad głową (dla kota to za dużo — kamera szersza niż trzeba).
- `swiat/areny_walki/kamery.py` liczy kadry z wymiarów ludzkich aktorów (`aktorzy.AKTORZY`) — przy następnej
  zmianie aren przełączyć na `AKTORZY_GRY`.
- Klipy kota nadal tylko z danych (moduł Klipy walki, Motor6D.Transform) — w walce nie potrzebują wgrania animacji;
  wgrania wymagają tylko klipy ruchu kota w świecie (etap 6).

## Bronie setów Bagna i Dżungli (3.12.2026, zlecenie Pawła 2.12, Karol 3.12: „wedle ikon UI”)

- **24 bronie** (po 4 na klasę i krainę: sety 1–3 zwykłe i set epicki) — modele według ikon z UI:
  `bronie_bagna.py`, `bronie_dzungli.py`, część wspólna `bronie_setow.py` (lista do gry, ekwipunek.json, plansze),
  plansza ikona | trzy ujęcia: `bronie_setow_ujecia.py <kraina>`. Bagno: zwykłe z ikon 29.11, epickie z arkusza 2.12
  (Kłodokłap, Rechotek, Bulgotnik; ikony wycięte bez podpisów i wgrane — `bronie_setow_ikony.json`). Dżungla: ikony
  29.11, epickie z arkusza (Ostrze Słonecznego Kamienia, Łuk Jaguara, Kostur Złotego Słońca); dawne bronie Słońca
  z katalogu sklepu zostają.
- **W grze** tym samym torem co miecze Wojownika: zasoby Model i akcesoria w `ReplicatedStorage/BronieKlas`, katalog
  kowala `bronie_klas_sklep.json` (stopień krainy, pula „Bagno, Lv 11-20” / „Dżungla, Lv 21-30”, liczby robocze),
  pula kuźni krainy (`swiat/kuznia/dane.py` na ustawieniach Pawła), przymierzalnia, walka. Łuk Zwiadowcy = broń główna
  (slot Weapon, lewa łapa, jak łuki puli Lv 1–10). Krainy w grze: `bronie_setow.W_GRZE`.
- **Rodzaj broni** — pełna lista (pytanie 154): miecz, szabla, maczeta, topór, młot, dzida, sztylet, łuk, proca,
  kostur, berło, różdżka, wędka, kij do selfie; bez nowych klipów (`kot_bronie.RUCH`: szabla i maczeta = miecz,
  berło, różdżka, wędka, kij do selfie = kostur). Szpada (Komarza Szpada) = dzida (pchnięcie).
