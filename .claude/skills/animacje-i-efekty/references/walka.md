# Efekty walki: zamach, pocisk, trafienie, zatrzymanie klatki, kamera

Zebrane 22.12.2026 przy pilocie trzech umiejętności (Mighty Slash, Poison Arrow, Fireball). Źródła: [zrodla.md](zrodla.md).
Kod: `swiat/test_walki2/zrodla/ScenkiWalki.luau` (duże efekty), `Choreografie.luau` (dane), `OdtwarzaczWalki2.luau` (czas, kamera).

## Jedna umiejętność = jedna scenka z trzema fazami
| Faza | Co się dzieje | Wielkość |
|---|---|---|
| `start` | kształty lecą **do środka**, na ostrze, grot albo kostur; coraz gęściej | mała |
| `wypuszczenie` | kształty lecą **na zewnątrz**: 2 pierścienie, krótki obłok (pociski) | średnia, zawsze mniejsza niż trafienie |
| `trafienie` | jasny rdzeń → duży kształt → drobiazgi → ślad na ziemi | największa |

- Każda umiejętność ma **jeden kształt, który pamięta gracz** (wielki sierp, bańka-czaszka, wieniec ognia). Reszta go wspiera.
- Drugorzędne rzeczy (odłamki, dym, druga fala) ruszają 0,03–0,08 s po uderzeniu. Wszystko naraz zlewa się w plamę.
- Skala idzie od celu (`k.s`), miejsce od **powierzchni** celu (`punktCiosu`). Punkt `Piers` dużego potwora leży na karku.

## Przepisy
- **Zamach.** Smuga za ostrzem (`Trail`) tylko powtarza ruch broni i z boku bywa kreską. Duży zamach to siatka z segmentów w trzech warstwach (ciemny brzeg, kolor, jasny rdzeń), rosnąca przed ostrzem. Płaszczyznę łuku przechyl ku kamerze. Ogon dogania głowę, a całość leci kawałek za cel i cienieje.
- **Pocisk.** Jasna głowa, półprzezroczysty płaszcz, wirujące ogony i ślad, który sam gaśnie. Dwa kontrastowe kolory, żeby nie zginął na tle krainy (zielona strzała na zielonym lesie była niewidoczna: pomógł fiolet).
- **Trafienie.** Komiksowe kłęby to kule, które pęcznieją przez pierwsze 22% życia, a potem **kurczą się do zera**, zamiast robić się przezroczyste. Kolor schodzi po palecie. Kłęby lecą na boki, żeby sylwetka celu szybko się odsłoniła.
- **Ziemia.** Pęknięcia, kałuża albo osmalenie trwają ok. 1 s po ciosie i mówią, że cios miał ciężar.
- **Światło.** Najwyżej jedna lampka, zasięg do ok. 12, jasność do ok. 2, gaśnie w 0,35 s. Zasięg 14 i jasność 3 barwiły całego potwora.

## Palety (od światła do cienia)
- ogień: krem `#FFF6C8` → żółty `#FFD028` → pomarańcz `#FF8A1A` → czerwień `#F0402A` → śliwka `#6B2A52`
- trucizna: `#E6FF7A` → limonka `#8CEB22` → zieleń `#3DB53A` + fiolet `#7A35D8`
- stal: krem `#FFF4D6` → złoto `#FFC02E` → czerwień `#F0442E` → bordo `#9C1F3C`
- Cień nigdy nie jest szary ani czarny, tylko śliwkowy albo fioletowy.

## Materiał robi połowę koloru (sprawdzone na filmach)
- **Neon wybiela.** Jasny kolor na Neon w dziennym świetle gry jest po prostu biały. Na Neon dawaj o ton ciemniejszą barwę: wychodzi płaski, komiksowy kolor. Blade odcienie rób na `SmoothPlastic`.
- **Ile wybiela** (zmierzone na filmach z Play, każda składowa RGB osobno): 20 → 17, 42 → 38, 62 → 68, 98 → 165, 112 → 205, 140 → 226, 154 → 242, od 180 wychodzi 255. Dlatego limonka robi się żółta, pomarańcz `#F0700F` żółty, fiolet `#9A3BD6` różowy, a błękit `#2C9BE0` cyjanowy. Zostają sobą: czerwień `#DE3F17`, zieleń `#3DB422`.
- **Kule na SmoothPlastic wyglądają jak balony**, bo mają połysk. Dobre dla baniek i śniegu, złe dla ognia.
- **Ciemna czerwień wygląda jak krew.** Dym po ogniu ma być śliwkowy, krwawienie malinowe.
- **Pierścień z ukośną kreską to znak zakazu.** Przy cięciu nie dawaj pierścienia przodem do kamery.

