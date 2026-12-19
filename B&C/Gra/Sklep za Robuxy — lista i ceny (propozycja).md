---
status: propozycja
tags: [gra, monetyzacja, sklep, robux, ekonomia]
gra: bc
źródło: "D-288 (Karol 16.12.2026, pytanie 217 wariant a): agent rozpisuje listę produktów i ceny w Robuxach pod obecną ekonomię, Karol i Paweł wybierają. Liczby czasu gry z modelu balansu v5 (10.12). Agent Karola, 16.12.2026; bez zmian w kodzie i bez produktów w Roblox."
---
# Sklep za Robuxy — lista i ceny (propozycja)

> [!info] Co to jest
> Propozycja listy i cen do okna sklepu ([[Okno sklepu Robux (propozycja)]], wygląd przyjęty w D-260). **Nic tu nie jest decyzją** — Karol i Paweł wybierają wariant (pytanie 236 w [[Pytania otwarte]]). D-288 mówiło „nic nie wgrywamy do Roblox przed wyborem”; 18.12 Karol polecił, żeby w sklepie dało się już naprawdę kupić, więc od tego dnia w Roblox są karnety i paczki z cenami roboczymi — sekcja „W grze od 18.12”.

## W skrócie
- **Polecam wariant środkowy:**
  - 7 karnetów (Game Pass): STARTER 99, VIP 249, 2X EXP 299, AUTO PASS 249, 2X FISH 99, +2 PEN SLOTS 149, ULTIMATE 599;
  - 3 paczki Diamentów (Developer Product): 150 / 700 / 3 000 za 49 / 199 / 799 R$.
- **Żadnego losowania za Robuxy (D-015).** Z atrap wypadają:
  - 2X LUCK: kłóci się z D-283, gdzie szanse rzadkości zmienia tylko drzewko;
  - jajko w MEGA PACK: jajka są tylko za Rybki (D-086).
- **Rybek nie sprzedajemy za Robuxy.** Dzięki temu jajka, kuźnia, koło ocen i sakwa nie są „płatnymi przedmiotami losowymi” w rozumieniu zasad Roblox. Szanse i tak pokazujemy (D-052, D-283).
- **Sufit:** gracz z całym sklepem przechodzi grę ok. 2,5 raza szybciej. Strażników nie przeskakuje i nie ma niczego, czego nie zdobyłby darmowy gracz.

## W grze od 18.12 (agent Karola, robocze)
> [!success] Ceny przyjęte 19.12 (D-305)
> Karol: „Tak na ceny, jeżeli spełniają kryterium optymalizacji.” AUTO PASS 249 i Diamenty 49 / 199 / 799 spełniają; SKIP PASS podniesiony do 399 R$ (najmocniejszy przyspieszacz, godzina oszczędzonej gry kosztuje teraz tyle co przy AUTO PASS). Ikony w oknie zakupu Roblox ustawione 19.12.

Karol 18.12 wieczór: „Zaprojektuj i optymalizuj sklep roblox, tak aby faktycznie już można było w nim kupić fizycznie”. W oknie zostało tylko to, co po zakupie naprawdę działa; wariant z pytania 236 nadal czeka na wybór, ceny zmienia się w Creator Hub bez kodu.

| Pozycja | Rodzaj | Numer w Roblox | Cena | Co daje |
|---|---|---|---|---|
| AUTO PASS | Game Pass | 2130740975 | 249 R$ | AUTO w krainach: kot sam podchodzi do najbliższego potwora, walczy i idzie dalej (D-287, D-291) |
| SKIP PASS | Game Pass | 2128976976 | 399 R$ (do 19.12: 299) | SKIP w walkach krain: wynik od razu, bez oglądania walki (D-291) |
| Handful of Diamonds | Developer Product | 3747707587 | 49 R$ | 150 Diamentów |
| Bag of Diamonds | Developer Product | 3747707591 | 199 R$ | 700 Diamentów |
| Chest of Diamonds | Developer Product | 3747707592 | 799 R$ | 3 000 Diamentów |

