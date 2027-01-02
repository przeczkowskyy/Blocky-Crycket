# Brama Leśna z kłódką i kluczem (D-170, 28.11.2026)

Scenka pierwszego otwarcia Bramy Leśnej w miasteczku. Lista Pawła z 28.11, D-170 podpisana przez Pawła i Karola. Napisy w grze po angielsku (pytanie 120).

**Skąd gracz ma klucz (jedno zdanie, od 29.11.2026):** daje go król stojący przy bramie — gracz bez klucza podchodzi do króla z wykrzyknikiem, król rzuca klucz, kot łapie (wtedy serwer zapisuje klucz w profilu), wbiega pod kłódkę i ją otwiera (rozdział „Król daje klucz”). Dawniej: klucz sam po 5 s w miasteczku.

## Król daje klucz (29.11.2026, polecenie Pawła; zastępuje klucz po 5 s i scenkę z `KluczOdStraznikaClient`)

Paweł 29.11 zlecił dopracowanie swojej poglądowej scenki „król daje klucz” i pozwolił przenieść ją do tego pakietu.
Lista jego uwag (raport `B&C/Produkcja/Raport dla Karola 2026-11-29 — zmiany u Pawła.md`, sekcja 2) i co z nią zrobiono:

| Uwaga Pawła | Jak jest teraz |
|---|---|
| król rusza jedną ręką i całą figurą | król to NPC z Blendera (`swiat/postacie/npc_krol.py`, plansze i film `wynik/npc_krol/`) z prawdziwym szkieletem R15; klip **rzut**: sięga za plecy po klucz, pokazuje go, zamach z przeniesieniem ciężaru na tylną nogę i uniesioną przednią, krok i rzut nad głową, przejście za rzut na palcach — gra składa go z klocków modułem `RigNpc` (pakiet `swiat/npc_gra`) i sama odtwarza klipy |
| kot nie ma ruchu „łapię” ani „wkładam” | kot łapie klucz obiema łapami (klip `lapie`), unosi go („GOT IT!”), biegnie pod kłódkę, **skacze, wbija klucz i wisi na nim** (`skok`, `wisi`), przechyla się z przekręcanym kluczem i spada, gdy kłódka pęka; na koniec macha królowi (`machanie`). Klipy łap: `KotScenki.luau` (KeyframeSequence na stawach awatara; kot ras Pawła przepisuje je, gdy skrypt Animate postaci jest wyłączony — ta sama droga co trening AFK, pliki Pawła bez zmian) |
| klucz wlatuje w kłódkę drugi raz | dalszy ciąg scenki bramy startuje **od przekręcenia** (`D.scena.kontynuacja`, start 3,7 s): klucz wbity przez kota zostaje w kłódce, kamera dojeżdża z ujęcia skoku |
| klucz przyznaje serwer po 5 s | klucz przyznaje **król**: klient prosi serwer („kluczOdKrola”) w chwili złapania, serwer sprawdza profil, odległość od bramy (34 st) i odstęp (`LogikaBramy.kluczOdKrola`, przypadki wzorcowe w lustrze) — wariant (a) z raportu |
| raz na sesję (życzenie na czas prób), haczyki „reset” i „dajKlucz” przy każdym wejściu nadpisują zapis | **tryb próby tylko w Studio**: atrybut kontenera `ScenkaZawsze` (≠ false) — każde wejście zaczyna od zamkniętej bramy, a stan bramy żyje tylko w pamięci serwera (nic nie jest zapisywane w profilu). Poza Studio (budowa `--publikacja`) tryb jest wyłączony: stan z profilu, scenka raz na gracza. **Od 14.12.2026 wyłączony też w Studio** (Karol: „król do bram pojawia się za każdym razem, jak wchodzę do gry”) — włącza go tylko `zbuduj.py --scenka-zawsze`. `src/server/KluczOdStraznika.server.luau` i `src/client/KluczOdStraznikaClient.client.luau` usunięte (także w Studio — `zbuduj.py --usun-scenke-pawla`, tylko gdy źródła w Studio są takie jak w repo) |
| kamera, dymki, dźwięki | ujęcia po kolei (zza ramienia kota na króla → król z bliska → z boku na obu w rzucie → kot z przodu przy złapaniu → za kotem w biegu → z boku przy skoku → K1 scenki bramy → pożegnanie → za graczem), dymki „TAKE THIS KEY!”, „GOT IT!”, „OPEN!”, „GOOD LUCK!” (grafika Pawła `DymekKomiks`), dźwięki z biblioteki Robloxa i arkusza efektów gry (`D.dzwieki`, nic nie jest wgrywane) |
| król na końcu znika w iskrach | król macha („GOOD LUCK!”), wiruje, maleje i znika w iskrach i obłoczku, kamera wraca za gracza |

