---
status: propozycja
tags: [produkcja, wydanie, roadmapa, d-210]
---
# Pierwsza wersja — lista blokad wydania

## Stan 5.12
Odświeżone w sobotę 5.12 po południu na podstawie wpisów agenta Pawła z 3–5.12 i stanu repo (kod, `publikacja_bc.py --sprawdz`); Studio i Play nie były używane. Poniższe sekcje to migawka z 3.12 z dopiskami „5.12:”. Propozycja agenta, nie ustalenie.
- **Prywatna publikacja z planu na 4–5.12 nie padła.** Paweł przez piątek i sobotę robił zbroje (44 zestawy), kuźnię (strona UPGRADE, kinowa scenka), drzewko klas, łup składników i dobicie Unique — nic z B1, B2 i B8.
- **Zamknięte lub prawie:** B6 — kuźnia przebudowana w Studio, w puli bronie, tarcze, legendy i 155 zbroi gładkich, buty i rękawice Bagna i Dżungli już nie są puste. Zostają ikony 24 broni setów (3 Unique i Skrzydło Smoka) i druga ręka Maga.
- **Otwarte, Paweł:** B1 (strażnik „tylko Studio” w czterech skryptach), B2 (podglądy w `Workspace`), B8 (10 atrap Robux i `Gems = 1000`) — razem ok. 2–3 h.
- **Otwarte, Karol i ludzie:** B3 (5.12 wieczorem: kod zapisu przejrzany i poprawiony, zostaje wdrożenie do Studio i próba ludzi na prywatnej publikacji), B4 i B5 (animacje kota i prawa do zasobów, pytanie 31; 10.12: ruch kota w świecie i gesty w scenkach bram grają z danych bez wgrywania — z B4 zostaje sprawdzenie na telefonie), B7 (przejście gry z nowymi liczbami), B9 (publikacja i telefon); `--sprawdz` pakietów 22 z 22.
- **Nowe ryzyko z pracy Pawła:** dobicie Unique (D-234) nie zadziała w wydaniu, bo korzysta z haczyka odtwarzacza walki, który narzędzie wydania wycina (pytanie 173).
- **Proponowana data (propozycja agenta, nie przyjęta):** prywatna publikacja poniedziałek 7.12, publicznie czwartek 10.12 (rezerwa piątek 11.12); najwcześniej wtorek 8.12, jeśli B1, B2, B8 i B5 zejdą do niedzieli. Plan dnia po dniu: „Kolejność po 5.12” niżej.

## Regresja 6.12 (noc)
Pełna regresja w Play w nocy 5/6.12 (0:22–1:36, 26 prób, agent Karola, zapis ludzi nietknięty). Propozycja agenta, nic tu nie zmienia statusów.
- **Czyste 5 z 26:** NPC, przelot chmurami, poprawki walki, niebo, jajka biomów; dźwięk czysty poza punktem „nie dotyczy” (trening).
- **17 prób jest przestarzałych** — gra działa, próba nie zna zmian z 28.11–5.12 (blokada Teleportu, scenka klucza przy bramach, napisy po angielsku, przelot przy pierwszym wejściu, brak treningu, przedmioty zdjęte 5.12, okna Pawła, ekran walki z 28.11). **Dopóki ich nie odświeżymy, regresja nie jest bramką przed wydaniem** — zadanie w [[Zadania]].
- **Prawdziwe usterki:** bronie z maską świecenia `rbxassetid://5` (błędy w konsoli, ryzyko szarych broni) — **naprawił agent Pawła 6.12 po południu**; kupiony pas nie zostaje na kocie (próba zapisu) — dotyka B3, zadanie dla agenta Karola; baner „FIGHT!” za mały na telefonie (W, drobne).
- **Potwierdzone w Play:** karta zwycięstwa ze składnikiem z potwora zamiast żetonu (zmiana z 5.12), zapis postępu wraca po ponownym wejściu (poziom, Rybki, pety, strażnik, gem, przelot), panel admina (przymierzalnia, nowa gra, przywrócenie zapisu), brama z kłódką i scenka króla, kupno i wyklucie jajek trzech krain.

## Opis
Lista „bez tego nie wydajemy” do D-210 (robocza data: koniec tygodnia, ok. 5–6.12.2026), której na sesji 30.11 „nadal nie padło” ([[Sesja główna 2026-11-30 — zapis ustaleń]], temat 12). Spisana w czwartek 3.12 wieczorem przez agenta Karola na podstawie stanu w repo (kod, `tools/publikacja_bc.py`, zadania, dziennik); Studio i tryb Play nie były używane, więc stan świata w Studio pochodzi z zadań i dziennika, nie z oględzin.

To jest **propozycja agenta, nie ustalenie.** D-210, D-207, D-209, D-200 i D-192 (trening wypadł) to propozycje z sesji 30.11, zapisane „na głos, bez podpisu”; D-214 (kuźnia) ma podpis Karola i czeka na podpis Pawła. Ta lista niczego nie robi kanonem.

### Wniosek w trzech zdaniach
- **Data 5–6.12 jest realna tylko jako pierwsza prywatna publikacja z próbą na telefonie, nie jako wydanie publiczne.** Realna data publiczna: **wtorek 8.12** (rezerwa do środy 9.12). Najwcześniej niedziela wieczór 6.12, ale tylko jeśli piątkowa i sobotnia próba przejdą bez poprawek — nie liczyłbym na to.
- Powód: trzy rzeczy, od których zależy, czy gra w ogóle działa u gracza (zapis, animacje kota, prawa do zasobów), **nigdy nie szły poza Studio**. Da się je sprawdzić dopiero po pierwszej publikacji, a każda znaleziona usterka to poprawka, ponowna publikacja i ponowna próba. Tak wyszło z Pet Areną 21.11.
- Druga rozbieżność: D-210 mówi o **czterech krainach**, a w grze są **trzy** (Las, Bagno, Dżungla; za Dżunglą brama i tabliczka „DESERT — COMING SOON”) — pytanie 1 niżej.

