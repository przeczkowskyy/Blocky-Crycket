---
status: propozycja
tags: [produkcja, zadania, sesje]
---
# Podział pracy na cztery sesje 2026-12-22

## Opis
Polecenie Pawła (22.12.2026, czat): cztery sesje Claude Code naraz na jego komputerze. Sesja 1 robi efekty walki i ruchu, sesja 2 plan Lodowca, sesja 3 uwagi Karola z gry, sesja 4 obrysy i błędy UI. Słowa Pawła są w cudzysłowach, reszta to ustalenia agenta z kodu i sejfu.

## Zasady wspólne (wszystkie sesje dzielą jeden folder i jedno Studio)
1. **Start:** `git pull`, potem `praca.py start` z własnym `--id` i obszarami. `praca.py kolizje` pokazuje tylko prace drugiej osoby, więc sesje Pawła sprawdzaj przez `praca.py lista`.
2. **Play ma kolejkę.** Przed Play: Studio w Edit i brak pracy `play-*` w toku na liście. Zgłoś `praca.py start --id play-<sesja> --tytul "Proba w Play" --koniec +10m --obszar studio:Play`, po Stop daj `koniec`. Cudzego Play nie zatrzymuj. Gdy zajęte, rób w tym czasie rzeczy bez Studio.
3. **Zapis gracza:** Play tylko przez narzędzia z `tools/studio_mcp.py` albo po `tools/zapis_prob.py start` (po Stop `koniec`).
4. **Wdrożenie:** tylko w Edit. Najpierw porównaj źródło w Studio z HEAD. Gdy `Workspace/PetyProba` ma atrybut `Publikacja`, czekaj.
5. **Commit tylko swoich plików:** `git commit -F <plik> -- <ścieżki>`. Sam `git commit` zabrałby też pliki dodane przez inną sesję. W Dzienniku i Zadaniach dopisuj własne wpisy i przed commitem obejrzyj `git diff`.
6. **Bez publikacji gry i bez wgrywania grafik**, dopóki Paweł nie powie „tak”. Higgsfield tylko, gdy jest niezbędny.

## Kto czego dotyka
| Sesja | Pliki | Nie rusza |
|---|---|---|
| 1. Efekty | `swiat/test_walki2` (`Efekty3D`, `OdtwarzaczWalki2`), efekty walki krain, `WyklucieCandy`, `swiat/efekty_broni`, skill `animacje-i-efekty` | okien i liczb balansu |
| 2. Lodowiec | nowe pliki `swiat/lodowiec_*`, notatka planu krainy | Studio (na razie sam plan), innych krain |
| 3. Uwagi Karola | `SprzedazEQ`, `OknoEnchanteraClient`, `EquipmentPanelClient`, `SkillTreeClient`, `QuestyClient`, `OknoQuestowClient`, `Wykrzykniki`, `swiat/poradnik`, start gracza | `ObrysyOkienClient`, efektów |
| 4. UI | `ObrysyOkienClient`, `PodpowiedzPrzedmiotu`, `PodpowiedziEClient`, pozostałe okna | plików sesji 3 (błędy w nich zgłasza w tej notatce) |

## Sesja 1: efekty umiejętności, ataków i ruchu
**Paweł:** „ogarnij sobie jakieś skille, referencje, poradniki, cokolwiek, żeby zrobić VFX skilla do robienia animacji oraz efektów dla naszych postaci, jajek i ogólnie ataków, ruchów gracza. Potem […] w naszym stylu przerób każdy skill gracza, który jest aktualnie dostępny w grze, ulepszając jego VFX-y, żeby były totalnie dowalone […]. Tak samo skille przeciwników wszystkich.”

