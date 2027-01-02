---
status: propozycja
tags: [ui, drzewko, umiejetnosci, candy-sky]
źródło: "playtest Pawła 13.12, punkt #9; projekt drugiej sesji agenta Pawła 15.12 (bez budowy)"
---
# Zakładka umiejętności w drzewku (propozycja)

## Opis
Projekt trzeciej zakładki **SKILLS** w oknie drzewka ([[Okno drzewka umiejętności]]). W niej gracz zakłada do slotów walki umiejętności odblokowane w drzewku. To odpowiedź na punkt #9 z [[Playtest 2026-12-13 — uwagi Pawła]]. Na razie to tylko **makieta do akceptacji**: kod gry i Studio są nietknięte. Pytanie do Pawła ma numer 227 w [[Pytania otwarte]].

Makieta: `assets/makiety/candy-sky/46_zakladka_umiejetnosci.jpg`, kod: `assets/makiety/candy-sky/kod/zakladka_umiejetnosci_makieta.py`. Wszystkie części pochodzą z istniejących plików Candy Sky (okno `CandyDrzewko`, heksy, pigułki, karta `CandyKarta`, ikony `DrzewkoHeksy`), bez nowych generacji. Wzorem układu jest przyjęte okno petów (makieta `10`): u góry sloty, pod nimi siatka, po prawej karta wybranego elementu.

### Stan dziś (ustalenie przy projekcie)
- Punkt #9 mówi, że lista umiejętności „siedzi tymczasowo w plecaku EQ”. **W repo już jej tam nie ma.** Przy przebudowie ekwipunku na Candy Sky (9.12, D-255) piąta zakładka i pas slotów zniknęły z modelu okna (`tools/eq_candy_build_gui.py`). Kod pasa został w `src/client/EquipmentPanelClient.client.luau` (ok. 300 linii), ale nie ma do czego się podpiąć. Potwierdza to zadanie z 9.12 w [[Zadania]] („Lista umiejętności do okna z przycisku SKILLS w HUD”).
- Wniosek: gracz prawdopodobnie **nie może dziś zmienić wyboru umiejętności**. Walka bierze zapisany wybór albo, przy pustym, umiejętności domyślne według poziomu. Przed budową trzeba to sprawdzić w Play.
- Serwer jest gotowy i zostaje bez zmian: `src/server/SkillSloty.server.luau` (RemoteFunction `SkillSloty`, polecenia `stan` i `wybierz`).

### Zasady slotów, których makieta się trzyma
- **Najwyżej 3 sloty**, czwartego za Robuxy nie ma ([[Rejestr decyzji]] D-055, D-088).
- **Sloty otwierają węzły drzewka:** SKILL SLOT I (obok HERO, 15 Diamentów), SKILL SLOT II (za pierwszą umiejętnością klasy, 25) i SKILL SLOT III (za slotem II, 30). Na start gracz ma 0 slotów (D-055).
- **W slot wchodzi dowolna umiejętność**, aktywna albo pasywna, w dowolnej mieszance (D-088, D-232), ale tylko z własnej klasy (`SkillTreeData.forClass`).
- Jedna umiejętność może leżeć tylko w jednym slocie. Przy przeniesieniu do innego slotu umiejętności zamieniają się miejscami (serwer). Wybór z zamkniętego slotu albo umiejętności, której gracz nie ma (np. po zmianie klasy), serwer czyści sam.
- **Poziom z drzewka działa w walce** (D-276): każdy poziom powyżej 1 daje +10% siły umiejętności (poziom 5 to +40%). SHIELD BLOCK i WAR CRY mnożą tak swoje modyfikatory.
- Umiejętności aktywne kosztują 100 many, pasywki działają przez całą walkę (`src/shared/SkilleDane.luau`).

