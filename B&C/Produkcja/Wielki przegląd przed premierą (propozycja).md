---
status: propozycja
tags: [produkcja, wydanie, optymalizacja, premiera]
źródło: "Karol 25.12.2026, czat: „Przed ostateczną publikacją zrobimy sobie jeszcze jedną wielką grand optymalizację i zobaczymy ostatecznie na grę”; „jutro byśmy wypuścili już ostateczną wersję dla wszystkich graczy z kampanią reklamową w Roblox… Ten przegląd zrobimy zaraz, jak agent Pawła i ty skończycie ostatecznie prace”"
---
# Wielki przegląd przed premierą (propozycja)

> [!info] W skrócie
> Jedna lista od dzisiejszej wersji dla testerów (25.12) do premiery dla wszystkich (26.12, a jeśli zdążymy, już 25.12 ok. 20:00). Kolejność jest od Karola, zakres sprawdzania i godziny proponuje agent.

## Dziś czy jutro
Karol, 25.12 ok. 14:08: „Jak uda nam się z czasem wyrobić to wypuścimy nawet dzisiaj”. Agent się zgadza pod jednym warunkiem: dziś otwieramy samą grę, a linki do twórców i reklama idą jutro. Noc pokaże pierwsze błędy przy małym ruchu.

**Otwieramy dziś ok. 20:00, gdy wszystko jest odhaczone:**
- [ ] Paweł: sprawdzony wiek na koncie właściciela gry i odpowiedź na pytanie o treści
- [ ] Karol: sprawdzony wiek na koncie, którego używa Studio na komputerze Karola (po otwarciu gry Roblox wymaga tego od każdego konta, które wydaje poprawki)
- [x] agent Pawła: goryl z Dżungli, osiem potworów i ich portrety są w Studio i na GitHubie (16:35), prace zamknięte (16:41). Od 17:30 do otwarcia nikt nic nie zmienia w Studio, bo testujemy całość
- [x] agent Karola: przegląd w Studio i duża regresja bez poważnego błędu (25.12, 18:50)
- [x] zgoda na wgranie wersji na premierę, gdy próby przejdą (Karol na czacie, 25.12 ok. 16:50: „tak”); gra zostaje prywatna do kroku Pawła. **Wgrana: v2359, 25.12 o 19:18**
- [ ] Karol i 2–3 testerów: gra obejrzana na telefonie. Od 12:38 nikt do niej nie wszedł, więc dzisiejszej wersji nie widział jeszcze żaden telefon
- [ ] Paweł jest pod telefonem godzinę po otwarciu

Jeśli o 21:00 czegoś brakuje, otwieramy jutro.

> [!note] Stan 25.12 o 21:02: dziś nie otwieramy
> Zapis agenta według granicy 21:00 z tego planu; Karol i Paweł mogą zdecydować inaczej. Wersja na premierę jest wgrana (v2359) i sprawdzona, ale nikt nie obejrzał jej jeszcze na telefonie i brakuje dwóch kroków Pawła (wiek konta, pytanie o treści). Otwarcie przechodzi na **26.12**, w tej samej kolejności: telefon Karola i testerów → kroki Pawła → gra publiczna → wejście z telefonu spoza zespołu → twórcy i zapowiedź ok. 18:00 → reklama po kilku godzinach bez poważnych błędów.

## Kolejność
1. **Dziś:** wersja dla testerów. Bez niej nie zmierzymy gry na prawdziwym telefonie.
2. **Koniec prac:** agent Pawła i agent Karola wypychają to, co skończone. Propozycja agenta: od 15:30 nic nowego w grze, tylko poprawki błędów (było 18:00, zanim pojawiła się szansa na premierę dziś).
   - **Nowe areny Lasu i Dżungli** (D-352, Paweł 25.12: „Podmień od razu”): w Studio od 17:52, przeszły całą drugą część dużej próby, więc idą do wersji na premierę.
3. **Wielki przegląd** (tabela niżej) i poprawki.
4. **Karol ogląda grę** na telefonie i komputerze.
5. **Otwarcie (dziś albo 26.12):** ostateczna publikacja → gra publiczna → wejście z telefonu na koncie spoza zespołu. **26.12:** linki do twórców → po kilku godzinach bez poważnych błędów reklama.

