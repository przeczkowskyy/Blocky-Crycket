# Areny walki zależne od biomu (D-095) — projekt

Status: **propozycja** (decyzja D-095 Karola z 17.11.2026: „arena walki musi zmieniać się z biomem” i ma mieć
dopracowane tło; wygląd i ustawienia z rozdz. „Do zmiany” czekają na ocenę Karola).

Dziś każda walka (tablica „PRÓBA WALKI”, stary las, las-pas, Bagno) toczy się na jednej polanie prototypu
`Workspace/TestWalki2/Arena`. Ten pakiet daje trzy osobne areny z klocków i cienkie wywołanie w odtwarzaczu walki, które
stawia scenę na arenie biomu źródła walki. Bez kontenera `Workspace/ArenyWalki` (albo przy błędzie) wszystko działa jak dziś.

## Areny

Trzy pierwsze (las, Bagno, plac) są przyjęte i stoją w Studio; czwarta (Dżungla, noc 17/18.11) stoi w Studio od
18.11 ok. 02:00 i przeszła walki z prawdziwymi potworami pasa (rozdz. „Dżungla”); piąta (Pustynia, 17.12.2026, rozdz.
„Pustynia”) i szósta (Góry, 21.12.2026, rozdz. „Góry”) — propozycje do oceny Pawła.

| Arena | Charakter | Z czego |
|---|---|---|
| **Polana Pod Koronami** (las, las-pas) | słoneczna polana w starym lesie: jasny ubity plac i nasłoneczniona trawa, za nimi ciemniejsze wnętrze lasu | olbrzymie pnie (Ø 7–9) z koronami wysoko nad polaną (dziura nieba nad placem), smugi światła między pniami, wielkie muchomory jako kulisy po bokach walczących, wysepki z paproci i grzybków, dwa rzędy drzew coraz ciemniejsze w głąb, korony nad polaną, dalekie sylwety i wzgórza w mgle |
| **Pomost Nad Topielą** (Bagno) | okrągły pomost z desek nad ciemną wodą, mgła przy wodzie | kładka prowadzi do krzywej chatki na palach w środku tła (między walczącymi w planie ogólnym), dwie kolejne chatki i wieża z zieloną latarnią, korzeniaki, trzcina i pale z latarniami po bokach, kępy z grzybieniami, cypryśniki z brodą mchu i wierzby, sylwety cypryśników w mgle |
| **Plac Ćwiczeń Pod Murem** (tablica prototypu) | piaszczysty krąg z kredowym pierścieniem pod murem miasteczka | manekiny, stojaki z drewnianą bronią, tarcze łucznicze i bele po bokach walczących; trybuna, namioty, chorągwie z girlandą; mur z bramą na osi tła i basztami, dachy domków za murem, twierdza na wzgórzu; od strony widowni jarmark i drzewa |
| **Dziedziniec Słonecznego Zegara** (Pustynia) | plac z jasnego piaskowca z mozaiką zegara słonecznego przed Pastelową Piramidą, ciepła jasna mgiełka | posadzka jak Krąg Klepsydry mapy (pierścień lila, 12 znaków godzin, turkusowy krąg, złote słońce na jasnej lila), obręcz z bloków piaskowca z kremowymi czapkami; na osi tła piramida mapy (najniższy stopień w lila w cieniu), jasny trakt do niej między obeliskami z kryształami i aleją kotów-sfinksów w lila; kulisy: obeliski, posągi kotów, palmy, kaktusy, kryształy; ściana z mes-tortów i skał A–E (za walczącymi koral i lila), wydm-bez, palm i kaktusów; od widowni Wielka Klepsydra i namioty w paski; dalekie mesy, wydmy i piramidy, wysoki wał (34); kurz, złote iskry przy obeliskach, turkusowe ogniki |
| **Hala pod Krzywym Rogiem** (Góry) | górska hala z murawą i kręgiem z płyt łupka, za nią turnie w śniegu, chłodna jasna mgiełka | plac z płyt łupka w kręgu, murawa, kremowy krąg z czerwoną gwiazdą jak na chorągiewkach mapy; na osi tła szlak między menhirami do dzwonnicy hali (kopiec głazów, dwa słupy, daszek, dzwon z sercem, chorągiewki), za nią Krzywy Róg (turnia 52 wys. z dwoma ramionami); kulisy: menhiry z runami, świerki, kosówka, wrzos, kopczyki, owce, bele siana, słupy dzwonka; ściana z turni w łukach i świerków; od widowni szałas pasterski; dalekie turnie w śniegu i zielone wzgórza w mgle, wał 40; pyłki przy menhirach, lodowe ogniki, ptaki |
| **Dziedziniec Zarośniętej Świątyni** (Dżungla) | kamienny dziedziniec przed schodkową świątynią zarośniętą dżunglą, wilgotna zielona mgła, sklepienie liści | plac z płyt z fugami, złotym znakiem i plamami mchu; na osi tła między walczącymi czteropiętrowa świątynia ze schodami, ciemnym wejściem i świecącymi znakami, po jej bokach dwa posągi, z prawej wodospad ze skały do sadzawki; kulisy: posągi z lianami i świecącymi oczami, liście-parasole i świecące kwiaty; złamane i stojące kolumny, palmy i drzewa dżungli z lianami, sklepienie koron nad placem; spadające płatki, świetliki, mgiełka przy wodospadzie |