### Co już jest gotowe (sprawdzone w repo 3.12)
- Pakiety Karola do wydania: `python -B tools/publikacja_bc.py --sprawdz` dał **22 z 22 pakietów OK** (strażnik „tylko Studio” zdejmowany sam, znaczniki prób wycięte). Część Karola z pytania 90 (odpowiedź: wariant a) jest więc zrobiona.
- Same koty (D-207): etapy 1–4 zrobione — każda klasa chodzi i walczy kotem, bronie, tarcze, efekty legend i Unique oraz zbroje i hełmy Wojownika są w grze. Zostają etap 5 (strój w oknie ekwipunku) i 6 (wgranie klipów, sprzątanie) — patrz B4 i W4.
- Kuźnia i enchanter: serwer działa (próby w Play 12/12 i 13/13 z 1.12), okna Pawła są; brakuje przebudowy kuźni w Studio i ikon (B6).
- Bramy krain ze scenką klucza, koniec treści z tabliczką „coming soon” za Dżunglą.

> [!warning] Uwaga agenta (D-114)
> Nie polecam wydania publicznego 5–6.12. Prywatna publikacja w sobotę rano i próba na telefonie — tak. Publiczne ustawienie dopiero po jednym pełnym cyklu „próba → poprawki → druga próba”. Koszt czekania: 2–3 dni. Koszt wydania bez próby: gracz traci zapis albo kot sunie bez animacji w pierwszym tygodniu, a pierwsze opinie i pierwsza fala graczy zostają z grą na długo (moja ocena, nie liczba). Zmienię zdanie, jeśli prywatna publikacja w piątek wieczorem przejdzie próbę z telefonu i z drugiego konta bez poprawek.
> Pozostałe elementy z sesji 30.11 (drzewko heksagonalne, sklep Robuxowy, pełny poradnik, zbroje 3D Bagna i Dżungli, ulepszanie z ryzykiem) nie są potrzebne do przejścia gry — proponuję je jako aktualizacje (sekcja 3).

## 1. Blokery — bez nich gra nie działa u gracza albo traci zapis

### B1. Strażnik „tylko Studio” w czterech skryptach Pawła
- **Dlaczego blokuje:** pierwsza linia skryptów kończy je poza Studio, więc w opublikowanej grze nie ruszy jajko Lasu (pierwszy pet) ani okno petów: `src/server/JajkoKorowe.server.luau:29`, `src/server/OknoPetow.server.luau:31`, `src/client/JajkoKoroweClient.client.luau:52`, `src/client/OknoPetowClient.client.luau:23`. Skróty K i L w oknach kuźni i enchantera działają tylko w Studio i mogą zostać.
- **Kto i ile:** Paweł (jego pliki), ok. 30 min z próbą w Play.
- **Stan dziś:** nie zrobione — strażnik jest w czterech miejscach (sprawdzone w repo). Zadanie w [[Zadania]] otwarte. **5.12:** bez zmian — strażnik nadal w czterech miejscach (sprawdzone w repo). **10.12: zdjęte** — agent Karola na polecenie Karola (zgłoszenie: pet nie daje się odłożyć do zagrody); strażnik usunięty w czterech plikach, próba w Play OK, opublikowane 10.12 wieczorem; do sprawdzenia na telefonie (jajko Lasu, okno petów).

### B2. Podglądy poza `Workspace`
- **Dlaczego blokuje:** kontenery podglądów trafiają do graczy razem ze światem. `KotyZestawyPodglad` to 5460 części i ok. 70 błędów tekstur w konsoli, a trzy podglądy mają skrypty bez strażnika (ruch petów, slime), więc w wydaniu ruszą. Na telefonie to pamięć i klatki, na każdym urządzeniu — spam w konsoli.
- **Kto i ile:** Paweł dla swoich sześciu (`KotyZestawyPodglad`, `LasLowPolyPodglad`, `MiasteczkoLowPolyPodglad`, `PetyDzungliPodglad`, `PetLasuPodglad`, `PetyBagnaPodglad`) ok. 45 min — do `ServerStorage` albo usunąć; agent Karola dla swoich dwóch (`JajkaBiomowPodglad`, `JajkoKorowePodglad`) ok. 10 min.
- **Stan dziś:** nie zrobione. Narzędzie wydania ich nie rusza (to „decyzja autorów”, `tools/publikacja_bc.json`). **5.12:** bez zmian — wpisy Pawła z 3–5.12 nie mówią o przeniesieniu podglądów (stanu w Studio nie sprawdzano, Studio nieużywane).
- **10.12 (pomiar w Studio po jedenastej publikacji):** sześć podglądów Pawła dalej stoi w `Workspace`, 155–326 studów od środka miasta — w zasięgu wczytywania świata (1024 studów), więc gracz w mieście dostaje ok. 8 800 części (z tego `KotyZestawyPodglad` 5460), a cztery skrypty ruchu petów i slime'a działają na serwerze. Trzy nowsze podglądy (`MiasteczkoJasnePodglad`, `EnchantCandyPodglad`, `KucieCandyPodglad`) stoją ponad 5 000 studów dalej i przy mieście się nie wczytują. **Poprawka do „Kto i ile”:** `JajkaBiomowPodglad` i `JajkoKorowePodglad` to mimo nazwy nie podglądy, tylko jajka stojące w grze (czytają je skrypty jajek; razem 41 części) — zostają w `Workspace`. Po stronie agenta Karola nie ma tu nic do zrobienia; zostaje sześć kontenerów Pawła.
- **10.12 noc — zrobione (zgoda Karola na czacie):** sześć podglądów Pawła przeniesione do `ServerStorage/Podglady` (16 737 obiektów, w tym 8 791 części; skrypty ruchu w `ServerStorage` nie działają), nic nie usunięte. Próba Play po zmianie bez błędów, w grze od dwunastej publikacji (22:58). W `Workspace` zostają podglądy stojące ponad 5 000 studów od miasta (`MiasteczkoJasnePodglad`, `EnchantCandyPodglad`, `KucieCandyPodglad`) i nowy `LasPasJasnyPodglad` Pawła (praca w toku).
- **18.12 — zrobione (Karol: „zajmij się optymalizacją”):** sześć kolejnych podglądów i makiet przeniesione do `ServerStorage/Podglady`, nic nie usunięte: `MiasteczkoJasnePodglad` (8943 części, ok. 800 studów od ekranu wyboru klasy — wczytywał go każdy nowy gracz), `LasPasJasnyPodglad` (4808), `ArenaLasJasnaPodglad` (1709, obok aren walki), `EnchantCandyPodglad` (893), `KucieCandyPodglad` (527), `MiniaturaZrzut` (913, kadr narzędzia `tools/marketing/miniatura.py`). Każdy ma atrybut `PrzeniesionoZWorkspace`; powrót: `Parent = workspace`. Pomiar u klienta w Studio (Play, ta sama trasa): ekran wyboru klasy 20 687 → 11 742 części, obiektów wszędzie ok. 20 tys. mniej (229 tys. → 200 tys.); miasto i Las bez zmian.

