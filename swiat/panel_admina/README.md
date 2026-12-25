# Panel admina — testy gry, przymierzalnia i nowa gra (propozycja, 5.12.2026; testy od 24.12.2026)

Zlecenie Karola z 5.12.2026: „panel adminowski, lekki, gdzie będę miał przymierzalnię — przymierzyć każdą broń do
ręki, każdy element zbroi… do tego mini przycisk albo opcję, żeby zresetować cały zapis albo stworzyć nowy save —
chcę od początku przejść grę”.

Status: **propozycja** (narzędzie twórców, nie część rozgrywki). Zbudowany w Studio (`Workspace/PanelAdmina`), wpis w
`tools/publikacja_bc.json` — działa także w opublikowanej grze, ale tylko dla adminów.

## Jak otworzyć

W grze w prawym górnym rogu mały przycisk **ADM** (44×28). Widzą go tylko admini — o tym, kto jest adminem,
decyduje serwer; klient bez zgody serwera nie rysuje niczego. Okno: zakładki i X; na telefonie zajmuje
94 % × 86 % ekranu (najwyżej 640×460, w Studio 640×560), bez animacji.
W opublikowanej grze są dwie zakładki (Przymierzalnia, Zapis), w Studio dochodzi pięć zakładek testowych.

**Admin** (serwer, `jestAdminem` w `SerwerPanelu.server.luau`):
- właściciel miejsca (`game.CreatorId`, gdy miejsce należy do konta); w miejscu grupy — ranga w grupie ≥ `ranga_grupy_min` (254);
- UserId z atrybutu `Admini` kontenera. `zbuduj.py` dokłada do niego konto, które buduje pakiet w Studio, i nie gubi
  wpisów już zapisanych w miejscu. W `ustawienia.json` → `admini` można dopisać kolejne UserId (bez nazw kont i e-maili);
- w Studio każdy (`wszyscy_w_studio`: Play w Studio odpalają tylko twórcy miejsca).

## Testowanie gry — tylko w Studio

Zlecenie Pawła z 24.12.2026: „admin panel służący do testowania gry, pozwalający na odpalanie z silnika poszczególnych
rzeczy, jak np. walki z przeciwnikami, animacje, dane, podgląd okien”.

Włącz Play, wybierz klasę i rasę, kliknij **ADM**. Po odpaleniu czegokolwiek panel się chowa, a w lewym dolnym rogu
zostaje **◀ Panel** (w walce także Pauza, +3 s i Zakończ).

- **Walka** — każdy z 25 przeciwników pięciu krain, na arenie jego krainy; poziom przeciwnika; bohater: twój albo
  wzorcowy (klasa, poziom, do trzech umiejętności). Ziarno powtarza dokładnie tę samą walkę. „Symuluj 200 walk” podaje
  procent wygranych i średnią liczbę tur. Bez łupu, XP i postępu questów.
- **Animacje** — 28 postaci (trzy klasy kota i 25 przeciwników) staje przed tobą; wszystkie klipy, tempo, pętla, pauza
  i klatka po klatce.
- **Sceny** — awans, dobicie Mieczem Gromu, wyklucie dowolnego peta (stań przy jajku), przelot krainy, teleport.
- **Okna** — 22 okna i ich podstrony; poprzednie zamyka się samo (od Mistrza Gier wyjdź guzikiem LEAVE). Niżej surowe
  włączanie każdego ekranu z PlayerGui, bez jego danych.
- **Dane** — poziom, XP, Rybki, Diamenty, klasa, rasa, pokonani Strażnicy, komplet Epic krainy. „Cofnij” przywraca
  wartości sprzed zmian w tej sesji, ale **nie zabiera dodanego sprzętu**.

Zmiany w zakładce Dane trafiają do zapisu Studio, nigdy do zapisu z opublikowanej gry. W wydaniu serwer nie wczytuje
modułów testowych i odrzuca akcje `test_…`.

Każda kraina ma w kontenerze (`LasPasGra`, `BagnoPasGra`…) własną kopię silnika walki i danych — panel używa właśnie jej,
więc nowy przeciwnik dodany tam pojawi się w panelu sam. Nowa kraina: wpis w `KONTENERY` (`SerwerTestow`), `KRAINY` i
`STRAZNICY` (`LogikaTestow`) oraz `KRAINY` (`KlientTestow`).