Rodziny drzew, grzybów, skał, roślin Bagna i rekwizytów miasteczka są **importowane** z map (`swiat/biom_las`,
`swiat/bagno_pas`, `swiat/krzywe_miasteczko`) — te same sylwetki i paleta co w biomach; własne są tylko rzeczy aren
(`rekwizyty.py`). Pustynia bierze rośliny, skały, piramidę, obeliski, posągi kotów, kolumny, dzbany i namioty mapy
Pustyni (`swiat/pustynia_pas/rosliny.py`, `struktury.py`, `miejsca.py`) i jej paletę Candy Sky (`kontekst.KOLORY_PUSTYNI`,
klucze `pu_`). Dżungla bierze rośliny i paletę mapy Dżungli (`swiat/dzungla_pas/rosliny.py`,
`kontekst.KOLORY_DZUNGLI`); posągi, świątynia, wodospad, kolumny i brama są w `rekwizyty.py`. Żadnych nazw ani wyglądu z innych gier, żadnych uploadów — klocki i wbudowane materiały.

## Warstwy scenografii (od placu na zewnątrz)

1. **Plac** r 22 (= `Ustawienia.PROMIEN_PODESTU`, jak dziś), wierzch dokładnie na wysokości sceny; nic nad nim.
2. **Obręcz** r 23–25, ≤ 1 wys.: kamienie / pale z liną / niska barierka (przerwy na osi tła).
3. **Bliskie** — niskie rekwizyty w kępach (nie rozsypane), na tle i od widowni.
4. **Kulisy boczne** — wyższe rzeczy w klinach ±15° za walczącymi (tam kamery nie latają): brzegi kadru planu ogólnego.
5. **Ściana biomu** r ok. 62–125: drzewa, chatki, mur z domkami — generator sam odsuwa je poza wolną przestrzeń kamer.
6. **Korony / dachy** — korony nad polaną od 31 wys. (nad wszystkimi kamerami), dachy za murem.
7. **Dalekie sylwety** r 130–225 jaśniejące ku mgle + ciągły niski **wał horyzontu** r 232 i grunt r 240.

## Wolna przestrzeń kamer (liczona, nie zgadywana)

`kamery.py` przenosi wzory ujęć z `OdtwarzaczWalki2.luau` (plan ogólny, z boku, zza pleców, zbliżenie, krytyk ze skokiem
i zamachem, lot pocisku z obu stron, na siebie, efekt, pokonany, objazd 20°–142°) i poprawkę „twarz potwora” (wszystkie
36 kandydatów obrót × odjazd 1,0–1,8) dla każdej pary: 3 klasy × 10 potworów i lustro, wymiary z `swiat/test_walki2/dane`.
Wynik: 120 900 położeń kamery + odcinki widoku do celu i do postaci (0,25 / 0,6 / 1,0 wysokości) →
`profil_kamer.json` (promień wolny w przedziałach 3° × 0,5 wys.). Liczby: kamery do **r 87** (Strażnik Topieli, odjazd
1,8 od strony widowni) i **y 25,4**; od tła (−Z) wolne trzeba trzymać do ok. r 62 do wysokości 23, od widowni (+Z) do
r 88, a kliny ±15° za walczącymi są wolne już od r ≈ 17 — stąd kulisy boczne. Profil liczy się sam od nowa, gdy zmienią
się wymiary aktorów (odcisk danych; nowy duży potwór, np. Wąż Stu Lian 18 wys., odsunie ścianę sam).

**Profil na arenę** (od Dżungli): wpis w planie może mieć listę `przeciwnicy` — wtedy arena ma własny
`<arena>/profil_kamer.json` liczony tylko dla 3 klas i tych potworów (+ lustro). Trzy pierwsze areny nie mają listy
i dzielą `profil_kamer.json` zamrożony na zestawie z 17.11 (`plan.PRZECIWNICY_17_11`: 5 potworów lasu i 5 Bagna), więc
nowi potwory dżungli ich nie przesuwają. Potwór bez danych w `swiat/test_walki2/dane` dostaje wymiary szacunkowe
z `kamery.ZAPASOWI`; profil i `sprawdz.py` to zaznaczają („szacunkowi”), a odcisk liczy się z wymiarów, więc po
dopisaniu prawdziwych danych profil przeliczy się sam przy następnym `generuj.py`.

Kontrola (`generuj.py` przy każdym obiekcie, `sprawdz.py` i `testy/test_aren.py` na gotowych plikach): **żaden punkt
bryły żadnej części** (chmura punktów wypełniająca blok, klin, klin narożny, walec, kulę) nie leży w wolnej przestrzeni
(zapas 1 stud), a nad placem nie ma nic poza gruntem. Odtwarzacz nie omija brył otoczenia, więc tę zasadę trzyma arena.

## Horyzont i tło za postaciami