Klucz, kłódka i łańcuch to modele z Blendera według arkusza Pawła (Las: klucz-żołądź, kłódka-żołądź, omszałe ogniwa —
`swiat/postacie/klucze_bram.py`, w grze `ReplicatedStorage/KluczeBram`); bez kontenera modeli scenka używa klocków z 28.11.
Gracz z kluczem i zamkniętą bramą (przerwana scenka króla, stary profil) dalej otwiera kłódkę podpowiedzią „Unlock”.

**Próba w Play 29.11.2026** (`testy/proba_krola.py --bramy-krain`, znacznik próby, nowy profil, wybór klasy i rasy klawiszem Enter): **11/11** — K01 pakiet i zgodność logiki 31/31, tryb próby; K02 kot rasy; K03 król stoi, klucza brak; K04 scenka przez wszystkie etapy (ok. 21 s); K05 klucz przyznany w chwili złapania, brama otwarta; K06 kamera za graczem, Animate włączony, postać nie zakotwiczona; K07 konsola bez błędów; B01–B04 brama do Bagna (`swiat/bramy_krain`). Stare próby (`proba_play.py`, `proba_przejscia.py`) dostają klucz haczykiem „dajKlucz” i wyłączają scenkę króla atrybutem `KrolBezScenki` (nie były powtarzane).

Uwaga do prób: okno Studio w tle nie rysuje — `RenderStepped` nie przychodzi (kot ras się nie buduje, film jest czarny), więc pętle scenek idą na `Heartbeat`.

Pliki: `zrodla/KrolBramy.luau` (król i scenka), `zrodla/KotScenki.luau` (kot gracza i klipy łap), `zrodla/RigKrola.luau`
(wygenerowany: `python -B swiat/brama_klodka/dane_krola.py`), `Moduly/RigNpc` i `Moduly/LogikaNpc` (kopie z
`swiat/npc_gra/zrodla` przy budowie). Próba w Play z filmem: `python -B swiat/brama_klodka/testy/proba_krola.py <folder poza repo> [--kowal] [--bramy-krain]`.

**W poradniku scenka jest krótka (v3, 2.01.2027):** po otwarciu bramy nie ma pożegnania ani przelotu. Scenka oddaje króla
poradnikowi atrybutem `KrolOddany` i kończy się, a poradnik prowadzi kota dalej. Las jest wtedy oznaczony jako obejrzany
(`swiat/cutscenka_biomu`). Reszta tego rozdziału opisuje scenkę poza poradnikiem.

**Przelot przez Las w tej samej scence (od 1.12.2026, Karol na sesji 30.11):** ruchy króla bez zmian; po pożegnaniu
króla kamera nie wraca do gracza, tylko zostaje na ostatnim ujęciu i leci przelot przez Las (`D.przelot = "las"`,
`KotScenki.przelot` → pakiet `swiat/cutscenka_biomu`, który zapisuje „widział” — przy wejściu do Lasu przelot się już
nie powtarza); kamerę za gracza oddaje przelot. To samo po samodzielnym otwarciu E (`ScenkaBramy.odtworz`, opcja
`przelot`). Bez pakietu cutscenki albo gdy Las był już oglądany — powrót kamery jak dotąd. E i drążek wyłączone do końca.



## Jak to działa