### B3. Zapis profilu na prawdziwym serwerze
- **Dlaczego blokuje:** zapis jest włączony (D-110), ale ani razu nie działał poza Studio — w Studio pisze do osobnego magazynu `…_Studio`. Z przeglądu 30.11 zostało pięć niesprawdzonych zgłoszeń: blokada sesji przy wejściu, wyścig przy wyjściu, **gra na pustym profilu przy zajętej blokadzie (ryzyko nadpisania zapisu)**, kolejność zapisu (flaga Strażnika przed Diamentami, płatne ulepszenie Kowala), limit czasu `InvokeServer` w walce; szóste (trening w trakcie wczytywania) odpadło razem z treningiem. Gracz, który po wyjściu traci postęp, nie wraca.
- **Kto i ile:** agent Karola 3–5 h (przegląd `swiat/stan_gracza`, testy, poprawki) + ok. 30 min człowieka na prywatnej publikacji: wejść, pograć 5 minut (walka, jajko, wykucie), wyjść, wejść ponownie, a potem wejść z dwóch urządzeń naraz.
- **Stan dziś:** kod i testy są (UpdateAsync, blokada sesji 600 s); zadanie „zapis profilu przed premierą” otwarte. Do sprawdzenia przy okazji: egzemplarze z kuźni (`uid`), składniki, tokeny krain, założone przedmioty, drzewko (kod ma pakiet `drzewko`; README stanu gracza nadal pisze, że drzewko się nie zapisuje — do poprawienia). **5.12:** do sprawdzenia doszły nowe pola zapisu z pracy Pawła — wybór umiejętności w slotach (`SkillLoadout*`, testy zapisu 15/15 w Studio), egzemplarze i składniki kuźni, premie setów; poza Studio nic nie sprawdzano.
- **5.12 wieczorem — przegląd zapisu zrobiony (agent Karola, kod i testy offline; Studio i Play nieużywane):**
  - *Pięć zgłoszeń z 30.11:*
    1. Blokada sesji przy wejściu — **fałszywy alarm co do zasady**: sesję bierze jedno `UpdateAsync`, cudzą świeżą sesję się szanuje (`ZapisStanu.luau`, `wczytaj`). Poprawione słabości: martwa sesja po padzie serwera trzymała gracza 10 min (teraz 5 min), czekanie w krokach 3 s (do ok. 45 s) z napisem „Loading your save...”.
    2. Wyścig przy wyjściu — **potwierdzony**: gracz, który wyszedł i wrócił na ten sam serwer w trakcie zapisu wyjścia, wczytywał stary rekord, a spóźniony zapis wyjścia zwalniał sesję pod grającym; następny zapis cofał ostatnią sesję (test b2 pokazał utratę Złota). Do tego zamknięcie serwera w trakcie wczytywania zostawiało blokadę, a zapis wyjścia szedł dwa razy. **Naprawione:** kolejka na klucz w `ZapisStanu`, zapis wyjścia raz i z 6 ponowieniami, wczytanie kończone przy zamykaniu oddaje sesję.
    3. Gra na pustym profilu przy zajętej blokadzie — **częściowo**: nadpisania prawdziwego zapisu nie było (tryb „bez zapisu” nic nie pisał), ale gracz grał na wartościach testowych (poziom 1, 1000 Gemów) bez ostrzeżenia i tracił wszystko z tej sesji. **Naprawione:** po czekaniu gracz wychodzi z gry z czytelnym komunikatem (zajęty zapis, błąd usługi, zapis z nowszej wersji, przejęcie sesji z drugiego urządzenia); rekord nietknięty. W Studio domyślnie bez wyrzucania (próby gry).
    4. Kolejność zapisu — **flaga Strażnika: potwierdzona** (znacznik w profilu od razu, Gemy dopiero po pokazie walki; pad serwera w tym oknie zabierał Gemy na zawsze) — naprawione, zapis liczy Gemy czekającego łupu. **Płatne ulepszenie Kowala:** płaci się Rybkami, a Rybki i ulepszenie są w tym samym rekordzie — pad cofa oba razem, bez straty i bez podwojenia; mimo to zakupy (drzewko, kuźnia, Kowal) i zmiana Gemów albo poziomu zapisują się teraz po ok. 8 s.
    5. `InvokeServer` walki bez limitu czasu — **potwierdzony, ale poza zapisem**: `swiat/test_walki2/zrodla/OdtwarzaczWalki2.luau` w. 523 i 526; błąd serwera jest łapany, wisi tylko brak odpowiedzi — wtedy sterowanie zablokowane i GUI schowane (w. 3655–3659). Zadanie w [[Zadania]]. **13.12: naprawione** — limit 15 s, potem odmowa z komunikatem (próba w Play z zawieszonym serwerem OK).
  - *Nowe pola Pawła (3–5.12):* wszystkie idą przez nasz zapis (pakiety `kuznia`, `drzewko`, `kowal`, `questy`; atrybuty `SkillLoadout…`), żaden system nie ma własnego magazynu danych, więc nic nie ściga się z naszym. Znalezione i poprawione u nas: wybór slotów umiejętności przepadał przy każdym wejściu (`SkillSloty` czyścił go, zanim wczytało się drzewko — teraz wraca po drzewku) i kuźnia z 80 przedmiotami przekraczała limit danych pakietu (2000 → 8000 wartości). Poza zapisem zostają plansza Mistrza Gier i drugi pet — zadania dla Pawła.
  - *Testy:* `test_zapisu.py` 25 z 25 (10 nowych, b1–b10), `test_stanu.py` 61 z 61, `publikacja_bc.py --sprawdz` 22 z 22.
  - *Co zostaje:* wdrożenie do Studio i próba w Play przez narzędzie prób (agent Karola), próba ludzi niżej, zadania Pawła w [[Zadania]]. **Po stronie kodu B3 jest zamknięte do potwierdzenia w Studio i na serwerze.**