`sprawdz.py` rzuca promienie z 27 kamer skrajnych (najdalsza w każdej ósemce kierunków, najwyższa, plany ogólne trzech
par z obu stron, objazd co 30°) co 1° w poziomie i 0,5° w pionie od krawędzi gruntu do +2°: każdy trafia w bryłę albo
grunt — nigdzie pustego nieba nisko ani „końca świata” (przecięcia dokładne z wielościanami i kulą). Tło za postaciami:
w planie ogólnym trzech par z obu stron — średni walor L* tła w prostokącie postaci, udział bardzo jasnych (L* > 85)
i Neonu (uwaga powyżej 12 % / 4 %). Wyniki ostatniego przebiegu: `sprawdz_wynik.json`.

## Budżet części

**1200 na arenę** (twardy limit 1500); dziś las 1126, Bagno 1194, plac ćwiczeń 1108, Dżungla 1199, Pustynia 1187, Góry 1136. Uzasadnienie: w walce na ekranie
jest jedna arena (pozostałe stoją ≥ 800 studów dalej i telefon na niższej jakości ich nie rysuje), dwóch aktorów
(do ok. 1100 brył Strażnika Gaju), efekty i interfejs. Mapy biomów mają 8–9 tys. części i chodzą na telefonie, a arena
to ok. 1/8 tego. Wszystkie części: Anchored, bez CanCollide, CanQuery i CanTouch (poza fizyką i zapytaniami), dalej niż
110 bez cienia; duże proste bryły zamiast drobnicy (sylwety 2–3 części, wał 24 kliny). Pamięć: trzy areny Persistent to
ok. 3,4 tys. części u każdego gracza przez całą grę (rzędu kilku MB), z Dżunglą ok. 4,6 tys.

## Gdzie stoją i streaming

`Workspace/ArenyWalki/{Las, Bagno, Proba, Dzungla, Pustynia, Gory}` w (−3000, 0, 1000 / 1800 / 2600 / 3400 / 4200 / 5000) — z dala od wszystkich map (najbliżej
teleport krain i demo, > 2,5 tys. studów) i od siebie (800). Modele mają **`ModelStreamingMode = Persistent`**: przychodzą
do klienta po dołączeniu i nie są wypychane, więc wejście w walkę nigdy nie pokazuje pustej areny, choć postać gracza
stoi tysiące studów dalej (dziś serwery lasów co sekundę proszą o streaming starej areny — dla nowych aren nie trzeba).
Aktorzy dalej klonują się z szablonów `TestWalki2/Aktorzy`, które te prośby nadal wczytują. Gdyby arena jeszcze nie
doszła do klienta (pierwsze sekundy po dołączeniu), moduł zwraca „arena_niewczytana” i walka idzie na starej arenie.

## Wybór areny i zapas

`OdtwarzaczWalki2.luau` (5 dokładnych podmian): `modulAren()` szuka `Workspace/ArenyWalki/Moduly/ArenyWalki`,
`Sesja:wybierzArene()` woła `ArenyWalki.przygotuj({ zrodlo = nazwa kontenera, kontener, folder = scena lokalna })` w
`pcall` przed chowaniem obcych, `cfSceny` = znacznik `Scena` areny albo `U.scena()`, pudło chowania obcych z areny, model
areny wykluczony. Źródła: `TestWalki2` → plac ćwiczeń, `LasPotwory` i `LasPasGra` → las, `BagnoPasGra` → Bagno,
`DzunglaPasGra` → Dżungla (gdy ten kontener powstanie i serwer walki go przyjmie, rozdz. „Dżungla”), `PustyniaWalka`
(próbne walki Pustyni w Studio) i `PustyniaPasGra` (przyszły pakiet krainy) → Pustynia, `GoryWalka` i `GoryPasGra` → Góry; atrybut
`BiomAreny` kontenera źródła ma pierwszeństwo. Atrybuty klienta: `OstatniaArena`, `OstatniaArenaPowod`. Wyłączenie bez
usuwania: atrybut `Wylaczone = true` na `Workspace/ArenyWalki`.

## Nastrój lokalny (tylko u gracza, tylko na czas walki)

- Mgła: lokalne właściwości `Lighting.Atmosphere` (Density, Offset, Haze, Glare, Color, Decay z planu); przy końcu wracają
  wartości zastane. Kontener ustawia lokalnie `CelMglyPasa = 1`, więc mgły pasów (`MglaPasa` lasu-pasa i Bagna) ustępują
  według swojej umowy i przejmują po walce bez mignięcia. Wspólne ustawienia miejsca nietknięte.
- Detale (lokalne części w folderze sceny, ≤ ok. 40 instancji, ruch `BulkMoveTo`, położenia z czystych funkcji
  `LogikaAren`): las — spadające liście i pyłki w smugach światła; Bagno — 9 błędnych ogników (3 ze światłem) i bąbelki;
  plac — łopot chorągwi i girlandy (lokalna zmiana CFrame części areny, przywracana), kurz, trzy ptaki wysoko;
  Dżungla — 16 płatków kwiatów (róż, żółć, czerwień, biel), 10 świetlików (2 ze światłem), mgiełka przy wodospadzie;
  Pustynia — unoszący się kurz za walczącymi, złote iskry przy obeliskach i kryształach (6 źródeł), 6 turkusowych ogników
  (1 ze światłem).