### Układ (makieta 46)
1. **Zakładki:** PLAYER | PETS | **SKILLS**, trzy węższe pigułki (152 px zamiast 194), bo trzecia w dzisiejszej szerokości weszłaby pod baner. Okno dalej otwiera się na PLAYER (Paweł 15.11). Na pigułce SKILLS pojawia się „!”, gdy jest wolny otwarty slot i kupiona, niezałożona umiejętność.
2. **BATTLE SLOTS (u góry):** trzy duże heksy z numerami I–III i licznikiem „2 / 3 open”. Zajęty slot jest fioletowy (jak kupiona gałąź umiejętności) i ma ikonę, nazwę i poziom. Pusty jest biały z „+” i świeci na zielono, gdy wybrana umiejętność może do niego wejść. Zamknięty jest szary, z kłódką i ceną węzła w Diamentach; kliknięcie przenosi do zakładki PLAYER na ten heks. Obok trzy linie IN BATTLE: aktywna rzuca się przy pełnej manie, pasywka działa całą walkę, sloty otwiera drzewko PLAYER.
3. **Siatka umiejętności klasy:** wszystkie węzły umiejętności klasy (Wojownik 8, Zwiadowca i Mag po 7), z licznikiem „4 / 8 unlocked”. Najpierw założone (zielony ptaszek i numer slotu), potem kupione, na końcu niekupione: szare, z przygaszoną ikoną, kłódką i napisem IN TREE. Pod heksem nazwa i podpis ACTIVE · LV 3/5 albo PASSIVE.
4. **Karta wybranej umiejętności (po prawej, zawsze widoczna, także na telefonie):** fioletowy nagłówek z nazwą i „ACTIVE · WARRIOR”, ikona z poziomem, a pod nią wiersze. LEVEL: poziom i premia (+10% za poziom). MANA: 100 albo „passive”. EFFECT: liczby z `SkilleDane` przeliczone na obecny poziom. NEXT LEVEL: premia i cena w Diamentach. Przyciski: **EQUIP** (do pierwszego wolnego slotu) albo UNEQUIP, gdy umiejętność jest założona, oraz **UPGRADE**, który przenosi do heksa w zakładce PLAYER, bo tam działa przytrzymanie (D-256).
5. **Zakładanie:** dotknięcie albo kliknięcie umiejętności wybiera ją i pokazuje kartę, a EQUIP zakłada. Gdy wszystkie otwarte sloty są zajęte, sloty migają z podpisem „tap a slot to replace” i dotknięcie slotu podmienia umiejętność. Przeciąganie działa jak dziś w kodzie EQ: z siatki na slot, ze slotu na slot (zamiana) i ze slotu poza pas (zdjęcie). Na dole napis „TAP A SKILL, THEN EQUIP · OR DRAG IT ONTO A SLOT” i przycisk UNEQUIP ALL.
6. **Plecak EQ:** propozycja to usunąć martwy kod pasa z `EquipmentPanelClient` i nie dodawać skrótu, bo D-255 przeniosło listę do okna SKILLS. Wariant do wyboru: trzy małe ikony założonych umiejętności w EQ (tylko podgląd), których kliknięcie otwiera drzewko na zakładce SKILLS.

### Stany brzegowe
- **Nowy gracz (0 slotów):** trzy zamknięte sloty i jedna linia „Buy SKILL SLOT I in the PLAYER tab” z przyciskiem. Siatka pokazuje umiejętności klasy jako IN TREE.
- **Zakup w zakładce PLAYER:** po kupieniu umiejętności albo slotu napis po zakupie mówi „Equip it in the SKILLS tab”, a pigułka SKILLS podskakuje. Dziś napis kieruje do plecaka, którego już nie ma.
- **Zmiana klasy:** siatka przełącza się na umiejętności nowej klasy. Wybór czyści serwer (tak już działa).