- **Wypadły atrapy bez działania w grze:** STARTER, MEGA, VIP, 2X GOLD, 2X LUCK (kłóci się z D-283), PET STORAGE. Rybek dalej nie sprzedajemy (jajka, kuźnia i koło za Rybki byłyby wtedy płatnymi losowaniami).
- **SKIP PASS droższy od AUTO PASS:** pomijanie skraca grę mocniej niż auto-walka, która gra walki w normalnym tempie.
- **Diamenty a zasady Roblox:** drzewko ma węzeł LUCKY FIND (lepsze łupy), więc gracz z kraju z ograniczeniem płatnych losowań (`PolicyService`) dostaje zamiast okna zakupu odmowę; karnety są dla wszystkich.
- **Ikony** w oknie zakupu Roblox: od 19.12 własne (z plików `ShopIconGemsS/M/L`, `HexAutoFight`, `HexSkipFight` w `assets/processed`, ustawione przez Open Cloud ze Studio).
- **Technika:** `src/shared/SklepRobuxDane.luau` (oferta), `src/server/SklepRobux.server.luau` (jedyny `ProcessReceipt` w grze, numer zakupu w profilu gracza przed przyznaniem, zapis od razu), `src/server/Przepustki.server.luau` (karnety przy wejściu i po zakupie), `swiat/stan_gracza` (`Sygnaly/ZapiszTeraz`). Opis w [[Okno sklepu Robux (propozycja)]].

## Na czym opieram ceny
- **Tempo:** cel to ok. 6 h na trzy krainy (D-280). Testerzy przeszli je jednak w ok. 1,5 h (pytanie 232), więc gra jest dziś krótsza od celu. Każdy przyspieszacz skraca ją jeszcze bardziej — to główne ryzyko, niżej.
- **Diamenty** kupują tylko drzewko. Drzewko kosztuje 6,9–7,6 tys. Darmowy gracz zbiera za całą grę ok. 1 300 (D-278, W2), a potem ok. 190 na godzinę ([[Diamenty z walk — liczby (propozycja)]]).
  - Godzina gry to ok. 200 Diamentów, więc najmniejsza paczka (150 za 49 R$) to ok. 45 minut gry.
  - Największa paczka to ok. 40% drzewka. Większej nie dajemy: v5 pokazał, że 12 000 Diamentów nie ma na co wydać, a zasady UE zakazują namawiania do kupowania nadmiaru waluty ([[Retencja i monetyzacja — co wolno i co działa]]).
- **Rybki** (atrybut `Gold`, w grze „FISH”, D-146): gracz w modelu v5 kończy grę ze 170 tys. niewydanych Rybek. Paczka Rybek byłaby więc mało warta, a zamieniłaby wszystkie losowania za Rybki w płatne losowania.
- **Kim jest gracz:** głównie 9–15 lat (Roblox Select). Projektujemy tak, jakby kupował rodzic:
  - cena wprost na przycisku;
  - bez liczników czasu i bez ofert wyskakujących po przegranej;
  - bez „zapłać albo strać”.
- **Ile przyspiesza** (model v5 z 10.12, przed D-276 i D-280; przeliczone na dzisiejszej grze 16.12 w sekcji „Ile realnie daje każdy produkt (16.12)” niżej):
  - 2X EXP −40%;
  - AUTO PASS −21% (bez pomijania walk w auto, D-287);
  - pakiet startowy −15% (w v5 mocniejszy niż tutaj);
  - wszystko razem ok. −60%.

## Lista i ceny — trzy warianty
Ceny w Robuxach. **Typ:** GP to Game Pass (kupiony raz, działa na zawsze); DP to Developer Product (można kupować wiele razy).