- Sprzątanie: `uchwyt:zakoncz()` z listy sprzątania sesji (ZAMKNIJ, POMIŃ, reset postaci, błąd) i sam, gdy zniknie scena.

## Przepis na kolejną arenę (Dżungla i dalej)

1. W `plan.py` nowy wpis w `ARENY`: nazwa, `model`, `biom`, źródła (nazwa kontenera biomu), `O` (wolne miejsce ≥ 800 od
   innych aren), ziarno, grunt, plac (`ziemia` / `pomost` / `piasek`), obręcz, warstwy z rodzinami, punkty (kulisy boczne
   i znaki biomu), sylwety z wałem, nastrój (Atmosphere) i detale.
2. Brakujące rodziny (np. liście-parasole, posągi, mosty z lian) — funkcja w `rekwizyty.py` + wpis w `generuj.RODZINY`.
3. `python -B swiat/areny_walki/generuj.py` → `sprawdz.py` → `podglad.py --blender` → `testy/test_aren.py`.
4. Studio: `zbuduj.py --tylko <arena>`; kontener biomu może zamiast wpisu w źródłach mieć atrybut `BiomAreny`.
Kod odtwarzacza i modułu się nie zmienia.

## Pliki i polecenia

| Plik | Co robi |
|---|---|
| `plan.py` | dane aren (warstwy, punkty, sylwety, nastrój, detale, źródła) |
| `rekwizyty.py` | rodziny rekwizytów aren + paleta (mapy + kolory aren) |
| `kamery.py`, `profil_kamer.json`, `<arena>/profil_kamer.json` | wolna przestrzeń kamer z wzorów odtwarzacza (`kamery.py [arena] [--odswiez]` liczy od nowa, ok. 20 s) |
| `generuj.py` | plan → `<arena>/czesci.json`, `<arena>/znaczniki.json`, `zrodla/DaneAren.luau` |
| `sprawdz.py`, `sprawdz_wynik.json` | kontrola: wolna przestrzeń, budżet, horyzont, tło, zakres (ok. 3 min) |
| `podglad.py`, `render_blender.py` | podglądy z kamer walki (Pillow szybko albo Blender z mgłą) → `<arena>/podglad/` |
| `geom.py` | geometria części, przejście scena ↔ świat |
| `zrodla/ArenyWalki.luau`, `LogikaAren.luau`, `DaneAren.luau` | moduły klienta (Workspace/ArenyWalki/Moduly) |
| `zbuduj.py` | budowa w Studio (`--sucho`, `--tylko`, `--moduly`, `--usun`); `--tylko` nie rusza modeli innych aren (od 17.12 także ich atrybutu `LiczbaCzesci`) |
| `testy/test_aren.py` | testy bez Studio (logika interpreterem luau_mini, dane, areny, wywołania w odtwarzaczu) |
| `testy/zrzuty_aren_play.py`, `klatki_wyniki.json` | Play: walki z każdego źródła, zrzuty każdego ujęcia → `<arena>/klatki/`, `--klatka` czas klatki (też na starej arenie) |

## Do zmiany (ustawienia przyjęte bez decyzji)

Położenia aren w świecie; budżet 1200; nastrój (las Density 0,34 Color CFE3C9, Bagno 0,44 AAB68F, plac 0,27 EADBC2,
Dżungla 0,34 8FC79A Haze 1,5); cały wygląd Dżungli (świątynia na osi tła, brama od widowni, korony od wys. 34);
gęstość ogników, liści i ptaków; kąty i odległości kulis; mapowanie stary las → arena leśna; plac ćwiczeń dla tablicy
prototypu (tablica nie ma biomu — mógłby to być też las); koronę nad polaną od wysokości 31.

## Ryzyka

- Mgła starego lasu (`MglaLasu`) nie zna umowy `CelMglyPasa` — zmierzone w Studio 17.11: bez poprawki pierwsza sekunda
  walki miała mgłę pośrednią (Haze 0,91 zamiast 1,3, kolor D1DAD3); moduł oddaje teraz wartość areny zaraz po cudzym
  zapisie (`Atmosphere.Changed`) — w próbie 355 przywróceń w 1,5 s, od pierwszej klatki dokładnie mgła areny.
- Persistent to stałe kilka MB na kliencie i trzy areny rysowane z daleka na wysokiej jakości grafiki (PC).
- Kamery giganta (odjazd 1,8) wypychają ścianę daleko — przy zwykłych parach arena wydaje się przestronna.
- Podglądy (Pillow, Blender) nie pokazują faktur, Neonu ani mgły Roblox; prawdziwy wygląd ocenią zrzuty z części B.

## Część B — Studio (17.11.2026)

- Stoi `Workspace/ArenyWalki` (Wygenerowane): Las 1126, Bagno 1194, Proba 1108 części + znaczniki `Scena`, modele
  Persistent, moduły ArenyWalki / LogikaAren / DaneAren; odtwarzacz z pięcioma podmianami wysłany (`zbuduj.py --skrypty`).