1. Serwer czeka na wczytanie profilu (`StanGraczaWczytany`), czyta stan bramy i ustawia atrybuty gracza `BramaKlucz`, `BramaOtwarta` (klient je czyta).
2. Brama zamknięta: klient rysuje u siebie na wrotach łańcuchy na krzyż z kłódką (30 ogniw, części lokalne — każdy gracz widzi swój stan).
3. Klucz: od 29.11 daje go król przy bramie (rozdział „Król daje klucz”) — klient prosi serwer w chwili złapania, serwer zapisuje klucz w profilu i odpowiada „klucz” (wyskok z ikoną klucza tylko poza scenką króla, np. po haczyku „dajKlucz”).
4. Z kluczem przy kłódce pojawia się lokalna podpowiedź „Forest Gate — Unlock” (ProximityPrompt, przytrzymaj E 1,3 s). Po przytrzymaniu klient prosi serwer („otworz”); serwer sprawdza klucz, odległość (24 st), odstęp (3 s), zapisuje otwarcie na stałe i odpowiada „scenka”.
5. Scenka (jedna oś czasu, ok. 10,9 s, czasy w `dane.py`): kamera kinowa najeżdża z widoku gracza na bramę → dymek „OPEN!” (ta sama grafika Pawła `DymekKomiks` co przy wykluciu jajka, wzór `dymek()` skopiowany, plik Pawła nietknięty) → klucz wlatuje w kłódkę, wsuwa się i przekręca → kłódka pęka (kabłąk strzela w górę, korpus z kluczem spada i odbija się, iskry) → łańcuchy zsuwają się z wrót i opadają na ziemię → wrota otwierają się do środka (88°), kamera zbliża się do przejścia → kamera wraca do gracza, sterowanie wraca.
6. Brama zostaje otwarta: po ponownym wejściu skrzydła od razu stoją otwarte, bez łańcuchów (serwer czyta stan z profilu).

**Teleport do Lasu** (punkt E „Brama Leśna — do Lasu”, `swiat/miasteczko_bazar_gra`) nie ma żadnej zmiany po stronie serwera ani w jego danych — działa jak dotąd, od bramy nie zależy. Jedyny wyjątek jest lokalny: dopóki gracz ma klucz, a brama jest zamknięta, klient chowa u niego tę jedną podpowiedź (`Enabled = false` tylko u niego; w tym miejscu stoją dwie podpowiedzi na E, więc inaczej E zrobiłoby teleport zamiast przytrzymania). Od 2.01.2027 (uwagi graczy) po otwarciu bramy **zostaje wyłączona na stałe** — przez otwarte wrota wchodzi się pieszo, więc punkt E był zbędny; sama część punktu E zostaje na mapie (korzystają z niej napis FOREST i poradnik). Bez klucza (pierwsze sekundy) podpowiedź teleportu działa normalnie. Jeśli ma być inaczej — jedno miejsce: `KlientBramy.client.luau`, funkcje `wylaczTeleport` / `przywrocTeleport`.

## Przejście pieszo do Lasu (29.11.2026, D-170)

Po otwarciu bramy gracz idzie z placu przez wrota prosto do Lasu: ścieżka z bruku prowadzi korytarzem przez ścianę
zamykającą Lasu do bramy Pniaków i na Polanę Przybycia (od wrót do kręgu przybycia ok. 56 st, ok. 3,5 s marszu).
Pasa Lasu nie trzeba było przesuwać — od początku stoi tuż za murem (miasteczko kończy się na X 1066, tam zaczyna się
las); przeszkadzały tylko ściany.

- **Kto przejdzie:** tylko ten, kto otworzył bramę. Zamknięte wrota mają kolizję, a obraca je klient tylko u gracza z
  otwartą bramą (kolizję postaci liczy jego klient), więc osobnej zapory w korytarzu nie ma. Gracz bez klucza albo z
  zamkniętą bramą zatrzymuje się na wrotach; gracz, który przyszedł do Lasu Teleportem, może dojść korytarzem do
  zamkniętych wrót od drugiej strony (ślepy koniec, ok. 35 st).