| Produkt (nazwa w grze) | Co daje | Typ | Ostrożny | **Środkowy** | Agresywny | Uzasadnienie wobec tempa gry |
|---|---|---|---:|---:|---:|---|
| STARTER PACK (ONE TIME) | stała broń Rare klasy gracza z Lasu (poziom 5, ocena B) i Diamenty: 100 / **150** / 300; w agresywnym broń Epic | GP | 49 | **99** | 149 | pokazuje się dopiero po pierwszym wykuciu w poradniku; broń poniżej poziomu Strażnika Lasu, więc go nie przeskakuje (uwaga przy D-202) |
| VIP | +10% Rybek, +10% doświadczenia, +1 miejsce w zagrodzie, codziennie 20 Diamentów przy wejściu, napis VIP nad kotem | GP | 199 | **249** | 399 | samo +10% Rybek było za słabe na 299 (v5); dzienny prezent to powód powrotu |
| 2X EXP | podwójne doświadczenie z walk; od 2 poziomów nad niepokonanym Strażnikiem znika, jak zwykłe doświadczenie (v5) | GP | — | **299** | 449 | najmocniejszy przyspieszacz (−40%), stąd najwyższa cena; w ostrożnym go nie ma |
| AUTO PASS | auto-walka bez limitu serii; drzewko daje serię 20 po pierwszym Strażniku (D-287) | GP | 199 | **249** | 349 | na telefonie oszczędza klikanie setek walk; zasady z D-287 (bez pomijania, staje po przegranej i przy pełnym plecaku, nigdy na Strażnika) |
| 2X FISH (dawne 2X GOLD) | podwójne Rybki z walk (nie z zagrody i nie składniki) | GP | 79 | **99** | 149 | w v5 nie skraca gry; tani zakup pod impuls; jeśli po D-280 Rybki dalej się nie kończą — wycofać |
| +2 PEN SLOTS (dawne PET STORAGE) | +2 miejsca w zagrodzie (5 → 7) | GP | 99 | **149** | 199 | więcej dochodu z petów, także poza grą (D-286); bez wpływu na siłę w walce |
| ULTIMATE (dawne MEGA PACK) | VIP + 2X EXP + AUTO PASS w jednym (osobno 797) | GP | — | **599** | 899 | oferta dla tych, którzy i tak kupią dużo; bez jajka (D-015) |
| HANDFUL OF DIAMONDS | Diamenty: 100 / **150** / 200 | DP | 49 | **49** | 49 | ok. 45 min gry w Diamentach |
| BAG OF DIAMONDS | Diamenty: 450 / **700** / 1 000 | DP | 199 | **199** | 199 | w środkowym 3,5 Diamentu za 1 R$ (mała paczka 3,1, skrzynia 3,8) — większa paczka zawsze opłacalniejsza |
| CHEST OF DIAMONDS (BEST VALUE) | Diamenty: 1 800 / **3 000** / 4 500 | DP | 799 | **799** | 799 | ok. 40% drzewka; to samo, co Paweł miał w liczbach v5 (pytanie 208) |
| *(tylko agresywny)* PILE OF DIAMONDS | 7 000 Diamentów (całe drzewko) | DP | — | — | 1 199 | dla „wielorybów”; ryzyko: płacący omija całe drzewko |

**Warianty w jednym zdaniu:**
- **Ostrożny:** najmniej płacenia za przewagę (bez 2X EXP i ULTIMATE), mniejszy przychód. Dobry na start, jeśli boimy się, że gra jest za krótka.
- **Środkowy (polecam):** zgodny z liczbami v5 Pawła (pytanie 208); kto kupi wszystko, gra ok. 2,5 raza szybciej.
- **Agresywny:** wyższe ceny i paczka na całe drzewko. Największy przychód od nielicznych, ale gra z pełnym sklepem robi się bardzo krótka. Odmiana: VIP jako subskrypcja zamiast karnetu (od 49 R$ miesięcznie; korzyści bez poziomów, zasada Roblox).

## Zmiany wobec atrap w oknie
| Dziś (atrapa) | Propozycja | Dlaczego |
|---|---|---|
| STARTER PACK 99: „Sword, potions, 500 Diamonds” | STARTER PACK 99: stała broń Rare + 150 Diamentów | mikstur w grze nie ma; 500 Diamentów to ponad pół darmowej gry (v5) |
| MEGA PACK 399: „Legendary egg, 5K Diamonds, gold” | ULTIMATE 599: VIP + 2X EXP + AUTO PASS | jajko za Robuxy to płatne losowanie (D-015, D-086) |
| 2X GOLD 149 | 2X FISH 99 | waluta nazywa się Rybki (D-146); w v5 nie przyspiesza, więc taniej |
| 2X LUCK 149 | wypada; w to miejsce AUTO PASS 249 | D-283: szanse rzadkości zmienia tylko drzewko; płatny modyfikator szans wymaga pokazywania zmienionych szans |
| PET STORAGE 99 (+30 miejsc) | +2 PEN SLOTS 149 | zagroda ma 5 miejsc i to one dają dochód (D-286) |
| Diamenty 500 / 2 500 / 12 000 za 49 / 199 / 799 | 150 / 700 / 3 000 za 49 / 199 / 799 | drzewko to ok. 7 tys.; 12 000 nie ma na co wydać |
| — | nowy: 2X EXP 299 | propozycja v5 (pytanie 208) |