## Statusy na postaci (Burn, Poison, Stun…)
- Status to jeden przedmiot, który tłumaczy efekt: płomyki, bańki, krążące kurczaczki, płatki szronu, krople, pęknięta tarcza, głazy, kopuła, celownik.
- Trzy chwile: **nałożenie** (duży puls od razu, żeby gracz zauważył), **trwanie** (spokojnie, do ok. 20 brył), **tyknięcie** (puls razem z liczbą obrażeń).
- Wokół tułowia zostaw miejsce na twarz. Kurczaczki i korony ustawiaj od wysokości **głowy** (`nadGlowa()`), nie od wysokości modelu.
- Ruch licz od czasu (`d`), nie od klatki, inaczej przy 30 klatkach wszystko zwalnia.

## Umiejętność z budowy potwora
Paweł (22.12.2026): każdy przeciwnik ma mieć unikatowe umiejętności do swojej budowy. Silnik pożycza id, ale na ekranie nic nie może się powtórzyć.
1. **Obejrzyj model** i wypisz, czym się wyróżnia: wole żaby, komin, paszcza, język, pokrywy skrzydeł, klepsydra.
2. **Wybierz jeden przedmiot na scenkę** i pokaż go wielkiego: paszcza z kłody nad celem, stempel ze słojami. Zmiana samego koloru to za mało, gracz widzi wtedy tę samą umiejętność.
3. **Dopasuj do klipu.** Skok żaby to plask, uderzenie kijem to wypuszczenie duszków. Obejrzyj klip, zanim wymyślisz scenkę.
4. **Zostaw cel widoczny:** szczęki stoją nad głową i przy ziemi, a między zębami widać kota. Strugi rosną szeroko i nisko, nie przed twarzą.
5. **Nadaj nazwę** (najwyżej dwa słowa, śmieszna i konkretna: Belly Flop, House Drop), dopisz angielską w `InterfejsWalki2` i ikonę w `CandyWalki`. Przy przebudowie według arkusza zostaw nazwę i ikonę, które już są.
6. Pomocniki w `ScenkiWalki.luau`: `ruch` (własna animacja brył), `rzuty` (lecące przedmioty), `wyrasta` (z ziemi w kręgu), `korona` (chlust), `babelki`, `cien`.

## Efekt z arkusza (Acid Splash, 22.12.2026)
Każda umiejętność ma arkusz w `assets/refs/vfx_umiejetnosci/` (D-326; znaczenie ośmiu elementów: `CZYTAJ.md` w tym folderze). Nowy efekt to jeden nowy plik `Scenka<Nazwa>.luau` z własnymi wpisami `WPISY`; kolejność pracy, klocki i polecenia: `swiat/test_walki2/README.md`, „Nowy efekt umiejętności = jeden plik”. Wzory: potwór `ScenkaTroll.luau`, `ScenkaRopucha.luau`, `ScenkaTopiel.luau`, gracz `ScenkaWojownik.luau`, `ScenkaZwiadowca.luau`.

**Składaj z klocków, nie z kodu.** Opisz każdy element arkusza jako `K.przedmiot` (lista brył), porównaj go z arkuszem w `podglad_przedmiotow.py`, a ruch daj gotowymi funkcjami: `K.spada`, `K.krag`, `K.pokaz`, `K.rozrzut`, `K.stan`. Tak powstały Trunk Slam i Root Grip.