## Otwarcie krok po kroku
| Kto | Co | Gdzie |
|---|---|---|
| agent Karola | wydaje wersję na premierę, bez panelu admina, po „tak” od Karola albo Pawła | `tools/publikacja_bc.py --wydanie`, potem kontrola numeru wersji |
| Paweł | otwiera grę dla wszystkich | [Creator Hub](https://create.roblox.com/dashboard/creations) → CatCraftia → Publish settings → Manage Audience → Manage access → Public, „Friends” wyłączone → Save Changes |
| ktoś spoza zespołu, 16+ ze sprawdzonym wiekiem | wchodzi z telefonu: samouczek, jedna walka, wyjście i powrót | link do gry |
| agent Karola | przez pierwszą godzinę patrzy na wejścia, długość gry, błędy i to, gdzie nowi gracze odpadają | własna telemetria gry, czytana przez Studio |

> [!warning] W dniu otwarcia nikt nie klika File → Publish w Studio
> Miejsce robocze ma panel admina i narzędzia do prób. Takie kliknięcie wysłałoby je do graczy. Pytanie o treści da się zaznaczyć w Creator Hub: Publish settings → Content ratings → „Get a rating”.

## Gdy coś pójdzie źle
- **Poprawka:** nowe wydanie, potem Creator Hub → gra → Configurations → Server management → Restart Servers → „Restart only servers with outdated versions”. Gracze sami przechodzą do nowej wersji. Bez tego stary serwer działa dalej, dopóki ktoś na nim gra.
- **Gra nie działa wcale:** Paweł zmienia ją z powrotem na prywatną, w tym samym miejscu co otwarcie. Może to zrobić tylko konto właściciela.
- **Powrót do starszej wersji to ostateczność.** Configurations → Places → Version History → Restore nadpisuje też stan roboczy w Studio i sam nic nie publikuje.
- **Raporty Roblox** (Monitoring: wydajność i błędy) widzi tylko Paweł, a wykresy pojawiają się dopiero od 100 graczy dziennie. Do tego czasu mamy własną telemetrię.

Źródła: [wymagania wydania](https://create.roblox.com/docs/production/publishing/publish-games-and-places), [aktualizacja i restart serwerów](https://create.roblox.com/docs/projects/update-games), [historia wersji](https://create.roblox.com/docs/projects/version-history), [oceny treści](https://create.roblox.com/docs/production/promotion/content-ratings) (stan na 18.12.2026).

## Co sprawdzam
| Obszar | Co | Stan |
|---|---|---|
| Wejście do gry | czas ładowania, co wczytuje się na ekranie ładowania, ile danych dostaje każdy gracz | **zrobione 25.12:** ekran ładowania 4,2 s zamiast 13,1 s i zamyka się przy 100%, nie przy 46% ([[Ekran ładowania]]); zostaje pomiar na telefonach testerów |
| Płynność i pamięć | klatki na sekundę, pamięć i liczba trójkątów w mieście, krainach i walce; po 24–25.12 doszło dużo nowych modeli | **zmierzone 25.12 na komputerze, z ekranem telefonu w symulatorze:** 60 klatek w mieście, w pięciu krainach i w walce. Najcięższa jest Dżungla (ok. 760 tys. trójkątów, granica ok. 800 tys.). Znaleziona i naprawiona usterka: ekran każdej skończonej walki i tabliczki potworów z opuszczonych krain zostawały w pamięci gracza do końca gry; po poprawce, po pięciu walkach i dwóch objazdach krain, zostaje ok. 100 zbędnych elementów i ta liczba nie rośnie (było ponad 2100 po trzech walkach). Zostaje pomiar na prawdziwym telefonie |
| Pierwsze 10 minut | nowy gracz od wyboru kota do pierwszego peta, na telefonie i komputerze | samouczek 22 na 22 w Studio (25.12); zostaje próba na telefonie |
| Zapis | wyjście i powrót, szybki powrót, drugie urządzenie | wyjście, powrót i awaria zapisu sprawdzone w Studio (25.12); szybki powrót poprawiony: gra czeka na zapis zamiast pokazywać wybór klasy ([[Ekran ładowania]]); zostaje drugie urządzenie |
| Sklep za Robuxy | każdy produkt daje to, co obiecuje; losowania zgodne z zasadami Roblox | **kod przejrzany 25.12:** zakup jest potwierdzany dopiero po zapisie gry, powtórzony paragon nic nie dolicza drugi raz, a przepustki kupione na stronie gry działają od wejścia. Jajko za Robuxy nie ma ukrytej litości, a sklep pyta Roblox o zakaz losowań w kraju gracza. **Próba zakupów w Studio 25.12:** Diamenty, przepustki i boostery dochodzą, a powtórzony paragon nic nie dodaje. Zostaje jeden prawdziwy zakup w opublikowanej grze |
| Sześć krain | walki, Strażnicy, jajka, wykuwanie i sety każdej krainy | **sprawdzone 25.12, 18:50, na nowych arenach:** pięć krain z walkami, Strażnikami, bramami, jajkami i teleportem przechodzi w całości; walki 111 na 111 i 46 na 46, automatyczne 13 na 13, kuźnia 15 na 15. Lodowiec jest jeszcze poza grą. Poprawione dwa napisy: po Strażniku Dżungli i Pustyni gra mówiła „coming soon” o otwartej krainie |
| Oszukiwanie | czy gracz może wysłać serwerowi coś, za co dostanie nagrodę albo zepsuje grę innym | **przejrzane 25.12:** cały kod serwera, który przyjmuje polecenia od gracza. Dziura jedna: wyjście i powrót odnawiały darmowy rzut u Mistrza Gier — poprawione |
| Panel admina | kto go widzi | **sprawdzone 25.12:** dwa konta (właściciel gry i konto z komputera Karola). Zalecenie agenta: wyciąć go z wersji na premierę |
| Błędy | konsola serwera i gracza po całej regresji | **cała duża próba 25.12 (16:35–17:25 i 18:07–18:50):** konsola czysta, poważnego błędu w grze nie ma. Zostaje drobiazg: w jednym ujęciu długiej walki kot częściowo zasłania slime'a |
| Tempo i ceny | czy zmiany od 19.12 (Góry, nowe drzewko, kuźnia, pety, sety) nie rozjechały balansu | **policzone 25.12:** trzy krainy 7,0 h u gracza typowego i 5,2 h u pospiesznego (cel ok. 6 h; 19.12 było 6,9 h i 4,6 h), pięć krain 12,2 h i 8,4 h. W symulacji 30 na 30 graczy każdego stylu kończy grę, cen nie trzeba ruszać. Model nie zna nowego drzewka, więc prawdziwi gracze będą trochę szybsi |
| Pełny serwer | ile kosztuje telefon rysowanie kotów i petów innych graczy w mieście | **od 25.12 najwyżej 10 graczy na serwerze** (Karol, D-351). **Zmierzone 25.12:** dziesięć kotów w strojach i z petami w jednym miejscu to ok. 725 tys. trójkątów i nadal 60 klatek na komputerze. Tańsze rysowanie dalekich kotów nie jest potrzebne |
| Krainy bez graczy | serwer liczy ruch potworów i wysyła go wszystkim także wtedy, gdy w krainie nikogo nie ma | **zmierzone 25.12:** gracz w mieście pobiera 7,7 KB/s, a usypianie pustych krain oszczędza z tego ok. 6 KB/s. To za mały zysk na ryzyko w dniu premiery, więc odłożone na później |
| Gracze na jednym teleporcie | kilka osób przeniesionych w to samo miejsce odpycha się nawzajem | **poprawione 25.12:** gracze przechodzą przez siebie (D-349, propozycja); próba 5 na 5, także z dwoma prawdziwymi graczami |
| Własne potwory | czy gracze zabierają sobie potwory i czy dla wszystkich ich starcza | **zrobione 25.12 (Karol, D-350):** pokonany potwór znika tylko zwycięzcy, a jednego potwora może bić kilku graczy naraz. Wcześniej przy 20 nowych graczach 41% walk zaczynało się po ponad 10 s czekania, teraz żadna. W Studio, we wszystkich pięciu krainach. Próba z dwoma prawdziwymi graczami: 29 punktów na 29. |
| Gra z innymi | czy dwóch graczy na jednym serwerze sobie nie przeszkadza | **sprawdzone 25.12 dwoma prawdziwymi graczami w Studio:** osobny wybór kota i samouczek, widać stroje i pety drugiego gracza, walka jednego nie rusza ekranu ani muzyki drugiego, brama otwiera się tylko temu, kto pokonał Strażnika, a wyjście w środku walki zwalnia potwora |
| Osiem nowych potworów | wygląd Dżungli oraz Logsnapa, Hut Toada i Croakleta (Paweł 25.12); są w Studio od 13:12, więc nie ma ich jeszcze w wersji dla testerów | **są w wersji v2359.** Liczba trójkątów w krainach mieści się w granicy, a próby Bagna i Dżungli z nowymi potworami przeszły (25.12) |

## Do załatwienia przez ludzi dziś
Terminy i wymagania z dokumentacji Roblox, stan na 18.12.2026: [publikowanie gier](https://create.roblox.com/docs/production/publishing/publish-games-and-places), [Ads Manager](https://create.roblox.com/docs/production/promotion/ads-manager), [Kids i Select](https://create.roblox.com/docs/production/publishing/kids-and-select).

- **Sprawdzony wiek i ocena treści (Paweł).** Opis gry na stronie Roblox jest wpisany od 25.12, ok. 16:10 (Karol: „Tak wpisz taki opis”), więc nic już nie blokuje pytania o treści. Konto właściciela musi mieć sprawdzony wiek. Przy publikacji Roblox pyta, czy gra ma treści z ograniczeniem wieku. Po odpowiedzi „No” gra otwiera się dla graczy 16+ ze sprawdzonym wiekiem.
- **Osiem portretów nowych potworów (Paweł).** Zrobione: wgrane i w Studio od 25.12, ok. 16:30. Wejdą z wersją na premierę.
- **Kampania w Ads Managerze.** Roblox stara się sprawdzić reklamę w 24 godziny, a nowo wgrany obrazek w 48. Żeby reklama ruszyła 26.12, trzeba ją zgłosić dziś.
- **Kto może założyć kampanię.** Gra jest na prywatnym koncie Pawła, więc najpewniej tylko Paweł. Niepotwierdzone: Karol może sprawdzić, czy CatCraftia jest na liście po kliknięciu „Create campaign”. Niesprawdzone jest też to, czy grę da się wybrać, zanim będzie publiczna.
- **Obrazki do reklamy.** Są gotowe w formacie 16:9: `assets/makiety/miniatura/miniatura_*_1920.jpg`. Miniatury, które są już na stronie gry, nie czekają drugi raz na sprawdzenie.

## Reklama — zalecenie agenta
- **Cel „Only longer plays”, mały budżet.** Dokumentacja poleca ten cel do sprawdzenia nowej gry, bo szuka graczy, którzy zostaną dłużej. Kosztuje więcej za wejście niż „All plays”.
- **Kilka godzin po otwarciu gry, nie w tej samej minucie.** Gracze z reklam nie liczą się do poleceń Roblox, więc opóźnienie nic nam nie zabiera. Gdy wyjdzie poważny błąd, nie zapłacimy za wejścia graczy, którzy od razu wyjdą.
- **Zmienię zdanie, jeśli** dzisiejsza próba testerów na telefonach przejdzie bez poważnych błędów. Wtedy reklama może ruszyć razem z otwarciem gry.
- **Młodsi gracze później.** Gra trafi do graczy poniżej 16 lat dopiero po 100 mocno zaangażowanych graczach w 60 dni, pełnej ankiecie o treści i weryfikacji konta.

## Powiązane
- [[Pierwsza wersja — lista blokad wydania]] · [[Dzień premiery — kroki marketingu (propozycja)]] · [[Twórcy i streamerzy — plan (propozycja)]] · [[Zadania]]