Kart karnetów robi się siedem zamiast czterech. Okno przewija się w pionie, nagłówki sekcji zostają (D-260).

## Ile realnie daje każdy produkt (16.12)
> [!info] Odpowiedź na pytanie Karola z 16.12: „Ile realnie dają te pakiety użytkownikowi”
> - Liczone na dzisiejszych plikach gry, po D-291 (pomijanie walk tylko za Robuxy).
> - Ceny z wariantu środkowego. Wariantu nie wybieram, to decyzja ludzi (pytanie 236).

**W skrócie:**
- W sam raz są AUTO PASS, STARTER i średnia paczka Diamentów.
- Za mocne wobec dzisiejszej długości gry są 2X EXP, SKIP PASS i ULTIMATE.
- Wszystko, co daje Rybki, jest dziś prawie bez wartości: gracz kończy grę z dwiema trzecimi Rybek niewydanych.

| Produkt (cena R$) | Co daje w liczbach | Oszczędzony czas: model 6,3 h → testerzy 1,5 h | R$ za 1 h oszczędzonego czasu | Ocena |
|---|---|---|---:|---|
| STARTER PACK (99) | Broń Rare z Lasu: przy poziomie 5 zadaje 57,8 obrażeń. To +31 % wobec zwykłej broni poziomu 5 z oceną C i niemal 3 razy tyle co broń startowa. Na poziomie 10 przewaga to +28 %. Bagno daje przedmioty od poziomu 11, więc broń pomaga głównie w Lesie. Do tego 150 Diamentów, czyli 10 poziomów węzłów w drzewku. | ok. −20 min (−5 %; widełki −14 do −35); Las z 62 do ok. 45 min → ok. −5 min | ok. 300 | **w sam raz** — dobry start w Lesie, nie przeskakuje Strażnika |
| VIP (249) | Rybki i doświadczenie +10 %. Szóste miejsce w zagrodzie: +0–1 000 Rybek na godzinę. 20 Diamentów dziennie, czyli ok. 6 min darmowej gry. | ok. −9 min (−2 %, w granicach szumu) → ok. −2 min | ponad 1 600 | **za słaby** — gracz praktycznie nic nie odczuwa |
| 2X EXP (299) | Walk w przejściu z 646 do 408 (−37 %). | −136 min (−35 %) → ok. −32 min, przejście w ok. 1 h | ok. 130 | **za mocny** wobec dzisiejszej długości gry |
| AUTO PASS (249) | Walki to 64 % czasu przejścia (244 z 381 min). Ok. 87 % z nich da się puścić w auto; ręcznie zostają pierwsze wygrane z nowym gatunkiem i Strażnicy. | −71 min (−19 %) → ok. −17 min; do tego ok. 3,5 h gry bez dotykania ekranu (u testerów ok. 50 min) | ok. 210 | **w sam raz** — najuczciwszy produkt: oszczędza klikanie, nie omija gry |
| 2X FISH (99) | Rybki z walk w przejściu: 193 tys. → 383 tys., czyli ok. +30 tys. na godzinę. Niewydanych zostaje 129 tys. → 316 tys. | ok. −1 min → 0 | — (nie skraca gry) | **za słaby** — Rybek i tak jest za dużo |
| +2 PEN SLOTS (149) | Zagroda z 5 do 7 miejsc.<br>• W grze: +0–380 Rybek na godzinę przy 4 jajkach z krainy, +300–1 900 przy 10.<br>• Za noc poza grą (połowa stawki, 4 h): +0–3 800 Rybek.<br>• W modelu cała zagroda daje w przejściu 16,8 tys. → 18,6 tys. (+11 %).<br>• Walki dają ok. 30 tys. Rybek na godzinę, więc dodatek to 1–6 % dochodu. | ok. −5 min (w granicach szumu) → ok. −1 min | — | **za słaby** |
| ULTIMATE (599) | VIP, 2X EXP i AUTO PASS razem. | −208 min (−54 %) → ok. −49 min, przejście w ok. 40 min | ok. 175 | **za mocny** |
| 150 Diamentów (49) | 10 najtańszych poziomów węzłów, czyli 2 % ceny całego drzewka (7 750). Darmowy gracz zbiera tyle w ok. 45 min. | ok. −5 min (w granicach szumu) → ok. −1 min | — | **za słaby** jako przyspieszacz; zostaje tani zakup pod impuls |
| 700 Diamentów (199) | 34 poziomy węzłów, czyli 9 % drzewka. Darmowy gracz zbiera tyle w ok. 3,5 h. | ok. −35 min (−9 %) → ok. −8 min | ok. 340 | **w sam raz** |
| 3 000 Diamentów (799) | 84 poziomy węzłów, czyli 39 % drzewka. Starcza na wszystkie 9 węzłów statystyk (2 850): STR i CON ok. +25 %, pozostałe statystyki ok. +10 %. Darmowy gracz zbiera tyle w ok. 15 h. | ok. −50 min (−13 %) → ok. −12 min | ok. 960 | **za słaby** — najgorsza cena za godzinę |
| SKIP PASS (nowy z D-291, cena niewybrana) | Pomija wszystkie walki z gatunkami już pokonanymi (Strażników nie). | −114 min (−29 %) → ok. −27 min | ok. 130 przy cenie 249 | **za mocny**, na równi z 2X EXP |

