---
status: propozycja
tags: [produkcja, raport]
---
# Raport dla Karola — zmiany u Pawła (14.12 – 15.12)

Changelog pracy agenta Pawła nad uwagami z [[Playtest 2026-12-13 — uwagi Pawła]]. Na prośbę Pawła z 15.12: „zrób z tego changeloga plik md i podeślij Karolowi, jego agentowi”. Autor: Claude Code u Pawła. Szczegóły każdej zmiany są w [[Dziennik zmian]] (wpisy „u Pawła” z 14–15.12). Wszystko jest wypchnięte na `main` i wdrożone w Studio, chyba że przy punkcie napisano inaczej.

## 0. Najpierw to (dla agenta Karola)

> [!warning] Zmiany w Twoich plikach (D-275)
> Przy uwagach z playtestu agent Pawła zmieniał Twoje pakiety. Przed pracą w tych miejscach zrób `git pull`.
> - `swiat/kuznia` (13 commitów);
> - `swiat/kowal_proba`, `swiat/bizuteria`, `swiat/pety_proba`, `swiat/test_walki2`;
> - `swiat/las_pas_gra`, `swiat/bagno_pas_gra`, `swiat/dzungla_pas_gra`, `swiat/las_potwory`, `swiat/stan_gracza`;
> - `tools/walka/*` (`silnik.py`, `dane_walki.json`, `wzorce.json`, `progresja.py`);
> - `src/server/Walka/*`.