## Przymierzalnia

- Wszystkie bronie, tarcze i części zbroi, które da się założyć na kota, z ikonami: `ReplicatedStorage.BronieKlas`,
  `ReplicatedStorage.ZbrojeKota` (zbroje gładkie), zbroje Wojownika z przymierzalni i `Shared.StrojeKota`
  (5.12: 293 przedmioty — 48 broni, 15 tarcz, po 46 hełmów, napierśników, rękawic, pasów i butów).
- Filtry (przycisk = następna wartość): klasa, kraina, slot, rzadkość. Ramka kafelka w kolorze rzadkości, podświetlenie = na kocie.
- Klik = przedmiot od razu na kocie gracza w świecie (jeden na slot; ten sam drugi raz = zdjęty).
  **Zdejmij wszystko** = kot bez niczego (także bez broni startowej). **Wróć do ekwipunku** = zwykły wygląd.
- Przymiarka to **tylko wygląd**: serwer ustawia atrybut gracza `PrzymiarkaAdmina` („id,id,…”), a
  `KotRasySwiatClient` buduje kota z tej listy zamiast z ekwipunku (broń zawsze w łapie). Ekwipunek
  (`StrojProba_*`, `StrojKuzni_*`) i zapis się nie zmieniają; atrybut nie wchodzi do zapisu (poza przedrostkami
  zapisywanych atrybutów). Wygląd kota w walce też idzie za przymiarką, dopóki jest włączona.

## Skrót testera: Góry

Przycisk „Skrót testera: Góry (poziom 65)” w zakładce zapisu; drugie dotknięcie potwierdza (23.12.2026, pomysł agenta Pawła, do oceny).
- Serwer najpierw robi kopię zapisu, potem na żywo ustawia poziom 65, 250 000 Rybek i pokonanych Strażników czterech krain, a kuźnia zakłada
  komplet epickich przedmiotów Pustyni dla klasy gracza. Góry są od razu w teleporcie, gracz nie wychodzi z gry.
- **Powrót:** przycisk „Przywróć” oddaje zapis sprzed skrótu. Kopii jest najwyżej 3, więc nie używaj skrótu wiele razy z rzędu na ważnym zapisie.
- Drugie użycie nie dokłada drugi raz tych samych przedmiotów.
- Liczby: `ustawienia.json` → `tester_gor`. Kod: `ZapisAdmina` „tester” (`swiat/stan_gracza`), „zestaw_testera” (`swiat/kuznia`).
- W opublikowanej grze przycisk widzą tylko admini. **Tester potrzebuje wpisu UserId w `ustawienia.json` → `admini`** i ponownej budowy pakietu.
  Uwaga: to pełny panel admina, razem z przymierzalnią i „Nową grą”, ale zmienia tylko zapis tego, kto go używa.

## Wydanie gry

Od 25.12.2026 (Karol: „mamy nadzieję, że nie mają Admin panelu”) `python -B tools/publikacja_bc.py --wydanie` zdejmuje panel z miejsca,
więc opublikowana gra go nie ma. `--proby` stawia go z powrotem. Wersja dla testerów z panelem: `--wydanie --z-panelem-admina`.

## Zapis

- **Nowa gra** — wpisz `TAK` i dotknij. Serwer stanu (`swiat/stan_gracza`, `Sygnaly/ZapisAdmina`) najpierw kopiuje
  obecny profil do klucza kopii (`kopia_<UserId>`, najwyżej 3 kopie, najnowsza pierwsza), potem czyści profil w
  rekordzie i oddaje sesję. Gracz w tej sesji już się nie zapisuje („po_resecie”) i wraca do gry: w opublikowanej grze
  przeniesienie na nowy serwer tego miejsca (TeleportService; gdy nie wyjdzie — wyrzucenie z komunikatem po 20 s),
  w Studio wyrzucenie z komunikatem „Zatrzymaj grę (Stop) i włącz Play”. Po wejściu = nowy gracz od początku.