1. **Rozpisz arkusz na części** i przypisz każdą do fazy: `start`, `trafienie`, status, unik. Potem ustal, co robi klip, a co bryły.
2. **Daj zamachowi czas.** Zamach krótszy niż ok. 0,5 s ginie. W stylu `w_klipie` służy do tego `lot.zamach`: trafienie wypada później, tura trwa tyle samo.
3. **Tor pocisku popraw w klipie, nie w scence.** Podnoszenie gluta w scence rozjechało go z kością. Koniec toru to pierś celu, nie ziemia.
4. **Kość pocisku wraca pod ziemią.** Wracając górą, bańka modelu miga w pół drogi do celu.
5. **Ogon wyginaj po torze**, a kierunek licz z dłuższego odcinka. Liczony z jednej klatki drga i wygląda jak gąsienica.
6. **Tarcza i zygzak z ukośnych listew.** Z prostych klocków wychodzą schodki.
7. **Unik to osobny obrazek:** mały chlust obok celu, bez korony i bez statusu.
8. Duża scenka jednego potwora idzie do osobnego pliku (`ScenkaSlime.luau`), wtedy dwie sesje nie edytują tego samego.

Dopisane przy Thorn Maul (Wilk, `ScenkaWilk.luau`):
9. **Kanciaste kształty bez siatek:** kolec to `CornerWedge`, romb to dwa kliny, pnącze to dwa skręcone pędy z bloków obróconych o 45°. Jagody rób z kul, bo dwa skręcone sześciany wyglądają jak kolczasta gwiazdka.
10. **Dwa ciosy w jednej umiejętności:** pierwszy zestaw śladów musi zniknąć przed drugim. Inaczej zlewają się w plamę i przekraczają limit brył.
11. **Skok trzymaj nisko.** Wysoki chowa się pod paskami życia. Najwyższy punkt efektu ok. 3 studów nad ziemią.
12. **Przy krytyku nie powiększaj śladów na celu.** Scena zwalnia, więc duży efekt długo zasłania postać.
13. **Nowy klip = trzy moduły do wdrożenia:** `TabelaAktorow` (chwile i długości) i oba w `DaneAktorow`. Bez pierwszego klip gra w starym tempie.
14. **Najpierw podgląd w Blenderze, potem Play.** Klatki z klipu i brył scenki obok siebie pokazują błędy kształtu bez czekania w kolejce do Play.

Dopisane przy Spore Cloud (Muchomornik, `ScenkaMuchomor.luau`):
15. **Efekt nad głową** zmieści się pod paskami życia do ok. 6,2 studa nad ziemią. Miejsce robi `zamach` we wpisie `Choreografie`, najwyżej ok. 4,4: przy większym kamera się cofa i kot maleje.
16. **Wysokość celu licz od części `Head`** (jej środek jest na 2,5 studa, uszy na 4,0). `wpis.wysokosc` Maga obejmuje kostur.
17. **Status widoczny w zbliżeniu:** kadr sięga do ok. 3,2 studa, a wolne miejsce jest między panelem życia a znakiem VS. Ozdoba ma wyrastać z tyłu głowy, nie z czubka uszu.
18. **Barwy o ton cieplejsze niż na arkuszu.** Światło areny zjada czerwień: fiolet robi się granatowy, a limonkowy neon żółty. Fiolet przesuń ku różowi, neon limonki przyciemnij. Zmierzone na ramie lustra Maga: `#63308F` wychodzi na ekranie granatowe (`#2F128D`), śliwkę z arkusza daje dopiero `#94608E`.
19. **Fala i dym z elipsoid zachodzących na siebie** (co najmniej na połowę szerokości). Kule obok siebie wyglądają jak gąsienica albo baloniki. Tylne obłoki niech doganiają przednie.
20. **Plama na ziemi co najmniej 0,1 studa nad gruntem**, bo krąg areny wystaje i ją zasłania.
21. **Kropki dawaj na stronę ku widzowi** jako płaskie soczewki na powierzchni. Dwie kropki obok siebie wyglądają jak oczy.
22. **Za dużo brył naraz?** Rozłóż pojawianie w czasie (`po`), zamiast usuwać elementy.
23. **Po zmianie klipu puść `test_przenikania.py`.** Laska wchodziła w głowę, gdy ramię obracało się ponad ok. 90°.