- Walki z każdego źródła w Play (`testy/zrzuty_aren_play.py`): tablica → `proba`, las-pas → `las`, stary las → `las`,
  Bagno → `bagno` (`OstatniaArenaPowod = ok`); z `Wylaczone = true` → `stara` (zapas działa). Mgła areny od startu walki,
  detale 9–19 instancji, po walce mgła i detale posprzątane.
- Czas klatki (Studio na wierzchu, walka ×1): stara arena 16,72 ms śr. / 17,96 p95; plac 16,68 / 17,92; las 16,70 /
  17,88; Bagno 16,69 / 17,87 — bez zmian (ograniczenie 60 kl./s; to PC ze Studio, nie telefon).
- Poprawki po zrzutach (pary „przed” bez przyrostka i „po” z `_po` w `<arena>/klatki/`): trzcina Bagna z wąskich źdźbeł
  z pałkami zamiast płaskich snopów (czytały się jak deski), mgła Bagna zieleńsza (AAB68F / 5B7046, Density 0,44),
  plac polany z ciepłej, jasnej, ubitej ziemi (Sand, BE9363) zamiast szarego Ground, smugi światła mocniejsze (0,8),
  mgła starego lasu (wyżej), pierwszy kadr bez baneru „WALKA!”, plan ogólny z drugiej strony (kamera po odtwarzaczu).
- Stare próby walki na nowej arenie placu: `test_walki_play.py --szybko` 111/111 (po dopasowaniu próby 6: intruz stoi
  w pudle sceny, w której toczy się walka — przy arenie biomu, jako Model Persistent, bo inaczej nie dochodzi do
  klienta), `test_poprawek_play.py` 27/27. Kontrola `sprawdz.py` po poprawkach: zero naruszeń, horyzont ≥ 2°, budżet.
- Do sprawdzenia dalej: telefon (czas klatki i pamięć z trzema arenami Persistent), walka gracza bez trybu testowego
  bohatera w Bagnie (próby szły z `TestBohater`), dźwięk otoczenia areny (brak — tylko nastrój wizualny).

## Dżungla — część A (17/18.11.2026, bez Studio)

**Dziedziniec Zarośniętej Świątyni.** Walka toczy się na kamiennym dziedzińcu przed schodkową świątynią, którą
dżungla odebrała ludziom: świątynia stoi na osi tła między walczącymi, po bokach strzegą jej posągi z jarzącymi się
oczami, z prawej spada wodospad. Wokół wilgotna zielona mgła, olbrzymie liście, świecące kwiaty i sklepienie koron,
a w walce opadają płatki i krążą świetliki.

- **Plan** (`plan.py`, wpis `dzungla`): model `Dzungla` w (−3000, 0, 3400), źródło `DzunglaPasGra`, biom `dzungla`.
  Plac w stylu „kamien” (płyty z fugami, złoty znak w środku, plamy mchu), obręcz z kamieni z przerwą na osi tła.
  Kulisy ±X: posągi strażników (r 30), kępy liści-parasoli i świecące kwiaty. Tło: świątynia (r 96, k 1,2) z dwoma
  posągami przy schodach, wodospad pod 318°, stojące kolumny, ściana z drzew-olbrzymów, figowców, palm i kęp liści
  z wolnym łukiem 252–288°, żeby nic nie zasłaniało świątyni. Od widowni: ruina bramy dziedzińca na osi (r 102), kępy
  liści, krzewy z czerwonymi kwiatami. Korony nad placem na wys. 34–44.
- **Rośliny i paleta mapy** (18.11): rośliny areny to rośliny mapy Dżungli — `lisc_parasol`, `kepa_parasoli`,
  `drzewo_dzungli`, `figowiec`, `palma` (prosta), `krzew_dzungli`, `swiecacy_kwiat` (w `rekwizyty.kepa_swiecacych`)
  z `swiat/dzungla_pas/rosliny.py`, tylko import; paleta areny ma `kontekst.KOLORY_DZUNGLI` (klucze `dz_`). Kolory
  areny zgadzają się z mapą: runo 2E7D3A / 3F9A45 (grunt areny), korony 236E33 / 2E8A3E / 5CAC3F, droga B07A44,
  turkus 2EC4B6, kamień ruin 8E9A82, świecące kwiaty FF5FA2 / FFD84A, kwiaty krzewów E5392B, mgła 8FC79A.
- **Własne rodziny areny** (`rekwizyty.py` + `generuj.RODZINY`): `posag_dzungli`, `swiatynia`, `wodospad`,
  `kolumna_zlamana` / `kolumna_stojaca`, `brama_ruin`, `kepa_swiecacych` (`kwiat_swiecacy` i `drzewo_dzungli`
  z pierwszej wersji zostały w pliku, plan ich nie używa).