1. **Skill:** rozbuduj istniejący `animacje-i-efekty`, nie zakładaj drugiego. Brakuje w nim walki: zamachu, trafienia, pocisku, zatrzymania klatki, drgnięcia kamery, ruchów gracza. Szukaj w dokumentacji Roblox i poradnikach VFX, źródła dopisz do `references/zrodla.md`. Obcych skilli nie instaluj bez przeczytania.
2. **Pilot:** trzy umiejętności, po jednej na klasę (np. Potężne cięcie, Zatruta strzała, Kula ognia). Film przed i po dla Pawła. Resztę rób po jego ocenie, żeby nie przerabiać wszystkiego dwa razy.
3. **Gracz:** 9 umiejętności aktywnych, zwykłe ataki, unik, blok, krytyk, wskrzeszenie; pasywki tam, gdzie da się je pokazać. Lista: [[Walka — umiejętności, efekty i przeciwnicy (zestawienie)]]. Notatka jest z 2.12, a D-320 zmieniła część umiejętności, więc sprawdź `src/shared/SkilleDane.luau`.
4. **Przeciwnicy:** Las, Bagno, Dżungla, Pustynia, Góry. Umiejętności Gór mają już wersję 2 (pytanie #268) i mogą być punktem odniesienia. Efekty Pustyni: `swiat/pustynia_potwory/do_gry/EfektyPustyni.luau`.
5. **Granice:** bez kolczastych gwiazdek. Popis do ok. 60 cząstek naraz, najwyżej dwie lampki. Obrażenia, czasy tur i kolejność zdarzeń zostają takie jak dziś. Na szczycie efektu widać obie postacie i liczby obrażeń, także na telefonie.

### Wyniki (22.12, sesja 1)
Wszystko jest w Studio. **Gracze zobaczą to dopiero po publikacji.**

| Co | Wynik |
|---|---|
| Skill | Rozdział o walce w `animacje-i-efekty` (`references/walka.md`): zamach, trafienie, pocisk, zatrzymanie klatki, kamera, stany, kolory, budżet na telefon |
| Pilot | Mighty Slash, Poison Arrow, Fireball. Paweł: „Mega dobre animacje” |
| Gracz | 9 umiejętności, zwykłe ataki, krytyk, blok, unik, tarcza, leczenie, wskrzeszenie |
| Pasywki | 13 i legendarne wskrzeszenie: krótki efekt na starcie walki |
| Stany | 9 stanów na postaci oraz sen, kamuflaż i pnącza potworów |
| Potwory | Las, Bagno, Dżungla, Pustynia, Góry |
| Własne umiejętności potworów | Dodatkowe polecenie Pawła: 14 nowych efektów i 13 nowych nazw z budowy potwora, nic się nie powtarza |

Filmy do porównań robi `swiat/test_walki2/testy/film_umiejetnosci.py`.

## Sesja 2: plan Lodowca (szósta kraina)
**Paweł:** „druga sesja niech się zajmie […] budową nowej mapy. W sensie na razie tak plane, […] tego glaciera kolejnego […]. Użyj naszego skilla, którego mam do budowy mapu, korzystaj też z referencji z internetu, jak mogą taki biom wyglądać, co może zawierać. Zasugeruj przeciwników […], korzystając z zupełnie nowych brył i ogólnie schematów, żeby różniły się one od przeciwników z poprzednich krain, ale żeby były w tym samym stylu.”

1. **Teraz tylko plan i szkice.** Bez budowy w Studio i bez modeli do czasu oceny Pawła.
2. **Wzór dokumentu:** [[Góry — plan krainy (propozycja)]]. Punkt wyjścia: `swiat/biomy/PLAN_BIOMOW.md` §5 „Lodowy Jęzor”. To robocza propozycja, można ją zmienić.
3. **Skille:** `budowanie-map` i `krytyczne-myslenie`. Referencje z internetu: zdjęcia lodowców i ogólne zasady poziomów, nie kopiowanie konkretnej gry.
4. **Inny niż Góry:** śnieg, jeti, orzeł, baran i świstak są już zajęte. Lodowiec potrzebuje własnego znaku rozpoznawczego, np. szczeliny, jaskinie z niebieskiego lodu, zorza, wrak w lodzie, wyprawa badawcza.
5. **Przeciwnicy:** trzech zwykłych (Wojownik, Zwiadowca, Mag), jeden rzadki i Strażnik (D-069). Najpierw tabela brył i schematów ruchu wszystkich dotychczasowych potworów, potem nowe, które żadnej nie powtarzają. Przy każdym: sylwetka, sposób poruszania, umiejętności, słabość.
6. **Ryzyko z planu biomów:** biel na bieli. Paleta musi rozdzielać ścieżkę, potwory i tło.
7. **Na koniec:** szkic pasa z góry, szkice potworów (z brył, bez płatnych generacji), notatka `propozycja`, krótkie pytanie do Pawła i raport w panelu.

## Sesja 3: uwagi Karola z gry
Zrzuty Karola leżą tylko na komputerze Pawła (repo jest publiczne, nie commituj ich): `C:\Users\przec\AppData\Local\Temp\claude\0358acf90cae31cf\ec257cb8-aa4f-4a1b-ae0e-97c15ec56caa\images\2.png` do `6.png`. Uwagi są z 21.12 wieczorem, część naprawił już agent Karola 22.12.

| # | Uwaga Karola | Co wiadomo |
|---|---|---|
| 1 | Zrzut okna JEWELRY: na szansach leży „COMMON = TIER I” i „A new spell replaces it” | Elementy strony ENCHANT na stronie JEWELRY. Trop: `OknoEnchanteraClient` ok. wiersza 491 włącza `zakRzadkosc` i `zakPodpis` bez sprawdzenia strony |
| 2 | „ten potworek nie powinien być auto założony, skoro tutorial pokazuje, żeby go założyć” | Krok `zagroda` w `swiat/poradnik/dane.py`; sprawdź, co zakłada peta po wykluciu |
| 3 | „Czemu mam 210 diamentów na start?” | `src/server/PlayerStatsDefaults.server.luau`: `Gems = 1000` z dopiskiem TEST „przed premierą wrócić do 0”. Osobno działa dar króla (D-297). Policz, ile dostaje świeży gracz w opublikowanej grze i skąd |
| 4 | „Jakość pikseli na drzewkach za późno się ładuje” | Obrazki heksów doczytują się po otwarciu. Trop: `PreloadUI`, `GrafikiDoWczytania` |
| 5 | „Lepsze rzeczy i optymalizacja drzewka” | Treść zrobiona w D-320. Zostaje zmierzenie płynności otwierania |
| 6 | „Na kompie autowalka nachodzi na Ustawienia” | **Zrobione** 22.12 (wersja 1954). Tylko sprawdź na komputerze |
| 7 | „Na tutorialu miałem więcej HP – trzeba zobaczyć” | Do sprawdzenia: życie w samouczku a życie po nim |
| 8 | „Nie dawajmy na tutorialu rybek graczu” | **Sprzeczne z D-292** (Karol 16.12: „dawaj na start graczowi odpowiednią liczbę rybek”): z tych Rybek gracz płaci za kroki samouczka. Nie zmieniaj, dodaj pytanie z wariantami |
| 9 | „Dexterity I i II nie różnią się niczym” | **Zrobione** w D-320 (wersja 1980) |
| 10 | „można odblokować niektóre rzeczy dopiero po wymaksowaniu paru pól” | Pomysł, nie decyzja: krótkie pytanie do Karola i Pawła |
| 11 | „Wszystkie itemy powinny być sprzedawalne” | `SprzedazEQ`: „THIS ITEM CAN'T BE SOLD”, gdy przedmiot nie ma właściciela sprzedaży. Na zrzucie drewniana zbroja startowa. Uważaj na darmowe przedmioty jako źródło Rybek bez końca |
| 12 | „Ważne info w opisach, typu szansa na dodge, DMG, magic resist, powinny być wyjątkowo pogrubione i wyróżnione” | Karty statystyk w `EquipmentPanelClient`. Liczby i nazwy grubiej i kolorem (RichText). Karty przedmiotów (`PodpowiedzPrzedmiotu`) uzgodnij z sesją 4 |
| 13 | „Kropka za boxem” | Czerwony znaczek zakładki questów chowa się pod ramką szuflady |
| 14 | „Gdy mogę zabrać questy – powinien być wykrzyknik” | „!” na zakładce już działa (20.12). Na zrzucie brakuje go w świecie, przy tablicy w karczmie. Sprawdź oba miejsca |

Kolejność: najpierw 1, 2, 11, 13, 14 (widoczne błędy), potem 3 i 7 (pomiar), 4 i 5, 12. Na końcu pytania 8 i 10.

### Wyniki (22.12, sesja 3)
Poprawki są w Studio. **Gracze zobaczą je dopiero po publikacji** (bez „tak” Pawła nie publikuję).

| # | Wynik | Co było i co jest |
|---|---|---|
| 1 | **Naprawione** | Po ponownym otwarciu okna maga na zakładce JEWELRY wracały elementy zaklęcia broni. Teraz są tylko na stronie ENCHANT; po powrocie nie ma też „PUT A WEAPON HERE” na broni |
| 2 | **Naprawione** | Pierwszy pet zakładał się sam przy zakupie. W samouczku czeka teraz w plecaku, a kursor pokazuje przeciąganie, aż gracz go założy. Kto nie zrobi tego przez 45 s, dostaje go po kroku. Poza samouczkiem bez zmian |
| 3 | **Zmierzone, bez zmian** | Nowy gracz zaczyna z 0 Diamentów i kończy samouczek z ok. 4 (35 od Króla od razu wydaje w drzewku). Testowe 1000 widać tylko w próbach w Studio, zapis gracza je zastępuje. 210 to nie jest kwota startowa. Najpewniej zebrały się z gry (100 za pierwszego Strażnika, 10 za poziom, questy) albo z pakietu (STARTER PACK 150, VIP 30 dziennie); z samego zrzutu nie da się tego rozstrzygnąć |
| 4 | **Naprawione** | Ikony heksów wypadały z pamięci, zanim gracz otworzył drzewko, i ładowały się od nowa. Teraz wczytują się razem z oknami i wracają na końcu. Pierwsze otwarcie czekało na grafiki 397 ms, teraz 14 ms (komputer i symulowany telefon, Studio) |
| 5 | **Zmierzone, bez zmian** | Otwieranie jest płynne: najdłuższa klatka 18–22 ms na komputerze i na symulowanym telefonie. Treść drzewka zrobiła D-320 |
| 6 | **Już działało** | Na komputerze AUTO stoi obok zębatki, nic nie nachodzi |
| 7 | **Naprawione** | Karol miał rację: premia początkującego podnosiła też życie, a po pierwszej broni znikała (3804 → 2023). Teraz nie obejmuje życia. Pierwszy slime samouczka dalej 100% wygranych; slime 3. poziomu 80–85% zamiast 94–97%, ale samouczek do niego nie prowadzi |
| 8 | **Pytanie 274** | Nic nie zmieniono (sprzeczne z D-292) |
| 9 | **Już działało** | D-320: DEX I i II już nie ma. Został jeden heks uniku (QUICK FEET), a każdy inny heks walki robi co innego |
| 10 | **Pytanie 275** | Nic nie zmieniono |
| 11 | **Naprawione** | Nie dało się sprzedać zbroi i broni z łupu, które mają ikonę 2D (np. Bark Jacket Zwiadowcy): gra gubiła ich cenę. Przy okazji: kilka sztuk tego samego przedmiotu sprzedaje się razem (D-292), a przycisk pokazywał cenę jednej (+59, przychodziło 140). Teraz pokazuje cenę za wszystkie. Założony przedmiot trzeba najpierw zdjąć, a ostatniej broni sprzedać nie można. **Rybek bez końca z tego nie ma:** przedmioty z łupu wypadają tylko z wygranych walk (10%, 30%, Strażnik 50%), sprzedają się za ¼ ceny (7–22 Rybki w Lesie), darmowych przedmiotów startowych nie ma, a w samouczku sprzedaż jest zablokowana |
| 12 | **Naprawione** | Na kartach statystyk liczby gracza są większe, grube i pomarańczowe, a nazwy (dodge chance, magic damage…) grube i niebieskie |
| 13 | **Naprawione** | „!” na zakładce questów stoi teraz w lewym górnym rogu, cały widoczny przy otwartej i zamkniętej szufladzie |
| 14 | **Naprawione** | „!” nad karczmarzem był, ale zasłaniała go wisząca lampa; teraz rysuje się na wierzchu. Oba znaki palą się też wtedy, gdy gracz śledzi 1 albo 2 questy i może wziąć następny (wcześniej tylko przy pustej szufladzie) |

**Znalezione przy okazji i naprawione:** w kroku ulepszania samouczek ma przepuścić gracza dalej po 3 nieudanych próbach, a liczył tylko pierwszą, gdy kolejne były takie same. Przy pechu (4 pudła z rzędu, ok. 9% graczy przy szansie 45%) mogło potem zabraknąć Rybek na jajko, a gracz mógł skończyć samouczek bez peta (wynika z kodu i cen, nie z próby). Teraz liczy się każda próba. Zostaje jedna luka: limit liczy próby, nie rzuty, więc gracz, który sam wybierze dużo wyższą ocenę, wyda więcej na jedną próbę (w próbie z celem SSS: 15, 60 i 75 Rybek).

Próby: `tools/studio/proba_uwag_karola.py` na komputerze 15/15 (przed poprawkami 9/14), telefon Galaxy A06 (symulator) 17/17; wymuszone trzy pudła `tools/studio/proba_pudel_poradnika.py` 4/4; samouczek od zera 21/21. Zrzuty narzędzia nie pokazują znaków rysowanych na wierzchu, więc „!” nad karczmarzem warto obejrzeć w grze.

## Sesja 4: obrysy i błędy UI
**Paweł:** „do ogarniania UI, żeby te outliny dać nawet na takie karty podpowiedzi i tak dalej, żeby wszystko się tak rozróżniało oraz żeby te wszystkie tam błędy powyłapywać i poprawiać.”

Prowadzi ją sesja, która 21–22.12 zrobiła `ObrysyOkienClient`. Zakres: karty podpowiedzi (przedmiot, statystyka, umiejętność, heks), okienka losowań i wyników, dymki „E”, etykiety, potem ponowny przegląd wszystkich okien.

## Znalezione po drodze
Tu sesje dopisują błędy z cudzych plików.

- **Lodowiec (sesja 2):** potwór z własnym pociskiem albo aurą potrzebuje wpisu w `Choreografie.SCENKI_AKTORA`. Bez wpisu gra tylko swój efekt, bez nowego trafienia.
- **Potwory krain:** `test_logiki.py` w `swiat/las_potwory` ma 2 błędy na 17, bo `DanePotworow.luau` nie zgadza się z generatorem. W drzewie leżą niezapisane znaczniki Bagna i Dżungli innej sesji; po ich skończeniu trzeba uruchomić `python -B swiat/las_potwory/generuj_dane.py`.

## Powiązane
- [[Zadania]], [[Pytania otwarte]], [[Rejestr decyzji]]
- [[Efekty otwierania jajek krain (propozycja)]]
- [[Biomy — zarys siedmiu kolejnych]]