Dopisane przy umiejętnościach Wojownika (`ScenkaWojownik.luau`):
24. **Jeden wielki przedmiot na umiejętność** (sierp, kowadło, łapy, tarcza, miecz, młot) i **ślad tego samego kształtu na ziemi** (odcisk kowadła, tarczy, młota). Po śladzie widać, co się stało, nawet gdy ktoś mrugnął.
25. **Wielki przedmiot stawiaj przed wrogiem albo opuszczaj na jego pierś.** W środku trolla nie widać nic, a nad jego głową są paski życia.
26. **Stan u wysokiego wroga noś na piersi** (`K.naGlowieAlboPiersi`). Nad głową chowa się pod znakiem VS.
27. **Cios specjalny ma najmniejszą wielkość 1**, także przy małym Slime'ie.
28. **Rzecz na ciele mierz do tułowia kota** (1,3 × 0,85 × 0,95 studa). Zbroja „na oko” wyszła dwa razy za duża i zasłoniła całą postać. Kamerę ustaw od przodu (`odPrzodu = 50`), bo z boku pierś zasłania broń.
29. **Przy krytyku** zgaś łuk za bronią od razu, wieniec pomiń, a ślad na ziemi pokaż ok. 0,4 s później.
30. **Osłona, która przyjmuje cios, ma na niego odpowiedzieć** (`trafiony`): głaz i łuki światła odbite w stronę, z której cios przyszedł.
31. **Kolory sprawdź w Play, nie tylko w podglądzie.** W słońcu areny jasny kamień robi się biały, niebieski jaśnieje, a żółte złoto bez poświaty robi się oliwkowe. Kamień i błękit bierz ciemniejsze niż na arkuszu, złoto cieplejsze (`#FF9F26`).
32. **Duża skała to kilka przekręconych klocków w trzech odcieniach.** Równa płyta wygląda z boku jak deska.

Dopisane przy Bagnie (`ScenkaRechotek`, `ScenkaBulgotnik`, `ScenkaKlodoklap`, `ScenkaRopucha`, `ScenkaTopiel`):
33. **Opowiedz mały żart już w zbieraniu.** Kot patrzy na bossa, a za jego plecami rośnie fala błota. Widz widzi więcej niż kot i czeka na uderzenie.
34. **Zostaw na kocie coś śmiesznego na ok. sekundę** (liść lilii, dach chatki, kleks). Pamięta się to lepiej niż kolejny wybuch.
35. **Woda, błoto i dym tylko z zachodzących na siebie elips.** Z klocków wychodzi brama albo skrzynka. Kurz: duża ciemniejsza kula i mała jaśniejsza z boku.
36. **Dwa wieńce w tym samym kolorze naraz robią stertę.** Najpierw jeden, potem drugi.
37. **Wieniec, który znika, zmniejszaj po kawałku w miejscu** (`maska`). Zmniejszany w całości zbiega się z powrotem do kota.
38. **Źródło czaru postaw tam, gdzie je widać.** Komin i latarnia nad wysokim potworem chowały się pod paskiem życia, więc stoją przed nim albo nad jego głową.
39. **Rzecz, która się otwiera, daj na zawiasach** (ściany chatki, szczęki z kłody). Kot zostaje widoczny w środku.
40. **Stan przy plecach** (`plecy` w `K.stan`), gdy na głowie schowałby się pod paskiem życia.

Dopisane przy Zwiadowcy (`ScenkaZwiadowca`):
41. **Mierz do ciała wroga, nie do jego szerokości** (`K.cialo`). Troll z maczugą ma 7 studów, a sam tułów 3: pułapka na 7 studów zakrywa pół areny.
42. **Rzecz, która trzyma wroga (pułapka, sieć), jedzie razem z nim.** Cios go odpycha, a pusta sieć obok wygląda jak błąd.
43. **Lina i siatka z walców, nie z klocków.** Z klocków wychodzi drewniany namiot. Grubość liny licz na miarę wroga, nie skaluj całej sieci.
44. **Przedmioty wokół wroga ustaw przed jego brzuchem** (`K.cialo(D) * 0.9 + 0.5` ku widzowi). Bliżej chowają się w środku ciała.
45. **Zostaw lukę z przodu.** Las strzał i klatka cięć muszą odsłaniać twarz wroga.
46. **Płaskie rzeczy (pióra, wstążki) obracaj płasko do kamery,** a krąg na niebie pochyl o ok. 20° ku widzowi. Z boku widać tylko kreskę.
47. **Kilka biegnących postaci wypuszczaj po kolei.** Trzy koty naraz zlewają się w jedną plamę.