- **Mapy (generatory, nie ręcznie):** miasteczko — wschodnia niewidzialna ściana z przerwą |z| < 6,5 za bramą i dwie
  krótkie ściany korytarza do X 1066 (`swiat/miasteczko_bazar/generuj.py`, `niewidzialne`); Las — w ścianie zamykającej
  korytarz |v| ≤ 6,5 (skała na osi i kamień zniknęły, sąsiednie skały, krzaki i dwa drzewa-kulisy odsunięte w bok),
  ściana za bramą Pniaków (u −5) z przerwą, dwie ściany wzdłuż korytarza (u −34…−4), dróżka z bruku
  (`swiat/las_pas/kulisy.py`: `PRZEJSCIE_*`, `_zwolnij_przejscie`, `sciezka_przejscia`). Los generatora nietknięty —
  reszta obu map wychodzi identyczna; w krótkiej mapie Lasu dwie listwy konturu przeszły na pień w `Kulisy/Lewa/O_13`
  (limit konturu stylu low poly zwolnił się po usuniętej skale). Bagno i Dżungla bez zmian.
- **Cutscenka pierwszego wejścia (D-077):** prostokąt „gracz jest w Lesie” zaczynał się na X 1056, czyli na placu przed
  zamkniętymi wrotami — próba Play pokazała, że serwer cutscenki zaczynał ją u gracza, który tylko podszedł do
  zamkniętej bramy. Teraz zaczyna się na X 1061,5, za wrotami i filarami (`swiat/las_pas_gra/generuj_dane.py`:
  `wejscie_od_u` = −38,5; Bagno i Dżungla mają własne `wejscie_u`). Wejście pieszo = cutscenka zaraz za bramą
  (wybór 5 w `swiat/cutscenka_biomu/PROJEKT.md`), Teleport — jak dotąd na Polanie.
- **Teleport** do Lasu (mapa Teleportu, uchwyt `PrzeniesDoLasu`) bez zmian; punkt E bramy znika po jej otwarciu (2.01.2027).
- **Koszt na telefonie:** wszystkie krainy i tak stoją w Workspace (StreamingEnabled, cel 1024 st), więc przejście nie
  dokłada pamięci; części: miasteczko +3 (niewidzialne), Las +4 netto.
- **Studio:** `przejscie_studio.py` łata tylko zmienione części (miasteczko: 1 → 4 niewidzialne; Las: 30 usuniętych,
  34 nowych) i podmienia dwa moduły danych (`DanePasa`, `DaneCutscenki`) — każda rzecz tylko wtedy, gdy w Studio stoi
  dokładnie wersja z ostatniego commitu; `--cofnij` odwraca. 29.11 `DaneCutscenki` w Studio było starszą wersją
  (18.11, z polskimi nazwami krain „LAS / BAGNO / DŻUNGLA” — angielskie z commitu 15e1c93c nie były wdrożone), więc
  podmieniona została tylko linia `x1` prostokąta Lasu (`--fragment`); reszta modułu i skrót zostały jak w Studio.
- Testy offline 6a–6e (`testy/test_brama.py`) sprawdzają na plikach obu map: korytarz wolny od wrót do Polany, boki
  szczelne, podłoga ciągła, zamknięte wrota bez szpar ≥ 1 st, ta sama szerokość w obu generatorach.

## Zapis w profilu

Przez `Sygnaly/DanePakietu` pakietu `swiat/stan_gracza`: wpis `profil.pakiety.brama_lesna = { v = 1, klucz = bool, otwarta = bool }`. To ta sama droga, którą zapisują kowal i zagroda (dawniej też trening — wypadł z gry 30.11.2026) — **bez zmiany `swiat/stan_gracza`** (nie dodawałem pola jak `idRasy`, bo pakiety są do tego przeznaczone: profil bez wpisu, czyli każdy stary profil, to brama zamknięta i klucz jeszcze nie dany, wstecznie zgodnie; wpis przechodzi regułę zapisu stanu gracza — pilnuje tego test 2c). Gdyby Karol wolał osobne pole profilu jak `idRasy`, zmiana dotyczy `SerwerBramy` (3 wywołania) i listy pól w `swiat/stan_gracza/dane.py`.

## Model bramy

`swiat/miasteczko_bazar/budynki/brama_lesna.py` (generator miasteczka) przebudowany w stylu low poly: kamienne filary na cokołach (kamień z paczki sali wyboru klasy, ciemne kanty z geometrii, kontur `2E2022`), gruba belka-nadproże z żołędziem, dach z dachówką z okapem i szczytami jak w domach, latarnie, kamienny próg. Wrota to dwa osobne modele `WrotaLewe` i `WrotaPrawa` (część „Wrota” z kolizją + okucia, listwy, zastrzał, kołatka); klient obraca ich części na zawiasach osobno (nie przez pivot modelu — pivot zależy od wczytanych części). Za wrotami 3 płyty ścieżki z bruku i dwa krzaki. 85 części, punkt E i znaczniki bez zmian (test 5c). Model ma `ModelStreamingMode = Persistent` (miasteczko używa StreamingEnabled).