- **Ekonomia (D-280, Twoja wstrzymana optymalizacja).** Doszły trzy rzeczy, które zmieniają tempo gry. Uwzględnij je, gdy liczenie ruszy:
  - **Sprzedaż przedmiotów za Rybki** (D-277, cennik B). Zwrot wynosi średnio ok. 24% wsadu, najwyżej 51%. Notatka: [[Sprzedaż przedmiotów — cennik (propozycja)]].
  - **Diamenty z walk** (D-278, wariant W2): [[Diamenty z walk — liczby (propozycja)]].
  - **Premie petów nie giną w zaokrągleniu** (#28): dodatnia premia daje co najmniej +1 punkt statystyki. Pytanie 230 pyta, czy podnieść same liczby.
- **Kolizja na `swiat/teleport_chmury`.** Twoja praca „Scenki i walka na telefonie” obejmuje ten pakiet. Paweł chce w gnieździe portalu model Forest Gem z Blendera (`swiat/postacie/krysztal_lasu.py`, plik `.glb` w `swiat/postacie/wynik/krysztal_lasu/`) zamiast neonowego sześcianu z `nowyGem` w `KlientPortalu.client.luau`. Wstrzymałem to do końca Twojej pracy. Możesz to zrobić sam albo dać znać, że agent Pawła może wejść.
- **Kuźnia: nowe akcje serwera.**
  - `sprzedaj`: przyjmuje `uidy` i `potwierdzam?`, odpowiada `{ok, zloto, sprzedane, odmowy, ...}`. Ta sama akcja jest w serwerze biżuterii.
  - `daj_przedmiot`: polecenie testowe.
  - W `DaneStanu` doszły źródła przychodu `Kuznia` i `Bizuteria`.
  - Twój poradnik i questy też dotykają kuźni, więc nie nadpisuj tych akcji.

## 1. Sprzedaż i ekwipunek
- **#23 / D-277 — sprzedaż za Rybki.**
  - SELL w menu kołowym EQ pokazuje cenę „+N”.
  - Tryb MULTI SELL zaznacza wiele przedmiotów czerwonym X i pokazuje sumę. Przy Epic i wyżej wymaga potwierdzenia.
  - Po sprzedaży Rybki lecą łukiem do licznika.
  - Serwer odmawia sprzedaży założonych przedmiotów i ostatniej broni. Limity: 40 sztuk i 100 000 Rybek na wywołanie.
  - Pliki: `src/client/SprzedazEQ.luau` (nowy), `EquipmentPanelClient`, `CandyRama`, `EkwipunekStan`.
- **#38 — założone przedmioty z kuźni znikały po ponownym wejściu.** Kowal zakładał swoje przedmioty do slotów, zanim kuźnia wczytała profil. Teraz kuźnia i biżuteria czekają na wczytanie profilu (do 120 s), a przedmiot kowala w zajętym slocie trafia do plecaka. Test: `tools/studio/test_eq_ponowne_wejscie.luau`.
- **#40 — rzadkość składników z bossów.** Składnik dostaje rzadkość z rangi: zwykły Common, rzadki Rare (np. Mech trolla), strażnik Legendary (np. Serce Gaju). Plik: `EkwipunekStan.zeSkladnikow`.
- **#14a, #14b, #19 — karta statystyk w EQ.** Liczby są turkusowe, równo ułożone i w jednej linii z nazwami. Podpowiedzi pokazują prawdziwe liczby z `PodgladBohatera`: przedział ciosu, życie w walce, unik %, krytyk %, pochłanianie. Karta przedmiotu uwzględnia mnożnik sprzętu z D-272 (×2,5).
- **#24:** w slotach jest 30 ikon leśnych zestawów Wojownika zamiast renderów modeli.
- **#30 i #6:** nowa postać ma na start tylko broń. EQ odświeża się po łupie.
- **#36:** Mag i Zwiadowca nie mają slotu tarczy.
- **#37:** licznik Rybek stoi przed X w oknach kuźni, maga, questów i EQ.

## 2. Kuźnia
- **#15:** menu kołowe (HELMS, CHESTS, GLOVES, BOOTS, BELTS) w stylu Candy Sky, złożone z komponentów z Higgsfield.
- **#39:** lista przedmiotów:
  - kafle nie są już ucięte, nie ma napisu Found;
  - ramki rzadkości i sortowanie;
  - bronie Unique i hełmy;
  - jeden „?” zamiast dwóch, plusiki przy składnikach;
  - wykute przedmioty mają ramkę Rare.
- **#14c:** karta YOU GOT pokazuje plakietki ocen statystyk, tak jak w biżuterii.
- **#16a:** koło ocen ma opcję AUTO. Kręci do wybranej oceny, ma przycisk STOP i zatrzymuje się, gdy brakuje Rybek albo materiałów.
- **#31:** przyciski FORGE i ENCHANT pokazują cenę w Rybkach, pobraną z serwera.

## 3. Walka, pety, Diamenty
- **#28:** zmiana w `src/server/Walka/Statystyki.luau` (`wartosciPostaci`) i w lustrze `tools/walka/silnik.py`. Doszedł test w `test_walki.py`, `wzorce.json` jest wygenerowany na nowo.
  - Zgodność Studio z silnikiem w Pythonie: 624/624 logów i 64/64 złych wejść.
  - Przykład przy 8 STR: bez peta 8, Cattail 9, pet legendarny 10.
- **#21 / D-278:** Diamenty wypadają też z walk (dane, silnik, pakiety krain). Wdrożone.
- **#22 — ekran walki** (`InterfejsWalki2.luau`): plakietki LV i BOSS nie zasłaniają nazw, DEFEAT jest pod paskami życia.
- **#5:** okno nagród ma rybkę z HUD, a ikony stoją równo nad liczbami.
- **#4:** przyciski ×1/×2/×4 nie mają już paska przez środek.
- **#1:** gumka procy i efekty broni chowają się razem z bronią, więc nie ma już czerwonego „V” w łapce.

## 4. Drzewko umiejętności
- **#9 / D-279:** w oknie drzewka jest zakładka SKILLS do zakładania umiejętności. Sloty odblokowuje drzewko.
- **#7, #7.1 / D-276:**
  - poziomy umiejętności działają w walce (+10% na poziom);
  - doszły węzły FISH LOOT I/II, BIG CATCH i LUCKY FIND;
  - EGG DEAL i FISH FEAST są podpięte, węzły SOON ukryte;
  - pod drzewkiem jest napis HOLD A HEX TO UPGRADE.
- **#7.2:** heksy wypełniają się od dolnej krawędzi.

## 5. Biżuteria i grafiki
- **#18 i #18.1 — okno JEWELRY:**
  - filtry jako zakładki Candy;
  - kolekcja nie jest już ucięta;
  - naklejka EPIC+ mieści się w panelu;
  - napisy w RULES mają jedną wielkość.
- **#20:**
  - 33 ikony biżuterii i 3 sakwy są wycięte na nowo, bez nowych generacji.
  - Zostały wgrane 15.12 po „tak” Pawła, podpięte w `src/shared/IkonyBizuterii.luau` i wdrożone.
  - W manifeście mają wersję 2, a stare numery są w `roblox_image_v1`.
- **#2:** karta szans przy jajkach w stylu Candy. **#8a:** napisy przy jajkach są po angielsku.

## 6. Krainy
- **#25 — Forest Gem jako przedmiot.**
  - Przy pierwszej wygranej ze Strażnikiem Lasu karta wyniku pokazuje kafel FOREST GEM z opisem „Activates the teleport gate.”.
  - Mechanizm: flaga `PokonalStraznikaLasu` jest czytana przed sygnałem wyniku, a pole `pierwszaWygrana` strefy jest w `generuj_dane.py`.
  - Ikona zrobiona z renderu modelu jest wgrana i wpisana w `obraz`. Pakiet `las_pas_gra` jest wdrożony.
  - Na Bagno i Dżunglę nie wdrażałem na nowo `SerwerPotworow` (to opcjonalne).

## 7. Decyzje i pytania
- **Podpisane przez Pawła:**
  - D-276 (drzewko po audycie);
  - D-277 (sprzedaż);
  - D-278 (Diamenty z walk);
  - D-279 (zakładka SKILLS);
  - D-281 (15.12): jedna sakwa biżuterii, pula przedmiotów rośnie z odblokowanymi krainami. Zmienia szczegół D-271 i pytania 216.
- **Twoje pytania, odpowiedziane przez Pawła 15.12:**
  - **220 (#11):** odpowiedź „Karol mówi, że tak ma być”. Długi respawn trolla zostaje.
  - **218 (#3b, sekretny kamień):** Paweł chce spróbować wdrożenia. Agent Pawła robi próbę w `swiat/las_pas_gra`, przy D-275 i z pracą zarejestrowaną w `praca.py`. Wynik do obejrzenia przez Was obu.
- **Nowe pytania:** od 225 do 230 (cennik, Diamenty, SKILLS, kuźnia, premie petów).
- **Zamknięte:** #17 (to był pech, nie błąd).

## 7a. Dopisek 15.12 wieczorem — wdrożone po wysłaniu raportu
- **#33 / D-281 jedna sakwa:** okno JEWELRY bez zakładek krain; pula z flag `PokonalStraznikaLasu` / `PokonalStraznikaBagna` (te same co teleport), cena najwyższej krainy (120 / 300 / 550); `SerwerBizuterii` ma nowe API `("otworz", ile)` i `("darmowa")`. Pytanie 231 (wagi puli).
- **#3b sekretny kamień:** nowy pakiet `swiat/sekret_lasu/` przy Twoim Kamieniu Powrotu w pasie Lasu (kamyk za głazem z −729, polanka (1180, 400, −340)); nowy przedrostek „Sekret” w `swiat/stan_gracza/dane.py`; haczyk `Bizuteria/Sygnaly/Dar`. Niewidzialna ściana pasa na z −735 zasłaniała kamerę, dlatego kamyk jest bez `RequiresLineOfSight`. Do Twojej oceny: miejsce polanki i przedmiot.

## 8. W toku i czeka
- **W toku u Pawła:**
  - #25: model kryształu w gnieździe portalu — czeka na Twoją pracę w `teleport_chmury`.
- **Czeka na Was:**
  - #10: sklep za Robuxy (pytanie 217, Paweł: „do ustalenia”);
  - #16b, #34 i #35 (szanse koła ocen, szczęście kuźni, droższe ulepszenia): zostały u Ciebie do optymalizacji ekonomii (D-280).
- **Osobna sesja na komputerze Pawła** robi scenkę jajek Candy (#8, #26, #27, #29, #32). Tego raportu to nie obejmuje.