Dopisane przy Dżungli (`ScenkaZwijogon`, `ScenkaGebokwiat`, `ScenkaKokosowy`, `ScenkaPancernik`, `ScenkaWaz`):
48. **Liść to `K.romb` i jedna ciemniejsza elipsa pod spodem.** Dwa kliny dają trójkąt, nie liść. Płatek to klocek z `K.zab` na końcu.
49. **Kieł to klocek i jeden klin** ze skosem na zewnątrz, wtedy czubek zagina się do środka. Z elips wychodzi rogalik.
50. **Owijanie kota: szpary między zwojami.** Gęsta sprężyna wygląda jak prezent i zakrywa kota.
51. **Dodatek z przodu (zamek, błysk) najwyżej na ćwierć szerokości głównego przedmiotu.** Większy zasłania to, co miało być gwiazdą.
52. **Kropla to kula i dwie coraz węższe elipsy albo grupka kul.** Kula na słupku wygląda dwuznacznie, a gra jest dla dzieci. Obejrzyj sylwetkę każdego przedmiotu osobno.
53. **Olbrzym: `dojazd` ok. 0,55–0,6.** Bez niego kot ma na ekranie kilkanaście pikseli i efektu nie widać.
54. **Potwór zmienia kolor:** kilka błysków `K.blysk` po kolei w różnych barwach.
55. **Spirala tylko z `K.spirala`,** bo klocki muszą stać w równych odstępach.
56. **Kurz (`K.kurz`) tylko przy nogach w szerokim kadrze.** Przy kamerze blisko (umiejętność na siebie) kłęby wyglądają jak kule albo jajka, więc zamiast nich daj odłamki z arkusza. Kłęby ruszają z obręczy; jej promień to ostatni argument.

Dopisane przy Magu (`ScenkaMag`):
57. **Wielki przedmiot i wróg naraz:** ciemne tło postaw za wrogiem i zrób je większe od niego, świecący pierścień puść wokół niego, a taflę przed nim daj półprzezroczystą. Za wysokim potworem mały przedmiot znika.
58. **Cios kończący (`k.konczy`):** po 0,38 s kamera podjeżdża do pokonanego. Wszystko, co duże na środku, ma się skończyć wcześniej.
59. **Gwiazdka to pięć elipsoid na liniach między czubkami.** Pięć elipsoid od środka daje kwiatek.
60. **Skorupa ślimaka:** każdy następny krążek dotyka poprzedniego w innym miejscu, u dołu wystaje wylot. Krążki współśrodkowe wyglądają jak tarcza strzelnicza.
61. **Twarz z przypadku:** dwie ciemne plamy albo trzy osobne kreski na kuli wyglądają jak buzia. Pęknięcie rób jedną łamaną.
62. **Jasna plama na kuli** to elipsa szersza w głąb (Z), inaczej z boku jej nie widać.
63. **Piorun:** trzy grube odcinki, każdy zaczyna się z boku poprzedniego, na końcu trójkąt; trzy warstwy (ciemny brzeg, barwa, biały środek).
64. **Rzecz trzymaną przy broni pokazuj do `k.czas + 0.05`.** Pocisk rośnie od zera i bez tego przez chwilę nie ma nic.
65. **Fiolet bez świecenia dawaj jako brudny róż.** Światło walki zabiera czerwień i zieleń: `#63308F` wychodzi na ekranie granatowe, a śliwkową barwę z arkusza daje dopiero `#94608E`.