Uwaga: zmiana modułu przesunęła wspólny los generatora, więc cztery kostki „Bruk” w uliczce wypadły w innych miejscach niż w poprzednim `czesci.json` (kosmetyka; Studio ma stare, bo przebudowałem tylko bramę).

## Pliki

| Plik | Co to jest |
|---|---|
| `dane.py` | ustawienia (nazwy w Studio, czasy klucza, otwarcia i scenki, napisy) + przypadki wzorcowe logiki → `zrodla/DaneBramy.luau` (wygenerowany); `--sprawdz` |
| `logika_bramy.py` | lustro w Pythonie czystej logiki (stan, zapis, klucz, otwarcie) |
| `zrodla/LogikaBramy.luau` | ta sama logika w Luau (ModuleScript); serwer przy starcie sprawdza zgodność z lustrem (`ZgodnoscLogikiBramy` = „OK 32/32”) |
| `zrodla/SerwerBramy.server.luau` | serwer: profil, klucz, walidacja i zapis otwarcia, atrybuty gracza, haczyki testowe |
| `zrodla/KlientBramy.client.luau` | klient: łańcuchy i kłódka, podpowiedź „Unlock”, wyskok z kluczem, wyłączenie teleportu lokalnie, start scenki |
| `zrodla/ScenkaBramy.luau` | scenka (kamera, dymek, klucz, kłódka, łańcuchy, skrzydła obracane na zawiasach; modele z Blendera, dźwięki, dalszy ciąg scenki króla od przekręcenia) |
| `zrodla/KrolBramy.luau`, `zrodla/KotScenki.luau`, `zrodla/RigKrola.luau`, `dane_krola.py` | król przy bramie i scenka „król daje klucz”, kot gracza i klipy łap, rig króla (wygenerowany z `swiat/postacie/npc_krol.py`). Od 10.12.2026 klipy łap (`lapie`, `skok`, `wisi`, `machanie`) `KotScenki` liczy sam i wpisuje w stawy kota po symulacji — działa też w opublikowanej grze (dawniej sekwencje rejestrowane w Studio na awatarze) |
| `testy/proba_klipow_kota.py` | próba w Play gestów kota w obu pakietach (`BramaKlodka`, `BramyKrain`): pozy z danych kontra prawdziwy Animator, gest na żywym kocie, wygaszenie (G01–G05) |
| `testy/proba_krola.py` | próba scenki króla w Play z filmem (K01–K07) i — z `--bramy-krain` — bramy do Bagna (B01–B08; `--bez-okna` nie wysuwa okna Studio, zrzuty i film tylko gdy okno w tle rysuje) |
| `zbuduj.py` | budowa kontenera `Workspace/BramaKlodka` w Studio: `--sucho`, `--skrypty`, `--usun`, `--publikacja`, `--studio` |
| `przebuduj_brame.py` | przebudowa w Studio tylko modelu bramy z `swiat/miasteczko_bazar/czesci.json` (bez ruszania reszty miasteczka), punkty ChangeHistory |
| `przejscie_studio.py` | przejście pieszo do Lasu w Studio: łatka zmienionych części miasteczka i Lasu + podmiana `DanePasa` i `DaneCutscenki`, tylko gdy Studio = wersja bazowa (`--sucho`, `--sprawdz`, `--cofnij`, `--baza`) |
| `testy/proba_przejscia.py` | próba w Play (magazyn próby): zamknięta brama zatrzymuje, otwarcie, marsz do Lasu z cutscenką za bramą, powrót, Teleport, konsola; 3 zrzuty |
| `testy/test_brama.py` | 26 testów offline (dane, logika, zapis z atrapą DanePakietu i regułą stanu gracza, Luau w `luau_mini`, strażnik Studio, model w `czesci.json`, przejście pieszo na plikach obu map) |
| `testy/proba_play.py` | próba w Play na magazynie próby, 12 punktów + 3 zrzuty |
| `klatki/` | zrzuty z próby: kłódka z łańcuchami, dymek „OPEN!” z kluczem przy kłódce, otwarta brama |