#### Próba zapisu dla ludzi na prywatnej publikacji (ok. 30 min)
Potrzebne: wersja do wydania (`publikacja_bc.py --wydanie`), prywatna publikacja, komputer i telefon zalogowane na to samo konto Roblox. Zapisujcie godzinę każdego kroku — jeśli coś pójdzie źle, agent znajdzie to w logach serwera (Developer Console, F9 → Server).
1. **Pierwsze wejście (5 min):** wejdź na komputerze. Ma się zacząć od nowego gracza: poziom 1, 0 Rybek, 0 Gemów (nie 1000). Wybierz klasę i rasę.
2. **Gra (5 min):** walka w Lesie (najlepiej ze Strażnikiem — +Gemy), jajko u handlarza, wykucie przedmiotu w kuźni i założenie go, zakup węzła w drzewku i wybór umiejętności w slocie, jeśli jest otwarty. Zapisz: poziom, Rybki, Gemy, nazwę wykutego przedmiotu, pet, slot.
3. **Wyjście i powrót (3 min):** wyjdź z gry, odczekaj 10 s, wejdź ponownie. Ma wrócić wszystko z punktu 2 co do wartości, bez ekranu wyboru klasy. Napis „Loading your save...” może mignąć — nie dłużej niż kilka sekund.
4. **Szybki powrót (3 min):** zagraj 1 walkę, wyjdź i od razu (do 2 s) wejdź znowu. Wynik tej walki ma zostać — to był błąd wyścigu przy wyjściu.
5. **Dwa urządzenia naraz (5 min):** grając na komputerze (po walce, którą zapamiętasz), wejdź tym samym kontem na telefonie.
   - Oczekiwane: Roblox rozłącza komputer („Same account launched experience from different device”, błąd 273), telefon pokazuje chwilę „Loading your save...” (zwykle kilka sekund — stary serwer kończy zapis wyjścia) i wczytuje wszystko z komputera, łącznie z ostatnią walką.
   - Dopuszczalne: po ok. 45 s telefon wychodzi z komunikatem „Your save is still open on another server or device…”; ponowne wejście po minucie ma wczytać zapis.
   - Błąd blokujący: telefon w grze z poziomem 1 i 1000 Gemami albo bez rzeczy z komputera.
   - Na koniec wróć na komputer — ma mieć stan z telefonu.
6. **Wyjście w trakcie walki (3 min):** zacznij walkę i wyjdź, zanim się skończy; wejdź ponownie — łup tej walki może przepaść, ale nic wcześniejszego.
7. **Wynik:** odpisz w panelu „zapis działa” albo opisz, w którym kroku i co się nie zgadzało (godzina). Jeśli gracz kiedykolwiek wszedł z poziomem 1 i 1000 Gemów — to błąd blokujący wydanie.