Dopisane przy Pustyni (`ScenkaKlepsydra`, `ScenkaSfinks`):
66. **Umiejętność „na siebie”: `start` kończy się równo z `k.czas`.** Zaraz potem rusza `aura` i klocki obu faz się dodają.
67. **Schodkowy pierścień jest najwyższy w środku.** Najwyższy na zewnątrz wygląda jak skrzynka.
68. **Sypki piasek:** kliny i wąski pas, po nich zsuwają się jaśniejsze smugi, na dole kopczyk. Rząd elipsoid wygląda jak ziarna kawy, a stojące elipsoidy jak słupki.
69. **Słup światła:** trzy belki (biała, żółta, pomarańczowa) liczone co klatkę od broni do celu, po nich suną obręcze. Czoło zetnij jak kryształ, zaokrąglone ma złą sylwetkę.
70. **Złote krążki przy trafieniu wyglądają jak monety.** Dawaj tępe promienie.
71. **Zbroja jako stan:** otwory na ręce płaskie. Wystające walce robią z niej czajnik.
72. **Pas światła krótki i szeroki,** żeby szeroki koniec mieścił się w kadrze. Długi wygląda jak kreska.
73. **Pamiątka na głowie bez stanu:** `K.pokaz` z `ruch`, który śledzi część `Head` celu (wzór: nakrycie faraona w `ScenkaSfinks`).
74. **Szeroki potwór i przedmiot przed jego piersią:** kamera od przodu (`odPrzodu` 45–50).
75. **Barwy na Pustyni:** arena podnosi zieleń o 30–40 (na 255), a niebieski o 20–50. Beż robi się biały, żółte złoto oliwkowe. Odejmij zieleń i niebieski: złoto `#FFA03C`, piaskowiec `#DC8A5C`, piasek `#FF9426`. W nowej krainie najpierw nagraj jedną umiejętność i zmierz barwy z filmu.
76. **`dojazd` przy pocisku wymaga liczby w `zamach`.** Bez niej kamera nie podjeżdża i nic o tym nie mówi. Olbrzym (ponad 8 studów): `zamach = 0.4, dojazd = 0.6`.
77. **Zwój wiatru:** jasna spirala na ciemniejszym krążku. Sama spirala ma dziury, a spirala w barwie krążka wygląda jak klejnot. Luźny haczyk z klocków rozpada się w oku.
78. **Lej albo klatka wokół kota:** cienkie pierścienie z przerwami, a w klatce luka od strony pyszczka. Gęste zasłaniają kota w chwili trafienia.
79. **Zwierzę z kamienia (owca):** futro z kul w trzech odcieniach, śnieg na grzbiecie, ciemny łeb i nogi osobno, żeby galopowały. Sześciany wyglądają jak gruz, a jeden odcień jak kula.
80. **Śnieg zamiast kurzu:** `K.kurz` jest brązowy. W śniegu daj własne bryły z dwóch obróconych klocków.
81. **Duży przedmiot spadający na kota ma go okryć, a nie wisieć nad nim.** Nad uszami kota zaczyna się panel życia. Kamera umie tylko podjechać, nie cofnie się.
82. **Kilka narzędzi naraz:** zatrzymaj je w pierścieniu wokół celu, trzonkami na zewnątrz. W środku robią stertę.
83. **Długi zakrzywiony kształt (rogi, zwój, woń):** jedna gładka ścieżka z elipsoid (`K.sznur`), a barwa zależy od miejsca. Barwy na zmianę wyglądają jak koraliki.
84. **Dwie ciemne plamki obok siebie robią twarz.** Wgniecenia na hełmie dawaj po jednej stronie i prawie równo z powierzchnią, bo wystające wyglądają jak guzy.
85. **Róg barana:** gruby, ciasny zwój z elipsoid (`K.spirala`), czubek bliżej widza, złote obręcze. Cienki i luźny wygląda jak ramię robota.
86. **Rozszerzana bryła (dzwon, klosz):** skośne ścianki od strony widza i opaska, która chowa ich górne rogi. Stos krążków robi schody.
87. **Sople:** krótkie, grube, różnej długości. Długie i równe wyglądają jak nogi stołka.
88. **Fale dźwięku przy bliskiej kamerze:** pierścienie przodem do widza, małe, znikają, zanim dojdą do brzegu kadru.
89. **Dwa ruchy jednego przedmiotu:** drugi `K.ruch` zaczynaj w `K.po`. Uruchomiony od razu nadpisuje pierwszy i przedmiotu nie widać.
90. **Barwy w Górach** przesuwają się tak jak na Pustyni. Sprawdzone w Play: złoto `#FFA03C`, stal `#8A98D4`, lód `#5AA2F0`, czerwień `#C2281C`, drewno `#C06A3A`, liliowy róg `#CBB6D4`. Biel śniegu bez zmian.
91. **Stan ma jeden wygląd w całej grze (D-329).** Nowa umiejętność nie dostaje własnej ozdoby stanu: siódmy element arkusza pomiń. Stany mieszkają w `ScenkaStany.luau`, a symbol jest ten sam co na ikonce przy pasku życia.
92. **Każdy stan ma stałe miejsce na postaci** (nad głową, za głową, plecy, pas, boki, stopy, całe ciało), bo dwa albo trzy bywają naraz.
93. **Głowa potwora to kość `Glowa`** (sam staw szyi, kostka 0,2), a głowa kota to bryła `Head`. Kto szuka tylko `Head`, u wilka trafia w środek grzbietu. Wysokość bierz z tabeli aktorów, miejsce w poziomie z kości.
94. **Kropla:** kula i trójkąt styczny do niej (`K.zab`), w neonie, bo bez cieniowania nie widać łączenia. Elipsoidy jedna na drugiej robią kręgla z obręczami. Płomyk (też neon) może być z trzech elipsoid.
95. **Dwa bloki obrócone o 45° to nie ośmiokąt**, tylko paczka ze wstążką. Kamień rób z `K.heks` i jasnej płytki na wierzchu, kryształ z jasnej i ciemnej połowy ze szpicem `K.zab`.
96. **Ozdoba, która znika, nie może zgasnąć nagle.** Kamera bierze z niej `czubek` i `wiek`, więc przy nagłym końcu kadr skacze. Przy pożegnaniu cofaj `wiek` do zera i dopiero potem usuń bryły (wzór: `stan()` w `ScenkaStany.luau`).
97. **Efekt „słabo wygląda”, choć ma wszystkie elementy arkusza?** Zwykle żaden nie jest główny. Wybierz jeden duży przedmiot z nazwy ciosu (Bell Toll = dzwon), daj mu 0,8 s na scenie i resztę mu podporządkuj. Szybko wirujący przedmiot razem ze smugą wygląda jak połamane koło.
98. **Efekt ma pasować do klipu.** Pasterz wali kosturem w ziemię, więc cios idzie pod ziemią i wychodzi pod kotem. Rzucona druga laska przeczyła temu, co robił.
99. **Złoto obok rudego kota ginie.** Wielki złoty przedmiot odsuń co najmniej 4 study od środka kota, korpus daj z ciemniejszego brązu (`#D8641C`), a czyste złoto zostaw na brzegi.
100. **Grube obręcze i rury rób z walców** ustawionych wzdłuż toru, a znikanie licz samą grubością. Maska zmniejsza też długość klocków i obręcz rozpada się na kreski.