### Uwagi agenta (D-114)
- **Zgadzam się z kierunkiem i dokładam jeden priorytet.** Skoro wybór umiejętności zniknął z gry 9.12, a gracze dalej kupują umiejętności i ich poziomy (D-276, 300 Diamentów na umiejętność), to płacą za coś, czego nie mogą założyć. Ta zakładka naprawia tę dziurę, więc warto ją zbudować przed balansem Diamentów (pytanie 226).
- Niekupione umiejętności widoczne jako IN TREE zdradzają część „?” z mapy drzewka. Robię tak celowo: cel do kupienia sprzedaje Diamenty lepiej niż niespodzianka. Zmienię zdanie, jeśli Paweł woli, żeby odkrywanie zostało tylko w drzewku. Wtedy siatka pokazuje same kupione.
- Liczba „155%” na makiecie to 141,2% × 1,1. Zakładam, że siła umiejętności mnoży jej obrażenia. Przy budowie karta bierze liczby z tego samego wzoru co serwer walki (jak podpowiedzi statystyk w #19), nie z mojego przybliżenia.
- Nazwa zakładki SKILLS powtarza napis przycisku w HUD. Dzieciom to nie przeszkadza („tu są moje skille”). Alternatywa to LOADOUT, mniej zrozumiała dla młodszych graczy.

## Do ustalenia
- Pytanie 227 w [[Pytania otwarte]]: akceptacja układu, widoczność niekupionych umiejętności, los listy w EQ.

## Szacunek budowy
- Około 3–4 h pracy agenta w jednej sesji, tylko klient. Serwer `SkillSloty` zostaje bez zmian, nic nie trzeba generować ani wgrywać (części `CandyDrzewko`, `CandyKarta`, pigułki `CandyKit.Male`, kłódka i ptaszek z `CandyKit.Ikona` oraz ikony umiejętności z `SkillTreeIcons` są już w grze).
- Pliki: `src/client/SkillTreeClient.client.luau` (trzecia zakładka, sloty, siatka, karta, przeciąganie, „!”, napis po zakupie) i `src/client/EquipmentPanelClient.client.luau` (usunięcie martwego pasa). Próba w Play: trzy klasy, nowy gracz bez slotów, zamiana slotów, telefon w symulatorze urządzeń.

## Stan implementacji
- [x] 2026-12-15: zasady przeczytane, makieta `46` i ten projekt (druga sesja agenta Pawła)
- [x] Akceptacja Pawła (pytanie 227): D-279 w [[Rejestr decyzji]] (zdecydował: Paweł 2026-12-15), z poprawkami do makiety
- [x] 2026-12-15: budowa w kliencie (druga sesja agenta Pawła), **czeka na wdrożenie i próbę w Studio**:
  - nowy moduł `src/client/ZakladkaUmiejetnosci.luau` (sloty, siatka, karta, zakładanie, przeciąganie) i zmiany w `src/client/SkillTreeClient.client.luau` (trzy węższe pigułki PLAYER | PETS | SKILLS z części CandyMale, „!” na SKILLS, skok do heksa węzła w PLAYER, napis po zakupie „… in the SKILLS tab” i podskok pigułki; pole mapy chowa się na SKILLS);
  - poprawki Pawła: ikony dokładnie na środku lica heksa (sloty, siatka, karta), nazwy pod heksami; równe marginesy 24 px (lewa kolumna, karta, przyciski), przyciski karty równej szerokości wewnątrz ramy, UNEQUIP ALL w ramce siatki; zamknięty slot: kłódka i napis SKILL TREE (kliknięcie → heks SKILL SLOT w PLAYER), bez ceny w Diamentach; niekupione umiejętności szare, z kłódką i IN TREE (rekomendacja a);
  - liczby: siła = 1 + 10% × (poziom − 1) z `SkillTreeData` (per), EFFECT z `SkilleDane` przeliczony przez siłę (u aktywnych obrażenia, u SHIELD BLOCK i WAR CRY wszystkie procenty), ceny `SkillTreeData.cost` przez `Liczby.skrot`;
  - serwer `SkillSloty` bez zmian (`wybierz`; kolejka wywołań co 0,22 s, bo serwer przyjmuje jedno na 0,2 s); stan liczony z atrybutów `SkillTree`, `Class`, `SkillLoadout`;
  - sprawdzone: kompilacja obu plików w Studio (OK), podgląd układu z tych samych stałych (poza repo). Nie sprawdzone w Play.
- [ ] Wdrożenie do Studio i próba w Play: trzy klasy, nowy gracz bez slotów, zakładanie EQUIP / przez slot / przeciąganiem, zamiana slotów, UNEQUIP ALL, skok do drzewka, telefon w symulatorze urządzeń
- [x] 2027-01-02 (agent Karola; Karol w uwagach z gry 1.01: „Lepsze ekwipowanie skilli – też żeby można było przeciągnąć”): przeciąganie już działało, więc zostało bez zmian, a doszły dwa ułatwienia. W Studio, gry nie publikowaliśmy.
  - w trakcie przeciągania otwarte sloty świecą na zielono, a ten pod palcem robi się złoty i trochę większy;
  - podwójne kliknięcie albo dotknięcie zakłada umiejętność w pierwszym wolnym slocie, a na zajętym slocie ją zdejmuje, tak jak w EQ. Mówi o tym nowy napis na dole okna;
  - próba w Play `tools/studio/proba_dotyku_umiejetnosci.py`: 14 z 14 myszką i 14 z 14 palcem na symulowanym telefonie, na Wojowniku. Nie sprawdzone: Mag, Zwiadowca, nowy gracz bez slotów i prawdziwy telefon.
- [ ] Usunięcie martwego pasa z `EquipmentPanelClient` (robi to sesja przerabiająca sprzedaż w EQ)

## Powiązane
- [[Okno drzewka umiejętności]] · [[Audyt drzewka umiejętności 2026-12-14]] · [[Okno ekwipunku]] · [[Drzewko umiejętności postaci]] · [[Playtest 2026-12-13 — uwagi Pawła]] · [[Rejestr decyzji]] · [[00 Start]]