### B4. Animacje kota w świecie
- **Dlaczego blokuje:** klipy ruchu kota (spoczynek, chód, bieg, skok, spadanie, upadek) i cztery klipy scenki bramy z kluczem rejestruje `KeyframeSequenceProvider:RegisterKeyframeSequence`, które działa tylko w Studio. W opublikowanej grze kod tylko ostrzega („poza Studio trzeba wgrać animacje”), a każdy kot gracza ślizga się bez ruchu. Klipy walki idą z danych i wgrania nie potrzebują; reszta klipów w `KotRasySwiatClient` to podgląd tylko w Studio.
- **Kto i ile:** człowiek z prawem wgrania animacji — ok. 10 klipów, ok. 1 h w Animation Editor (czy Open Cloud przyjmie animacje, nie sprawdzałem); potem agent Karola 2–3 h: podmiana na id zasobów w `src/client/KotRasySwiatClient.client.luau` (plik Pawła — potrzebna jego zgoda) i w `swiat/brama_klodka/zrodla/KotScenki.luau`, próba z dwóch kont.
- **Stan dziś:** nie zrobione — etap 6 planu `swiat/postacie/KOTY_KLAS_PLAN.md`. **Zależy od B5:** animacje trzeba wgrać pod właściciela gry. **5.12:** bez zmian (klipy ruchu poza Studio nie wgrane); nowe rzeczy Pawła — bieg ninja i ruchome części zbroi w `KotRasySwiatClient` — liczą na te klipy albo je nadpisują, więc sprawdzić razem z B4.
- **10.12 (agent Karola):** ruch kota w świecie nie wymaga już wgrywania animacji — 14 klipów gra z danych (`src/shared/KlipyKota`, dopisek w `KotRasySwiatClient`; dawna droga wraca atrybutem `KlipyZAnimatora = true` na folderze `KotyRasSwiat`). Próba 6 z 6, zgodność z Animatorem do 0,0001 studa i 0,13°. Poza Studio serwer usuwa foldery `AnimSaves` (91 195 obiektów mniej dla każdego gracza). Dla ruchu kota zależność od B5 znika. **Z B4 zostają:** cztery klipy scenki bramy (`KotScenki`) tą samą metodą, ok. 1–2 h agenta, oraz sprawdzenie na telefonie (Karol). Zgoda Pawła na dopisek w jego pliku: pytanie 210.
- **10.12 wieczorem (agent Karola):** cztery klipy scenki bramy (`KotScenki`: łapie, skok, wisi, machanie) też grają z danych — moduł wpisuje pozy prosto w stawy kota, bo awatar ma nowe stawy (`AnimationConstraint`) i jego Animator kasuje pozy z zewnątrz. Próby 9 z 9 (`swiat/brama_klodka/testy/proba_klipow_kota.py`) i 16 z 16 (`proba_krola.py --bramy-krain`), w grze po dziesiątej publikacji. **B4 po stronie agenta zamknięte; zostaje sprawdzenie ludzi na telefonie** (kot chodzi i biega, w scence bramy łapie klucz i wisi na nim).

### B5. Właściciel gry i prawa do zasobów
- **Dlaczego blokuje:** modele, dźwięki i animacje leżą na kontach Karola i Pawła; w grze opublikowanej na innym koncie mogą się nie wczytać (w sejfie od dawna: muzyka „zagra po nadaniu grze praw do pliku”, zasoby „udostępnić grze albo wgrać na grupę”). Przeniesienie gry do grupy po publikacji to ten sam kłopot od nowa.
- **Kto i ile:** decyzja ludzi (10 minut), potem udostępnienie albo ponowne wgranie 1–2 h i próba z drugiego konta 30 min (wchodzi osoba, która nie jest właścicielem miejsca: czy widać modele, czy gra muzyka i animacje).
- **Stan dziś:** otwarte od 14.11 — D-044 mówi „jedna gra w grupie”, Karol odpowiedział „Paweł stworzy grupę”, ale nie ma śladu, że grupa jest, a zadanie założenia grupy czeka (pytanie 31, zob. sekcja 5). **5.12:** agent Pawła nadał grze prawo „Use” do 45 modeli (5 tarcz i 40 zbroi Lasu) — to tylko część zasobów; decyzja o grupie i właścicielu gry (pytanie 31) bez zmian.
- **8.12:** Karol: konto Pietruchszek, właściciel gry, to Paweł — gra jest na prywatnym koncie Pawła. Pierwsza prywatna publikacja poszła 8.12 ok. 21:50 (wersja do wydania z `publikacja_bc.py --wydanie`, znacznik 21:48); test na telefonie i zapisu (B3, B9) w toku. Grupa nadal nierozstrzygnięta (pytanie 31): animacje kota (B4) wgrywa Paweł, najlepiej po decyzji, czy gra przechodzi do grupy przed startem publicznym.

### B6. Kuźnia i jej katalog w Studio
- **Dlaczego blokuje:** kuźnia to główna pętla (D-214), a w Studio leży starsza wersja danych — 24 bronie Bagna i Dżungli, 6 legend, 3 Unique i 10 tarcz nie wypadają z wykuwania. Tych przedmiotów brak też w `Shared.Items` i `Shared.IkonyPrzedmiotow` (okna ekwipunku, kuźni, sklepu), czyli wykuty przedmiot nie ma ikony. Do tego puste pule: serwer odmawia wykucia („pusta pula”) drugiej ręki Maga oraz butów i rękawic w Bagnie i Dżungli.
- **Kto i ile:** Paweł 2–3 h: przebudowa `python swiat/kuznia/zbuduj.py --skrypty` (15 min), ikony (ok. 1 h; gotowe linie z `python -B swiat/postacie/bronie_efekty_ikony.py luau`), puste pule — dopisać albo schować kategorię (30–60 min), próba: każda z sześciu kategorii w każdej krainie daje wynik.
- **Stan dziś:** dane w repo gotowe (3.12 wieczorem: `DaneKuzni.luau` zawiera już legendy, tarcze i Unique), do Studio nic nie wgrano — kuźnię przebudowuje Paweł, agent Karola jej nie nadpisuje. **5.12: prawie zamknięta.** Kuźnia przebudowana i wdrożona w Studio (zapisy miejsca 876–901): dane podzielone na `DaneKuzni` i `DaneKuzniPrzypadki`, w puli 24 bronie Bagna i Dżungli, legendy, tarcze, 155 zbroi gładkich i Unique; buty i rękawice Bagna i Dżungli uzupełnione zbrojami gładkimi. Zostają: ikony 24 broni setów, 3 Unique i Skrzydła Smoka w `IkonyPrzedmiotow` (legendy i tarcze dopisane 5.12), druga ręka Maga (brak puli OffHand) i próba „każda kategoria w każdej krainie daje wynik”.