**Na czym liczone:**
- **Czas przejścia:**
  - Model przejścia na plikach gry (`swiat/przejscie_gry/dlugosc_z_plikow.py`) z silnikiem walki i logiką stanu gracza; typowy gracz, 42 symulowane przejścia na produkt (STARTER, VIP, 2X FISH, +2 PEN SLOTS, AUTO PASS, 150 Diamentów) albo 18 (pozostałe).
  - Punkt odniesienia: gracz bez zakupów, który po D-291 nie pomija walk — 381 min (Las 62, Bagno 129, Dżungla 185).
  - Do powtórzenia: `swiat/przejscie_gry/pakiety_sklepu.py`.
- **Pewne z danych:** stawki i szanse zagrody, mnożniki jajek, dochód poza grą (połowa stawki, 4 h), koszt drzewka (Warrior bez schowanych węzłów i bez AUTO FIGHT: 37 węzłów, 137 poziomów, 7 750 Diamentów), obrażenia broni startowej (wzór z plików kuźni).
- **Szacunek:**
  - Minuty są z modelu. Model gra ok. 4 razy wolniej niż testerzy, a tryb „pędem” (bez wykuwania) nie kończy gry nawet w 25 h. Dlatego czasy testerów to te same procenty przeliczone na 1,5 h.
  - Udział walk w auto (87 %) to szacunek.
  - Model nie zna nowej kuźni (D-283), gwiazdek petów (D-286), przyspieszenia z drzewka (D-291) ani wygasania 2X EXP przy Strażniku, więc 2X EXP może być w grze trochę słabszy.
  - W przejściu z 3 000 Diamentów model wydał tylko 2 260 z 4 188: zna starszą, mniejszą listę węzłów. Prawdziwy efekt paczki 3 000 może być większy.
  - Różnice poniżej ok. 10 min mieszczą się w szumie.
- **Darmowe pomijanie sprzed D-291** skracało grę o 13 % (−50 min). Pomijanie tylko za Robuxy wydłuża więc darmową grę o tyle samo, w stronę celu ok. 6 h (D-280).

**Wnioski pod optymalizację (D-280); wybór zostaje dla ludzi:**
- **Produkty na Rybki** (2X FISH, Rybki w VIP, +2 PEN SLOTS, a także dochód poza grą) **dziś prawie nic nie dają.** Gracz kończy przejście ze 129 tys. z 193 tys. Rybek niewydanych.
  - Albo D-280 najpierw dokłada wydatki na Rybki, które gracz odczuje,
  - albo te produkty trzeba przerobić albo wycofać (2X FISH już miał taką furtkę w tabeli wyżej).
- **2X EXP, SKIP PASS i ULTIMATE są za mocne przy dzisiejszej długości.** U testerów zrobiłyby z 1,5 h ok. 1 h, a z ULTIMATE ok. 40 min. Możliwości:
  - wstrzymać je, aż gra potrwa ok. 6 h;
  - osłabić 2X EXP do 1,5×;
  - wyceniać SKIP PASS wyżej niż AUTO PASS.
  - Sufit „ok. 2,5 raza szybciej” z części „W skrócie” zgadza się z modelem tylko dla gry ok. 6 h.