## Nowy potwór w kilka minut
- Kraina z własnymi wybuchami (Pustynia, Góry, później Lodowiec): dopisz scenkę składaną z opisu, `Scenki.nazwa = zloz({ zbiera = …, krag = …, fala = …, obloki = … })`, i wpis w `Choreografie.SCENKI_AKTORA`. `zWybuchem = true` zostawia dotychczasowy wybuch.
- Klienci krain kopiują ogólny wpis umiejętności. Potwór z własnym pociskiem, wybuchem albo aurą **nie dziedziczy** scenki ogólnej, dopóki nie ma wpisu w `SCENKI_AKTORA`.
- Film każdej umiejętności: zestawy `las`, `bagno`, `dzungla`, `pustynia`, `gory`, `zwykle` w `film_umiejetnosci.py`.

## Zatrzymanie klatki
| Cios | Wartości startowe ze źródeł | U nas |
|---|---|---|
| słaby | 0–0,03 s | bez zatrzymania |
| mocny | 0,05–0,08 s | 0,06–0,09 s (`stop` w Choreografie) |
| krytyk | 0,1–0,15 s | już ma zwolnienie, więc bez `stop` |

- Stoją **obie** strony i cały efekt. Dlatego efekty z brył krokuje `fx:krok(d)` w czasie sceny. `ParticleEmitter` i `Trail` biegną w czasie rzeczywistym i nie zatrzymają się.
- Scena oddaje stracony czas zaraz potem (×1,25), więc tura trwa tyle samo.
- Przy tempie ×2–×4 zatrzymanie jest krótsze (czas / tempo).