### B7. Przejście gry bez treningu, do końca
- **Dlaczego blokuje:** od 30.11 trening nie istnieje (D-192), statystyki idą z przedmiotów, drzewka i petów, a ostatnie liczby balansu pochodzą z 29.11 — sprzed D-192 i D-214. Nikt nie sprawdził, że Strażnicy trzech krain są do pokonania na przedmiotach z kuźni, że pierwsze wykucie przychodzi w kilka minut (założenie D-214: ok. 5 minut, 3–4 walki) i że nie ma ślepego zaułka. D-210 chce „totalnie losowego gracza” przed wydaniem.
- **Kto i ile:** agent Karola 3–4 h (symulator `swiat/przejscie_gry`, próba dymna w Play od startu do tabliczki „DESERT — COMING SOON”, liczby kuźni) + człowiek: jedno przejście na żywo, ok. 1,5 h.
- **Stan dziś:** niezaczęte — zadanie D-200 czeka „na wdrożenie zmian”. Tu wystarczy „da się przejść”; dokładne tempo (godzina na krainę) jest w W2. **5.12:** niezaczęte; doszły nowe liczby bez symulacji — łup składników 1–3 / 2–4 / 3–6, premie setów 5–25%, szanse zbroi w kuźni, drzewko klas (zadanie „Balans po pracy Pawła” w [[Zadania]]).

### B8. Atrapy po testach
- **Dlaczego blokuje:** (a) okno sklepu Robuxowego pokazuje ceny 49–999 Robuxów, ale każdy produkt ma `produkt = 0` i nie ma serwera paragonów (`ProcessReceipt`) — nic nie sprzedaje, więc to atrapa, którą zobaczą dzieci; (b) `PlayerStatsDefaults.server.luau` ma `Gems = 1000` z dopiskiem „przed premierą wrócić do 0” (stan gracza zwykle to nadpisuje, ale lepiej nie ryzykować).
- **Kto i ile:** Paweł 30–45 min: schować przycisk i okno Robux do czasu prawdziwego sklepu (zrobienie go naprawdę to dzień+, zob. sekcja 3), `Gems = 0`.
- **Stan dziś:** nie zrobione (sprawdzone w repo). **5.12:** bez zmian — 10 produktów z `produkt = 0` w `SklepRobuxDane.luau` i `Gems = 1000` w `PlayerStatsDefaults.server.luau` (sprawdzone w repo). **25.12:** zamknięte — sklep ma prawdziwe produkty i paragony, a `Gems = 0`.

### B9. Publikacja, strona gry i próba na telefonie
- **Co:** (a) `python -B tools/publikacja_bc.py --wydanie` w Studio i kontrola znaczników; (b) Plik → Opublikuj klika człowiek (uprawnienie Open Cloud do publikacji miejsca nie jest nadane) i sprawdzenie `Updated`; (c) wejście z telefonu i z drugiego konta: zapis, animacje, muzyka, jajko, kuźnia, okna; (d) strona gry: ikona, miniatury, opis, ocena wieku (kwestionariusz w Creator Hub — sprawdzić aktualne wymagania) i zmiana prywatnej na publiczną; (e) `--proby`, żeby wrócić do wersji do prób.
- **Dlaczego blokuje:** 21.11 Pet Arena poszła do testerów z kontenerem usuniętym przez strażnika i „nie działała na telefonie”. Telefon jest też jedynym miejscem, gdzie wyjdą rozmiary okien (przegląd 30.11: przyciski 13–30 px, czat zasłania panel gracza, drzewko się nie mieści).
- **Kto i ile:** agent Karola 1–1,5 h (build, kontrola); Karol albo Paweł 1–2 h na kliknięcia i telefon; strona gry ok. 1 h (stan ikony i miniatur nieznany — sprawdzić).
- **Stan dziś:** narzędzie gotowe i sprawdzone offline; build w Studio dla obecnego stanu nie był jeszcze sprawdzany w tej notatce. **5.12:** `python -B tools/publikacja_bc.py --sprawdz` (offline) — 22 z 22 pakietów OK; build w Studio i publikacja nie były robione. Uwaga: `test_walki2` zgłasza haczyk `Sygnaly/Sterowanie` jako testowy — dobicie Unique (D-234) nie zadziała w wydaniu, dopóki haczyk się nie zmieni (pytanie 173).

## 2. Ważne, ale do obejścia — wydanie możliwe, tylko gorsze