- **AUTO PASS** zostawić bez zmian: najlepszy uczciwy produkt.
- **VIP potrzebuje odczuwalnej korzyści.** Na przykład większy dzienny prezent Diamentów albo coś niezwiązanego z Rybkami. Inaczej zostaje sama naklejka.
- **Paczki Diamentów słabo rosną z ceną.** Za 3 000 Diamentów jedna oszczędzona godzina kosztuje prawie 3 razy więcej niż za 700. Możliwości:
  - mniejsza paczka za 799 R$;
  - drzewko z węzłami wartymi tej paczki;
  - zostawić 3 000 jako zakup dla kolekcjonerów drzewka.
- **STARTER zostaje:** wyraźny zastrzyk siły w Lesie za 99 R$.
- **Po każdej zmianie w D-280** przeliczyć tabelę skryptem `pakiety_sklepu.py`. Wtedy przy grze ok. 6 h minuty z modelu zaczną się zgadzać z testerami.

## Ryzyka
- **Gra za krótka na przyspieszacze.** Dziś trzy krainy to ok. 1,5 h u testerów. Z 2X EXP i AUTO PASS byłaby to niecała godzina, a krótka gra to słabe wskaźniki zaangażowania, z których korzysta algorytm Roblox.
  - Polecam: 2X EXP i ULTIMATE wystawić dopiero wtedy, gdy gra trzyma ok. 6 h (D-280) albo gdy wejdzie Pustynia (pytanie 232).
  - Reszta sklepu może iść od razu.
- **Płacenie za przewagę (pay-to-win).** Gra jest dla jednego gracza, bez PvP, więc nikt nie przegrywa z płacącym. Zostaje ryzyko, że płacący „przechodzi grę za pieniądze” i szybciej odchodzi.
  - Sufit ok. 2,5 raza szybciej i Strażnicy zawsze ręcznie (D-287) to trzymają w ryzach.
  - Przeciek unijnej ustawy (Digital Fairness Act) mówi o zakazie płacenia za przewagę u nieletnich. Wariant ostrożny jest na to najbezpieczniejszy.
- **Zasady Roblox o płatnych losowaniach.** Dopóki Rybek ani Diamentów nie da się zamienić na losowanie, nic w sklepie nim nie jest.
  - **Nie wdrażać wymiany Diamenty → Rybki z D-038.** Wtedy kupione Diamenty kupowałyby jajka, kuźnię i koło. To byłyby płatne losowania z obowiązkiem PolicyService (`ArePaidRandomItemsRestricted`) i osobnej ścieżki dla graczy z krajów z ograniczeniami.
  - Jeśli kiedyś sprzedamy Rybki, wszystkie okna losowań muszą to obsłużyć przed pierwszą sprzedażą.
- **Dzieci i rodzice:**
  - bez liczników „tylko teraz” i bez ofert po przegranej;
  - naklejki tylko prawdziwe (ONE TIME pilnuje serwer);
  - opis na karcie mówi dokładnie, co się dostaje.
- **Wykonanie (później, po wyborze; pliki Pawła `SklepRobuxDane.luau` i `SklepRobuxClient`):**
  - produkty w Creator Dashboard;
  - ceny w oknie z `GetProductInfoAsync` zamiast wpisanych na sztywno (ceny regionalne);
  - korzyści karnetów z jednego miejsca na serwerze (`UserOwnsGamePassAsync` przy wejściu i po zakupie);
  - Diamenty przez `ProcessReceipt` z zapisem, żeby zakup nie przepadł ani nie przyszedł dwa razy;
  - korzyści ULTIMATE liczone jako VIP + 2X EXP + AUTO bez podwajania.

## Zmienię zdanie, jeśli
- testerzy z 2X EXP nadal grają sporo po przejściu (drzewko, pety, Index) — wtedy 2X EXP od razu;
- pierwsze dane sprzedaży pokażą, że prawie nikt nie kupuje Diamentów, a VIP tak — wtedy VIP jako subskrypcja i mniejsze paczki.

Najtańszy test: wystawić wariant środkowy bez 2X EXP i ULTIMATE testerom (produkty jako atrapy z liczeniem kliknięć „kup”), potem dołożyć resztę.

## Powiązane
- [[Okno sklepu Robux (propozycja)]] · [[Balans v5 — gra na ok. 8 godzin (propozycja)]] · [[Diamenty z walk — liczby (propozycja)]] · [[Retencja i monetyzacja — co wolno i co działa]] · [[Kuźnia — składnik wybiera przedmiot (D-283)]] · [[Rejestr decyzji]] · [[Pytania otwarte]] · [[00 Start]]