- **Kamery z prawdziwych wymiarów** (`swiat/test_walki2/dane`, 18.11): Zwijogon 3,5 × dł. 5,6, Gębokwiat 5,1,
  Kokosowy Siłacz 7,1, Pancernik Ruin 4,4 × dł. 7,7, Wąż Stu Lian 17,3 × 11,0 w zwoju. Własny profil
  `dzungla/profil_kamer.json` — 3 klasy × 5 potworów Dżungli + lustro: 74 400 położeń, kamery do r 94,8 i wys. 27,1
  (wyznacza je Wąż; mały Pancernik i reszta mieszczą się w kadrach zwykłych par, r 44–52). Strażnik Topieli, dodany
  w nocy jako zapas, wypadł — pas `DzunglaPasGra` wystawia tylko potwory Dżungli. Szacunkowe wymiary w
  `kamery.ZAPASOWI` są już tylko zapasem na wypadek braku danych (profil: „szacunkowi” puste).
- **Tablica prototypu na arenie Dżungli** (`BiomAreny = "dzungla"`) nie jest objęta kontrolą: kamery leśnego trolla
  i wilka wychodzą poza wolną przestrzeń Dżungli (troll do 39 studów, wilk do 3,7). Próby Play idą więc tylko
  z prawdziwymi potworami pasa.
- **Kontrola** (`sprawdz.py`): 1198 / 1200 części, 0 naruszeń wolnej przestrzeni, horyzont domknięty do ≥ 2° z 27 kamer,
  tło za postaciami L* 50–57 (spokojny, średni walor; las 54–56, Bagno 48–50). Trzy przyjęte areny bez zmian (pliki
  `czesci.json` / `znaczniki.json` identyczne, wspólny profil z tymi samymi wartościami — zmienił się tylko odcisk).
- **Podglądy** (Blender, bez okna, `-t 2`, najniższy priorytet): `dzungla/podglad/` — `szeroki_przod`, `szeroki_tyl`,
  `objazd_1..4`, `gora`, `pocztowka`.
- **Poprawki po obejrzeniu podglądów:** świątynia zasłonięta liśćmi i drzewami → wolny łuk 252–288° w warstwach,
  świątynia bliżej (r 96) i większa (k 1,2) na osi między walczącymi; mgła zbyt gęsta (świątynia ginęła) → Density 0,34,
  Haze 1,5; korony za nisko dla kamer giganta (1262 części, ponad budżet) → korony 34–44 i mniej drzew w drugim rzędzie;
  od widowni tylko pnie w mgle (dwie samotne kolumny ginęły) → ruina bramy na osi; rośliny mapy (1255 części) →
  mniej drzew w pierwszym rzędzie (14 + 4 figowce), 5 palm, 20 koron nad placem, mniej kęp kwiatów.

**Do uzgodnienia z mapą Dżungli** (zostało): mostów z lian (PLAN_BIOMOW) arena nie ma; paproć drzewiasta
jest w `RODZINY`, ale plan jej nie stawia (budżet). Mgła Dżungli idzie kodem `MglaPasa` z umową `CelMglyPasa` (bez zmian).

**Źródło walki:** `DzunglaPasGra` jest w `SerwerWalki2.ZRODLA` i w `plan.ZRODLA` (`DaneAren`) → arena `dzungla`.
Kod odtwarzacza (`OdtwarzaczWalki2.luau`) i modułu aren bez zmian — arena to dane.

**Część B — wynik (18.11.2026, 01:58–02:06):** `zbuduj.py --tylko dzungla` postawił `ArenyWalki/Dzungla` (1198 części,
Persistent, Wygenerowane) i wysłał moduły; Las, Bagno i Proba nietknięte. Walki z prawdziwymi potworami pasa
`DzunglaPasGra` (tryb `TestBohater`, bramy lasu i Bagna otwarte na starcie próby): Kokosowy Siłacz, Pancernik Ruin,
Zwijogon, Wąż Stu Lian i Gębokwiat — wszystkie `OstatniaArena = dzungla`, `OstatniaArenaPowod = ok`, mgła areny od
pierwszej klatki (0,34 / 0,16 / 1,5 / 8FC79A), 27 detali, po walce mgła mapy i detale posprzątane. Przy Wężu
i Gębokwiacie ktoś inny pisał do `Atmosphere` w czasie walki — moduł oddał wartość areny 54 i 24 razy (osłona
`Atmosphere.Changed` z części B lasu), więc obraz się nie zmienił. Zrzuty każdego ujęcia: `dzungla/klatki/`
(73 kadry), wyniki: `dzungla/klatki_wyniki.json`. Za postaciami świątynia, wodospad, posągi i ściana dżungli, bez
pustego nieba nisko i bez krawędzi świata; Wąż mieści się w planie ogólnym i zbliżeniu, mały Pancernik jest duży
i czytelny, Gębokwiat odcina się od kamienia. Czas klatki (walka ×1, Studio na wierzchu): stara arena 16,68 / 18,00 ms
(śr. / p95), plac 16,68 / 17,99, las 16,67 / 18,04, Bagno 16,69 / 18,08, Dżungla 16,70 / 17,96 — bez różnic (60 kl./s).

**Część B (Studio, po wdrożeniu pasa Dżungli):**
1. `python -B swiat/areny_walki/zbuduj.py --sucho`, potem `--tylko dzungla` (stawia `ArenyWalki/Dzungla` i wysyła moduły
   z nowym `DaneAren`; inne areny nietknięte), ok. 3 min.