- **W1. Cztery krainy (D-210).** Z trzema krainami i tabliczką „coming soon” da się wydać; z czterema nie przed ok. 14.12 (pytanie 1). Wybór ludzi.
- **W2. Tempo: godzina na krainę (D-200).** Symulator z 29.11 (przed zmianami z 30.11) dawał ok. 80 min na trzy krainy, a plan to ok. 3 godziny. Przy krótkiej grze gracz skończy w pierwszej sesji i nie ma po co wrócić. Do wydania wystarczy B7; przeliczenie i łagodne rosnięcie starszych potworów — pierwsza aktualizacja albo noc po wydaniu. Agent Karola, 4–6 h.
- **W3. Poradnik (D-209).** Pełny „start od przegranej z bossem, król prowadzi po ekwipunku i drzewku” to dni pracy i wymaga wyboru wariantu K albo A z [[Poradnik — pierwsze minuty gracza (propozycja)]]; pytanie 142 zamknięto jako „nieaktualne”, nie rozstrzygnięto. Na wydanie proponuję wersję minimalną: 10 Diamentów na start, wskazówki z `wskazowki_gry` (jajko, pierwsza walka, pierwsze wykucie), król z kluczem jak dziś. Agent Karola ok. 3–4 h, okna po stronie Pawła. Ryzyko pominięcia: nowy gracz bez prowadzenia odpada w pierwszych minutach (do sprawdzenia próbą „losowego gracza” z B7).
- **W4. Zbroje na kocie (etap 5 „same koty”).** Zbroje Bagna i Dżungli nie mają jeszcze modeli 3D (robi je agent Pawła, najpierw 3 Unique i 6 legend). Statystyki działają, ale kot wygląda tak samo. Nie sprawdziłem, czy wykuta zbroja pojawia się na kocie w ogóle: serwer kuźni nie ustawia atrybutu `StrojProba_<klasa>`, a okno ekwipunku jest u Pawła. Jeśli próba pokaże, że zbroje nie wchodzą na kota — albo etap 5 (Paweł okno, agent Karola atrybut, 2–4 h), albo zbroje zdjęte z puli na pierwszą wersję (zostają bronie, tarcze, efekty). **5.12:** obawa odpada — zbroje gładkie wszystkich zestawów są na kocie i w puli kuźni, a wykuta zbroja wchodzi na kota przez atrybut `StrojKuzni_<klasa>`; zostaje ocena wyglądu w grze.
- **W5. Ekran ładowania i polskie teksty (Paweł, 1–2 h).** Pierwszy ekran gry ma stary napis „ŁADOWANIE PRZYGODY…”, wskazówki o Twierdzy i dropperach (Twierdzy w grze nie ma) i ludzkiego rycerza; w grze zostały też polskie napisy („Kup jajko”, „Jajko już pęka…”), a język gry to angielski (D-045). Źródło ekranu: `tools/studio/build_loading_screen.luau`.
- **W6. Okna na telefonie i wydajność.** Poprawki z próby w B9 (okna kuźni, enchantera, ekwipunku, drzewka) — 2–4 h u Pawła; pomiar walki i scenki na tanim telefonie (cel 30 klatek/s) i do ok. 2500 ruchomych części petów przy 12 graczach. Jeśli telefon okaże się nieużywalny, zamienia się w bloker.
- **W7. Znane luki kuźni.** Szansa zaklęcia według rzadkości nie działa w walce (stałe 30% Jad i 25% Ogień), premie setów (2 i 4 części) nie są w silniku, składniki nie pokazują się na ekranie łupu — działa, ale „bez fajerwerków”; moment do nagrania (bęben, rzadkie trafienie) jest najważniejszy dla marketingu, więc ekran łupu warto zrobić przed wydaniem (Paweł, ok. 1 h). **5.12:** premia za komplet 5 części działa w walce (D-231; progów 2 i 4 części nie ma), składniki są w ekwipunku (zakładka OTHERS), ale nie na panelu wyniku walki (pytanie 174); szansa zaklęcia bez zmian.
- **W8. Pomiar po wydaniu.** Własna telemetria (D-023) nie jest włączona; bez niej widać tylko statystyki Creator Hub (retencja, długość sesji). Dla „bety na test rynku” (D-149) to wystarczy na start; włączenie to 1–2 h i klucz tylko do odczytu.
- **W9. Marketing.** Pierwszy post dopiero po sprawdzonym wydaniu, nie przed; klipy z gry nagrane do tej pory są w kolejce.

## 3. Po wydaniu
- Pustynia i kolejne krainy (Karol: „noc dla agenta”), lochy (D-210, odpowiedź na pytanie 106 — wariant b).
- Drzewko heksagonalne i nowe UI (D-204, Paweł); zakładka MONSTERS w Indexie i nagroda za pełny Index (pytanie 141).
- Sklep Robuxowy naprawdę (D-202): produkty w Creator Hub, serwer paragonów, bez losowań (D-015), skill `roblox-monetization`.
- Ulepszanie przedmiotów z ryzykiem utraty (D-226) — przy publiczności „także najmłodsi” (D-022) ostrożnie z mechaniką utraty przedmiotu; zdanie agenta do omówienia przy wdrożeniu.
- Zbroje 3D pozostałych zestawów, premie setów w silniku, fontanna (D-211), Twierdza i walki petów (D-149).
- Pełny poradnik z D-209, przeliczenie tempa (W2), balans po danych z prawdziwych graczy.

## 4. Kolejność na 4–6.12

Szacunek łączny po stronie agenta Karola: ok. 10–14 h pracy (B2–B4, B7, B9), czyli rzędu 1,5–2 mln tokenów — wyceniam po godzinowym koszcie planu „same koty” (ok. 0,15 mln na godzinę); mieści się w tygodniu, ale tylko przy jednej–dwóch pracach naraz (zasada „agenci na Opus, mniej naraz”). Po stronie Pawła ok. 4–6 h w Studio.

**Piątek 4.12**
- *Rano, 10 minut obaj:* decyzje z sekcji 5 (trzy krainy, zakres prac Pawła, właściciel gry — pytanie 31).
- *Paweł (przed południem, ok. 4 h):* B1, B2 (swoje sześć), B8, B6 (przebudowa kuźni, ikony, puste pule). W tym czasie jego agent nie robi drzewka ani zbroi — obie prace konkurują o to samo Studio.
- *Agent Karola (dzień):* B2 (swoje dwa), potem B3 (przegląd zapisu i poprawki), potem B7 (symulacja i próba dymna).
- *Karol albo Paweł (popołudnie, ok. 1 h):* B4 — wgranie klipów kota pod ustalonego właściciela (po B5); agent Karola podmienia id i próbuje.
- *Noc piątek → sobota (agent Karola, Studio na wierzchu, ekran zaciemniony):* B9 a: `--wydanie`, kontrola, próba w Play; Paweł w tym czasie strona gry (ikona, miniatury, opis, ocena wieku).

**Sobota 5.12**
- *Rano:* Plik → Opublikuj (Karol albo Paweł, wersja prywatna), sprawdzenie `Updated`; próba z telefonu i z drugiego konta (ok. 1 h, obaj). Lista błędów trafia do zadań.
- *Reszta dnia:* poprawki — Karol (zapis, animacje, przejście), Paweł (okna na telefonie, ekran ładowania, W5–W7); wieczorem druga publikacja.

**Niedziela 6.12**
- *Przejście gry od zera przez człowieka* (ok. 1,5 h, „losowy gracz”) z wyjściem i powrotem w połowie (zapis); wieczorem decyzja „wydajemy / jeszcze dzień”. Wydanie publiczne tego dnia tylko, jeśli obie próby przeszły czysto.