- **Przywróć poprzedni zapis** — dwa dotknięcia w 5 s. Najnowsza kopia wraca do rekordu, a obecny zapis idzie na
  początek listy kopii (przywrócenie da się cofnąć kolejnym przywróceniem). Działa także zaraz po „Nowej grze”.
- Lista kopii z datą, poziomem, klasą i Rybkami; „Odśwież” czyta ją z magazynu.
- Wszystko przez kolejkę klucza i sesję zapisu stanu gracza (`ZapisStanu.luau`: `kopie`, `nowaGra`, `przywroc`).

## Bezpieczeństwo

- Jedna `RemoteFunction` `Zdalne/PanelAdmina`: biała lista akcji, typy argumentów, id przedmiotu tylko `[A-Za-z0-9_]`
  do 64 znaków i z katalogu, limit zapytań (`limit_zapytan_s` 0,15 s) **przed** sprawdzeniem admina, odczyt kopii co
  1,5 s, nowa gra / przywrócenie co 3 s i nigdy dwie naraz; całość w `pcall`.
- Klient nic nie decyduje: nie zna listy adminów i nie ustawia atrybutu przymiarki.

## Budowa i wydanie

```
python -B swiat/panel_admina/zbuduj.py --sucho                 # sprawdzenie Luau bez Studio
python -B swiat/panel_admina/zbuduj.py --skrypty --studio <id> # podmiana skryptów (kontener zostaje)
python -B swiat/panel_admina/zbuduj.py --publikacja            # wersja do wydania (bez strażnika i haczyka prób)
```

Panel potrzebuje `Workspace/StanGracza/Sygnaly/ZapisAdmina` (`swiat/stan_gracza/zbuduj.py --skrypty` dokłada go
w istniejącym kontenerze).

## Sprawdzanie

```
python -B swiat/panel_admina/testy/test_panelu.py              # 17 testów bez Studio (logika na luau_mini + pakiet)
python -B swiat/panel_admina/testy/proba_play.py <folder poza repo> --studio <id>   # przymierzalnia i zapis w Play
python -B swiat/panel_admina/testy/proba_testow.py <folder poza repo> --studio <id> --czesc walka   # testy gry: walka | dane | okna | swiat
```

`proba_play.py` uruchamia Play przez narzędzie prób (`tools/zapis_prob.py`), na **magazynie próby**
`…_Studio_Proba` — prawdziwy zapis człowieka nietknięty; klucze próby kasuje przed i po. Wynik 5.12.2026: 11/11 OK —
przycisk i katalog (293), filtry, przymiarka broni, tarczy, hełmu i zbroi Unique na kocie (49 brył stroju) przy
ekwipunku bez zmian, „Zdejmij” i „Wróć”, odmowy (zły przedmiot, zła akcja, bez TAK, za szybko), „Nowa gra” (kopia z
777 Rybkami, rekord bez profilu i bez sesji), „Przywróć” (rekord = kopia, gracz wyrzucony z komunikatem), po Stop
rekord nadal przywrócony, konsola bez błędów.

Nie sprawdzone: gracz bez uprawnień w opublikowanej grze (w Studio admin = każdy), przeniesienie TeleportService
(działa tylko w opublikowanej grze), wygląd na telefonie (bez zrzutów — okno Studio zostało w tle). 5 starych broni
`kot_rycerz_*_miecz` nie ma jeszcze ikony (kafelek z nazwą).

## Pliki

- `ustawienia.json` — admini, limity, słowo potwierdzenia, teksty wyjścia.
- `zrodla/LogikaPanelu.luau` — czysta logika: katalog, filtry, przymiarka, admin.
- `zrodla/SerwerPanelu.server.luau` — serwer: uprawnienia, akcje, przeniesienie po zmianie zapisu.
- `zrodla/KlientPanelu.client.luau` — okno (haczyk prób `Sygnaly/SterowanieKlienta` wycinany w wydaniu).
- `zrodla/LogikaTestow.luau`, `zrodla/SerwerTestow.luau`, `zrodla/KlientTestow.luau` — zakładki testowe (tylko Studio).
- `zbuduj.py`, `testy/test_panelu.py`, `testy/proba_play.py`, `testy/proba_testow.py`.