2. `python -B swiat/areny_walki/testy/zrzuty_aren_play.py --tylko dzungla_kokos,dzungla_pancernik,dzungla_zwijogon,dzungla_waz,dzungla_gebokwiat`
   — walki z prawdziwymi potworami pasa (tryb `TestBohater`), zrzuty każdego ujęcia do `dzungla/klatki/`, ok. 10 min.
3. `... zrzuty_aren_play.py --bez-walk --klatka` — czas klatki w walce ×1 (stara arena, plac, las, Bagno, Dżungla),
   ok. 4 min.
4. Stare próby: `python -B swiat/test_walki2/testy/test_walki_play.py --szybko`, `test_poprawek_play.py`, ok. 10 min.

## Pustynia — część A (17.12.2026)

**Dziedziniec Słonecznego Zegara.** Walka toczy się na placu z jasnego piaskowca z mozaiką tarczy zegara słonecznego
przed Pastelową Piramidą. Jasny trakt prowadzi wzrok od placu między obeliskami z kryształami i aleją kotów-sfinksów do
schodów piramidy na osi tła; po bokach walczących stoją obeliski, posągi kotów, palmy i kaktusy oazy, od widowni Wielka
Klepsydra i namioty w paski. W walce unosi się kurz, przy obeliskach skrzą się złote iskry, krążą turkusowe ogniki.

- **Plan** (`plan.py`, wpis `pustynia`): model `Pustynia` w (−3000, 0, 4200), źródła `PustyniaPasGra` i `PustyniaWalka`,
  biom `pustynia`, ziarno 5711. Plac w nowym stylu `zegar` (`generuj.Budowa.plac`): krem na obrzeżu, pierścień lila,
  pole z jasnego piaskowca (F8D79C) z 12 znakami godzin, turkusowy pierścień, środek w jasnej lila ze złotym słońcem
  i 8 promieniami — pięć poziomów co 0,02, wierzch 0,118. Obręcz `piaskowiec_obreczy` z przerwą na osi tła (trakt).
- **Rodziny mapy Pustyni (tylko import):** `palma_pustyni`, `kaktus_kolumnowy`, `kaktus_kulka`, `opuncja`,
  `krzaczek_pustyni`, `kwiatki_pustyni`, `kamyki_pustyni`, `glaz_pustyni`, `krysztal_pustyni`, `wydma_beza`, `skala_tort`,
  `kolumna_pustyni` / `kolumna_lezaca`, `dzban`, `namiot_pustyni` (`swiat/pustynia_pas/rosliny.py`, `miejsca.py`).
  Opakowania w `rekwizyty.py`: `piramida_areny` (struktury.piramida_candy, najniższy stopień w `pustynia_lila_cien`),
  `posag_sfinksa` (miejsca.posag_kota frontem ku placowi, kolor kamienia), `obelisk_pustyni`, `skala_pustyni` (mesa-tort
  i skały A–E z `struktury.py`). Własne: `klepsydra_areny` (Wielka Klepsydra w wersji tła), `piaskowiec_obreczy`,
  dalekie `mesa_daleka` i `piramida_daleka`, punkt `trakt` (płaski pas gruntu w `generuj.Budowa.trakt`).
- **Tło za walczącymi:** piramida z najniższym stopniem w lila w cieniu, aleja kotów w lila, skały w łukach tła tylko
  w koralu i lila (bez ochry w tonie potworów). Cała paleta Candy Pustyni ma L* 70–96, a potwory 43–58 — tło jest więc
  jaśniejsze od potworów (ciemne na jasnym), nie ciemniejsze jak w lesie i Bagnie; `sprawdz.py` daje tło L* 82–84 i
  uwagę „jasne 25–37 %” (próg 12 % ustawiony dla zielonych aren; jasne to głównie posadzka pod stopami).
- **Kamery:** potwory Pustyni nie mają danych w `swiat/test_walki2/dane`, więc ich wymiary z rigów (wysokość, szerokość,
  głębokość, przód, obwiednia leżenia) stoją w `kamery.ZAPASOWI` i są oznaczone `kamery.Z_RIGOW` (profil nie nazywa ich
  „szacunkowymi”). Własny `pustynia/profil_kamer.json`: 74 400 położeń, kamery do r 77,1 i wys. 21,2 (wyznacza je
  Strażnik Klepsydry, 13,1 wys.). Zmiana `kamery.py` zmieniła odcisk dwóch pozostałych profili — przeliczone, tablice
  identyczne jak w repo.
- **Horyzont:** bez drzew i koron najwyższe kamery Strażnika widziały niebo nad wałem 24 → wał Pustyni ma 34 wys.
- **Kontrola:** 1187 / 1200 części, 0 naruszeń wolnej przestrzeni, horyzont domknięty do ≥ 2° z 27 kamer.
  Las, Bagno, plac i Dżungla bez zmian (pliki `czesci.json` / `znaczniki.json` nietknięte).