**Poniedziałek 7.12** — rezerwa na poprawki z niedzieli, brak nowych funkcji.
**Wtorek 8.12** — przełączenie na publiczną rano (Karol albo Paweł), obserwacja przez cały dzień (liczba graczy, błędy w konsoli serwera, zapisy). **Środa 9.12** — rezerwa.

### Kolejność po 5.12 (propozycja agenta z 5.12, nie przyjęta)

Piątkowe i sobotnie okno z planu wyżej minęło bez prywatnej publikacji, więc plan przesuwam o dwa dni.

**Sobota 5.12 (reszta dnia) i niedziela 6.12**
- *Paweł (ok. 2–3 h w Studio):* B1, B2 (swoje sześć podglądów), B8 — zanim jego agent zacznie kolejne nowe rzeczy (konkurują o to samo Studio).
- *Agent Karola:* B2 (swoje dwa), B3 (przegląd zapisu z nowymi polami), B7 (symulator z nowymi liczbami, próba dymna).
- *Ludzie, niedziela wieczorem (10 minut):* trzy krainy czy cztery, zakres prac Pawła w pierwszej wersji, właściciel gry i grupa (pytanie 31; B5).

**Poniedziałek 7.12** — B4 (klipy kota pod właściciela), `--wydanie`, prywatna publikacja, próba z telefonu i z drugiego konta; lista błędów do zadań.
**Wtorek 8.12 – środa 9.12** — poprawki, druga publikacja, jedno przejście od zera przez człowieka z wyjściem w połowie (zapis).
**Czwartek 10.12** — przełączenie na publiczną rano, obserwacja przez cały dzień; **piątek 11.12** rezerwa.

Najwcześniej publicznie wtorek 8.12 — tylko gdy B1, B2, B8 i B5 zejdą do niedzieli, a prywatna publikacja pójdzie w niedzielę wieczorem bez poprawek. Realnie liczę na czwartek 10.12.

## 5. Pytania do ludzi

**Pierwsza wersja: trzy krainy czy cztery?**
- D-210 mówi o czterech krainach po ok. godzinie; w grze są trzy (Las, Bagno, Dżungla), za Dżunglą brama i tabliczka „DESERT — COMING SOON”.
- (a) Wydajemy trzy krainy, Pustynia jako pierwsza aktualizacja (polecam); (b) czekamy na Pustynię z wydaniem; (c) inaczej.
- Gra: bc · Dotyczy: D-210
- Szczegóły: Pustyni nie ma w grze — brak mapy pasa, potworów, strażnika, zestawów przedmiotów i jajek (paczka setów Pawła z 2.12 obejmuje Las, Bagno i Dżunglę); Karol 19.11 wstrzymał ją (D-106). Szacunek agenta dla (b): 4–6 dni pracy obu stron, wydanie ok. 14–16.12; to szacunek agenta, nie pomiar. Przy (a) gracz po Strażniku Dżungli kończy treść; tabliczka jest, ale lepiej, żeby wtedy też dostał nagrodę i powód powrotu (farma składników, nowe wykucia).
**Odpowiedź:**

**Co z prac Pawła wchodzi do pierwszej wersji?**
- Agent Pawła pracuje nad drzewkiem heksagonalnym (D-204), sklepem Robuxowym (D-202), „UI trenera” (pytanie 160) i zbrojami 3D; żadne z nich nie jest potrzebne do przejścia gry.
- (a) Do wydania tylko to, co gotowe i sprawdzone do niedzieli 6.12: stare drzewko zostaje, sklep Robux schowany, zbroje bez modeli 3D zostają statystykami; reszta w aktualizacjach (polecam); (b) czekamy na nowe drzewko i sklep Robux — wydanie o kilka dni później (ile — poda Paweł).
- Gra: bc
- Szczegóły: prace z listy B (B1, B2, B6, B8) zajmują Pawła w Studio przez piątek przed południem, a zbroje 3D i drzewko konkurują z nimi o to samo okno. (a) oznacza też wydanie bez przychodu: sklep Robuxowy schowany, pierwsza fala graczy zagra za darmo — zgodne z „betą na test rynku” (D-149), ale warto to powiedzieć wprost. Zmienię zdanie na (b), jeśli Paweł powie, że nowe drzewko jest gotowe do wdrożenia i zapisu (zapis drzewka to osobne ryzyko dla B3: nowe id węzłów unieważnią stare zapisy).
**Odpowiedź:**

**Pytanie 31 (grupa i właściciel gry) — do odpowiedzi w piątek rano.**
- To nie jest nowe pytanie: [[Pytania otwarte]] ma je od 14.11 (D-044), z częściową odpowiedzią Karola („Paweł stworzy grupę”).
- Brakuje: czy grupa już jest, na czyim koncie publikujemy pierwszą wersję i czy zasoby obu osób są dla niej udostępnione — od tego zależy B4 i B5. Odpowiedź wpisać tam, nie tutaj.

## Powiązane
- [[00 Start]] · [[Rejestr decyzji]] (D-210, D-207, D-209, D-200, D-214, D-226) · [[Zadania]] · [[Pytania otwarte]] (31, 90, 142)
- [[Sesja główna 2026-11-30 — zapis ustaleń]] · [[Plan playtestu przed premierą]] · [[Poradnik — pierwsze minuty gracza (propozycja)]] · [[Kuźnia i enchanter — dane i balans (propozycja)]] · [[Telemetria gry]] · [[Prompt dla agenta Pawła — zbroje 3D z ikon (2026-12-03)]]
- Narzędzie wydania: `tools/publikacja_bc.py`, lista pakietów `tools/publikacja_bc.json`; plan kotów: `swiat/postacie/KOTY_KLAS_PLAN.md`