## Wnioski z serii krain (22.12.2026)
- Pierścień przodem do kamery leży w cieniu: na `SmoothPlastic` wychodzi oliwkowy i brudny. Daj `Neon` w ciemnym bursztynie (`#F08A12`). Pierścień na ziemi może być gładki.
- Promieniste smugi zaczynaj z dala od środka. Tuż przy środku przez jedną klatkę wyglądają jak kolczasta gwiazdka.
- Efekt ma być ciemniejszy albo wyraźnie bardziej nasycony niż tło krainy. Na jasnej Pustyni jasny piasek i płyty w kolorze ciała znikały.
- Skalę licz od większej z postaci. Efekt liczony tylko od małego kota ginął przy Strażnikach, bo kamera stoi wtedy daleko.
- Aktor z własnym pociskiem albo aurą potrzebuje wpisu w `Choreografie.SCENKI_AKTORA`. Bez wpisu nie dostaje scenki ogólnej (celowo).
- Pasywka: krótka scenka `pasywka_<id>` (ok. 0,7 s) na starcie walki, najwyżej trzy po kolei co 0,3 s, żeby skończyły się przed pierwszym ciosem.

## Kamera i błysk
- Drżenie: gładki szum (`math.noise`, ok. 24 na sekundę), nie losowanie co klatkę. Siła maleje w ok. 0,15–0,3 s.
- `GuiService.ReducedMotionEnabled` wyłącza zatrzymanie klatki, drżenie i ruch kamery.
- Błysk celu: `Highlight` na samym trafionym, 0,08–0,12 s, w kolorze efektu. Nie błyskaj całym ekranem i nie powtarzaj błysków szybko po sobie (ryzyko dla osób wrażliwych na światło).

## Budżet na telefon
- Bryły z puli (`wez` / `oddaj`), bez cieni i kolizji. Na szczycie trafienia do ok. 90–100 brył, w pozostałych fazach do ok. 60. Test pilnuje granicy 130.
- `Transparency` między 0 i 1 kosztuje najwięcej, bo warstwy się nakładają. Wolimy pełny kolor i kurczenie.
- Liczby obrażeń i paski życia muszą zostać czytelne: efekt nie wchodzi nad głowę celu dłużej niż na chwilę.

## Jak pracować
```
python -B swiat/test_walki2/testy/podglad_umiejetnosci.py wojownik:muchomornik:5:1:chmura_zarodnikow:wrog --wyj <plik.jpg>   # kadr z gry w ok. 30 s, bez Studia
python -B swiat/test_walki2/testy/test_efektow.py --scenka <nazwa>      # koniec efektu, pula, szczyt brył (bez Studio)
python -B swiat/test_walki2/testy/kolejka_play.py --sesja <nazwa> -- swiat/test_walki2/testy/film_umiejetnosci.py <folder poza repo> <wpisy> --goraco
```
- Kształty i kadr dopracuj w podglądzie. Do Play idź z gotowym efektem, najlepiej z kilkoma naraz, bo kolejka jest wspólna dla wszystkich sesji.
- `--goraco` gra wersję z plików na dysku tylko w tej sesji Play, bez wdrażania do wspólnego miejsca.
- Oglądaj arkusz klatek, nie tylko film: tam widać zasłoniętego potwora i zły kąt sierpa.
- Film „przed” nagraj, zanim cokolwiek wdrożysz.
- Nagraj też rzadkie zdarzenia (`rzadkie`: wskrzeszenie, leczenie, tarcza). Testy liczą bryły, ale nie widzą, że słup światła zasłania kota albo że jasna zieleń ginie na tle lasu.
- Zanim ocenisz film, sprawdź, czy na arkuszu w ogóle jest to zdarzenie (napis REVIVE!, +HP): walka z innym zestawem bohatera toczy się inaczej.
- `PointLight` przy postaci: jasność najwyżej ok. 1. Przy wyższej jakości grafiki 3 wybiela całego kota, a przy niskiej lampki nie widać wcale.

## Zanim powiesz „gotowe”
- [ ] Na arkuszu klatek da się nazwać umiejętność bez podpisu.
- [ ] W chwili trafienia widać sylwetkę celu, a po 0,3 s także jego twarz.
- [ ] Działa unik (efekt mija cel), blok, krytyk i tempo ×4.
- [ ] Czasy tur i obrażenia są te same co przedtem (`test_odtwarzacza.py`).
- [ ] Efekt widać na tle każdej krainy, w której gra.