- **Podglądy** (Blender): `pustynia/podglad/` — `szeroki_przod`, `szeroki_tyl`, `objazd_1..4`, `gora`, `pocztowka`.
- **Poprawki po obejrzeniu podglądów:** cały środek zegara turkusowy (za dużo turkusu) → turkusowy pierścień i środek
  w jasnej lila; kremowe pole i środek świeciły za postaciami (L* 96) → pole z jasnego piaskowca, środek lila; wał
  24 → 34 (horyzont); skały za walczącymi bez ochry.

## Góry — część A (21.12.2026)

**Hala pod Krzywym Rogiem** — propozycja do oceny Pawła. Walka toczy się na górskiej hali: krąg z płyt łupka
w murawie, w środku kremowy krąg z czerwoną gwiazdą (motyw chorągiewek mapy). Szlak prowadzi wzrok od placu między
menhirami z runami do dzwonnicy hali na osi tła, a nad nią stoi Krzywy Róg. Po bokach walczących świerki, kosówka,
wrzos, kopczyki, owce i bele siana; od widowni szałas pasterski. Za ścianą turni dalekie turnie w śniegu i zielone
wzgórza w chłodnej mgiełce. W walce pyłki przy menhirach, lodowe ogniki i ptaki.

- **Plan** (`plan.py`, wpis `gory`): model `Gory` w (−3000, 0, 5000), źródła `GoryPasGra` i `GoryWalka`, biom `gory`,
  ziarno 6511. Plac w nowym stylu `hala` (`generuj.Budowa.plac`): murawa, 18 płyt łupka w kręgu, krąg kremowy r 4,4,
  8 ramion czerwonej gwiazdy, kremowy środek, kępki trawy. Obręcz `kamien_obreczy` (r 23,7, 20 kamieni, przerwa 262–278
  na szlak).
- **Rodziny mapy Gór (tylko import, `swiat/gory_pas/bryly.py`, ta sama klasa `Scena`):** opakowania w `rekwizyty.py` —
  `glaz_gor`, `wrzos_gor`, `kosowka_gor`, `kopczyk_gor`, `bela_siana_gor`, `owca_gor`, `slup_dzwonka_gor`, `swierk_gor`
  (3 piętra, 14 wys.), `menhir_gor` (runa, śnieg, mech), `turnia_gor`, `szalas_gor`. Własne: `dzwonnica_hali` (kopiec
  głazów, dwa słupy, belka, daszek ze śniegiem, dzwon z sercem, dwie linki chorągiewek), `krzywy_rog` (turnia 46×34×52
  z dwoma ramionami), daleka `turnia_daleka`. Paleta mapy Gór (`gory_pas.kontekst.PALETA`) dołączona do palety aren bez
  kolizji kluczy; nowe kolory aren: `gory_sylweta_1..3`, `gory_sylweta_snieg`, `arena_mgla_gory`, `arena_wzgorze_gory`.
- **Kamery:** wymiary sześciu potworów Gór z `swiat/postacie/wynik/gory_potwory/siatki.json` w `kamery.ZAPASOWI`
  (bez `Z_RIGOW` — obwiednie leżenia są szacunkowe, profil to mówi). `gory/profil_kamer.json`: 83 700 położeń, kamery
  do r 89,7 i wys. 25,9 (wyznacza Kamienny Pasterz, 16,1 wys.). Odcisk pozostałych profili przeliczony (1 wiersz).
- **Kontrola:** 1136 / 1200 części (pierwsze 1377 — przerzedzone sylwety: dwa pierścienie zamiast trzech), 0 naruszeń
  wolnej przestrzeni, horyzont domknięty do ≥ 2° z 27 kamer, tło L* 76–78, uwaga „jasne 15–19 %” przy kamerach świstaka,
  orła i Pasterza. `testy/test_aren.py` 15/15 (test źródeł zaktualizowany: Góry to już znana arena; lista `ZRODLA`
  w `SerwerWalki2` od 21.12 w dwóch wierszach z `PustyniaPasGra`).
- **Podglądy** (Blender): `gory/podglad/` — 8 ujęć i `plansza.jpg` (para wojownik ↔ Yeti Szronobrody).
- **Poprawki po obejrzeniu:** czerwona gwiazda dominowała plac → mniejsza, mniejszy krąg kremowy; lila kępki i plamy
  śniegu wyglądały jak kałuże → kolory murawy.
- **Uwaga do prób walk:** `swiat/gory_potwory/do_gry/WalkaKlient.client.luau` (pierwsza sesja) ustawia na `GoryWalka`
  `BiomAreny = "Gory_"..id` i dopisuje w locie arenę-zagrodę potwora na szkicu pasa; atrybut ma pierwszeństwo, więc
  póki tak jest, próbne walki idą w zagrodzie, nie na Hali — do zmiany w tamtym pakiecie (`BiomAreny = "gory"`).
- **Studio (21.12):** zbudowana (`zbuduj.py --tylko gory`). Film walki z Play: `swiat/areny_walki/gory/klatki/walka_yeti_wojownik.mp4` — na czas nagrania klient trzymał `BiomAreny = "gory"` na `GoryWalka` (wynik „gory / ok”).