## Polecenia

```
python -B swiat/miasteczko_bazar/generuj.py                 # po zmianie modelu bramy
python -B swiat/brama_klodka/przebuduj_brame.py             # tylko brama w Studio
python -B swiat/brama_klodka/dane.py                        # po zmianie ustawień
python -B swiat/brama_klodka/zbuduj.py [--skrypty]          # kontener ze skryptami
python -B swiat/brama_klodka/testy/test_brama.py            # testy offline
python -B swiat/brama_klodka/przejscie_studio.py --sprawdz   # przejście do Lasu: czy Studio = wersja bazowa (bez zmian)
python -B swiat/brama_klodka/przejscie_studio.py            # łatka przejścia w Studio (Edit)
python -B swiat/brama_klodka/testy/proba_przejscia.py <folder poza repo>   # próba przejścia w Play
python -B swiat/brama_klodka/testy/proba_play.py <folder poza repo>   # próba w Play (magazyn próby)
python -B swiat/brama_klodka/testy/proba_klipow_kota.py --studio <id>   # gesty kota w scenkach bram (po zmianie KotScenki)
```
Haczyk próby: atrybut kontenera `ScenaPauza` (liczba) zatrzymuje zegar scenki w danej sekundzie (zrzuty powtarzalne); klient ustawia `ScenaCzas`.

## Wynik próby (28.11.2026, Studio, dwa Play na magazynie próby)

12 z 12: nowy profil → zamknięta, bez klucza, 30 ogniw → wybór klasy i rasy jak z ekranu wyboru (Enter) → klucz po kilku sekundach, wyskok, podpowiedź „Unlock”, teleport u gracza wyłączony → prawdziwy klawisz E przytrzymany (keyDown/keyUp) → scenka od początku do końca → brama otwarta, bez łańcuchów, kamera i sterowanie wróciły, teleport włączony, skrzydła otwarte → w profilu wpis `{klucz, otwarta}` → drugie „otworz” odrzucone („juz_otwarta”) → po Stop wpis jest w magazynie próby → drugie wejście: brama od razu otwarta, bez łańcuchów, klucz nie dany ponownie → konsola bez błędów pakietu.

## Czego nie sprawdzono / uwagi

- **Przejście pieszo do Lasu — zrobione 29.11.2026** (rozdz. „Przejście pieszo do Lasu” wyżej).
- **Kuźnia (Kowal) przy podejściu do bramy — naprawione 28.11.2026:** podpowiedź E kuźni (zasięg 6 st, punkt E 3,9 st od osi podejścia z = −700) wygrywała z podpowiedzią kłódki na x ≈ 1047,4–1050,3 (pomiar w Play: kuźnia pokazana od x = 1043 do 1049, kłódka dopiero od 1050,5). Zasięg kuźni zmniejszony do 5 st, a jej punkt E przesunięty o 1,8 st w głąb kuźni (`swiat/kowal_proba/ustawienia.json`: `punkt_e` [3,9; 3,1], `zasieg` 5); budynków nie ruszano. Po poprawce (próba Play, P13): od x = 1048 na osi podejścia pokazana jest tylko podpowiedź kłódki, przy samej kuźni (x 1047,5, z −696,2) jej własna. Wąski pas tuż przy kuźni (z −697,5, x 1046–1049) zostaje kuźni — to miejsce, w którym gracz do niej idzie.
- Dymek OPEN! przycięty u góry kadru — naprawione 28.11.2026: dymek sięgał do ok. y = 14 nad ziemią, a ujęcie K1 (odległość 11,5, FOV 55, cel na y 6,1) kończyło się wcześniej (wg liczenia rzutu góra dymka ok. 1,4 połowy kadru). Teraz odległość 13,5, FOV 58 i cel na y 8,0 (`dane.py` → `scena.kamera`: `odleglosc`, `fov`, `cel_y`); góra dymka ok. 0,84 połowy kadru, także na 16:9 i 19,5:9 (kadr zależy tylko od pionowego FOV). Zrzut 02 w próbie Play potwierdza.
- Dymek to `BillboardGui` w świecie (`AlwaysOnTop = false`, bo narzędzie zrzutów pomija AlwaysOnTop); obraz `rbxassetid://105383434661458` (grafika Pawła, zgodność z `JajkoKoroweClient` pilnuje test 1d).
- Nie sprawdzono: gamepad i dotyk (podpowiedź standardowa), telefon (wyskok z kluczem ma ograniczenie szerokości, ale nie oglądałem go na małym ekranie), wielu graczy naraz (stan jest per gracz w atrybutach, scenka lokalna).
- Pakiet w Studio: `Workspace/BramaKlodka` (z atrybutem Wygenerowane; poza Studio usuwa się sam — strażnik, do publikacji `zbuduj.py --publikacja`). Miejsce nie zostało zapisane ani opublikowane.

## Telefon: pasy kinowe, napisy i kąt kamery (15.12.2026)

Zrzut Karola z telefonu z wcięciem: górny pas nie sięgał lewej krawędzi, dolny wisiał nad dołem ekranu. Przyczyna:
`ScreenGui.IgnoreGuiInset = true` sam daje `ScreenInsets = DeviceSafeInsets`, więc wszystko w nim kończy się na
obszarze bezpiecznym (wcięcie z boku, pasek gestów na dole). Zasady od teraz:

- **Pasy, przyciemnienia, błyski — `ScreenInsets.None`** (od krawędzi do krawędzi). `Kot.kino()` tworzy dwa GUI:
  `BramaKino` (None, same pasy) i `BramaKinoNapisy` (DeviceSafeInsets, napisy scenek — zdanie króla w dolnym pasie,
  czcionka 14–40 px). Pas = 9% wysokości ekranu + dolna wstawka obszaru bezpiecznego (atrybut GUI `WstawkaDol`).
- **Teksty i przyciski zostają w obszarze bezpiecznym** (nic pod wcięciem ani pod paskiem Robloxa).
- **Kąt kamery według proporcji ekranu:** ujęcia są ustawione pod 16:9; `Kot.katUjecia(fov, kino)` na ekranie węższym
  (tablet 4:3) poszerza pionowy kąt tak, żeby w poziomie było widać tyle co na 16:9 — postacie z boku nie wypadają
  z kadru; szerszy ekran (telefon, 21:9) zostaje przy kącie z danych. Używają go KrolBramy, ScenkaBramy, ScenkaKrainy.
- **Zasoby przed scenką:** `S.wczytaj(D, kontener)` (ScenkaBramy) wczytuje w tle dźwięki, grafikę dymka i modele kluczy
  (`ContentProvider:PreloadAsync`), gdy król staje przy bramie albo kłódka krainy na bramie.
- Próba: `testy/proba_krola.py <wyniki> --zrzuty-scenki [--bramy-krain]` z Device Simulatorem ustawionym przed próbą
  (iPhone 14: 8/8, iPad 9: 16/16 OK, 15.12.2026).

## SKIP scenki króla przy drugim oglądaniu (15.12.2026, Karol: „optymalizuj telefon”)

- **30.12.2026 (Karol, krótszy start): SKIP jest od pierwszego oglądania** (`krol.pomin_zawsze` w `dane.py`); zdanie króla
  trwa 2,8 s zamiast 3,4 s, a przerwy po złapaniu klucza i przy pożegnaniu są krótsze (razem ok. 1,8 s). Próba:
  `swiat/poradnik/testy/proba_startu.py`, punkt S05.
- Do 30.12: pierwsze obejrzenie bez pominięcia, przy drugim i kolejnym w prawym dolnym rogu (nad dolnym pasem kinowym, w GUI
  napisów `BramaKinoNapisy`, czyli w obszarze bezpiecznym) żółta pigułka Candy **SKIP** — z zestawu Pawła
  (`Shared.CandyKit`, `Male.Pigulka.Zolta`, trzy kawałki obrazu jak w `CandyWalki`; `ScaleType.Slice` ucinał niskiej
  pigułce górę), wysokość 11% obszaru bezpiecznego, nie mniej niż 44 pkt (Galaxy A06 i iPhone 14: 114 × 44 pkt). Także
  spacja, Enter i B na padzie. Pojawia się po `krol.pomin_od_s` (0,6 s).
- **„Widział” bez nowego pola w zapisie:** klucz daje tylko król, więc profil z kluczem albo otwartą bramą = gracz scenkę
  widział; w tej sesji serwera — po kluczu od króla. Serwer publikuje atrybut gracza `BramaKrolWidzial`
  (`D.atrybuty.widzial`) także wtedy, gdy tryb próby albo „poradnik od nowa” (`BramaOdNowa`) zaczyna mu bramę od nowa
  w pamięci — tester, który scenkę zna, może ją pominąć; nowy gracz w poradniku (krok „krol”) zawsze ogląda ją całą.
- **Pominięcie:** każde czekanie scenki (`czekaj`, `pauza`, pętle lotu, biegu i lądowania, zegar scenki bramy przez
  `opcje.przerwij`) sprawdza flagę i kończy scenkę; skrót: kolizje i prędkość z biegu wracają, kot staje pod kłódką,
  klucz (`kluczOdKrola`) i otwarcie (`otworz`) idą do serwera jak w scence (te same sprawdzenia), kłódka znika, wrota
  otwarte, kamera i sterowanie wracają — bez pożegnania i bez przelotu przez Las. Etap `KrolScena = pominieta`, atrybuty
  kontenera `KrolPomijanie` (czy przycisk był) i `KrolPominieta`. Haczyki próby: `SterowanieKlienta` „krolPomin” (jak
  dotknięcie) i „krolPrzycisk” (rozmiar i miejsce przycisku).
- Próba: `testy/proba_krola.py <wyniki> --bez-filmu --pomin --zrzuty-scenki` — P01 pierwsza scenka bez SKIP i potem
  „widział”, P02 druga scenka: SKIP ≥ 44 pkt w obszarze bezpiecznym, P03 SKIP kończy scenkę w ok. 1 s (brama otwarta,
  król zniknął, kamera Custom, postać wolna, bez przelotu), P04 konsola czysta. 15.12.2026: iPhone 14 12/12 OK,
  Galaxy A06 12/12 OK. (W próbie druga scenka gra przy otwartych już wrotach — haczyk „reset” nie zamykał skrzydeł, naprawione 16.12.2026, punkt P05 — więc
  w ujęciu ze zdaniem o kotce skrzydło zasłania lewą część kadru; u gracza scenka gra tylko przy zamkniętej bramie.)

## Telefon: cząsteczki i reset próby (16.12.2026, noc)

- **Cząsteczki na małym ekranie:** `KotScenki` liczy mnożnik z krótszego boku ekranu (`Kot.skalaCzastek()`:
  `ViewportSize` / 600, najmniej 0,55, od 600 pkt — tablet, komputer — 1, czyli bez zmian). Telefon w poziomie
  (ok. 340–390 pkt) dostaje ok. 0,57–0,65: tyle razy mniej iskier (`Kot.ileCzastek(n)`) i mniejsze o ok. 15–25 %
  (`Kot.rozmiarCzastek()` = 0,4 + 0,6 × mnożnik — łagodniej, żeby iskry nie zniknęły). Dotyczy iskier i dymu króla
  (`KrolBramy`: klucz w dłoni, złapany klucz, dziurka kłódki, znikanie króla), iskier pękającej kłódki (`ScenkaBramy`,
  22 części — losowania zostają te same, mniej części powstaje) i scenek bram krain (`swiat/bramy_krain`, kopia
  `KotScenki`). Cel: mniej przesłoniętego klucza i kota na 6-calowym ekranie i mniej rysowania na słabym telefonie.
- **Haczyk próby „reset” zamyka skrzydła:** haczyk serwera zamykał bramę tylko w stanie gracza, a `odswiez()` u klienta
  skrzydła wyłącznie otwiera — w drugim przebiegu scenki (`proba_krola.py --pomin`) lewe skrzydło stało otwarte.
  Nowy haczyk klienta `SterowanieKlienta` „reset” (tylko w blokach prób) ustawia skrzydła na zamknięte i odświeża
  bramę; `proba_krola.py` woła go po resecie serwera i sprawdza w nowym punkcie **P05** (kąt obu skrzydeł = kąt sprzed
  pierwszej scenki).
