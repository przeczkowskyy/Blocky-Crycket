---
status: propozycja
tags: [gra, monetyzacja, sklep, robux, ekonomia]
gra: bc
źródło: "D-288 (Karol 16.12.2026, pytanie 217 wariant a): agent rozpisuje listę produktów i ceny w Robuxach pod obecną ekonomię, Karol i Paweł wybierają. Liczby czasu gry z modelu balansu v5 (10.12). Agent Karola, 16.12.2026; bez zmian w kodzie i bez produktów w Roblox."
---
# Sklep za Robuxy — lista i ceny (propozycja)

> [!info] Co to jest
> Propozycja listy i cen do okna sklepu ([[Okno sklepu Robux (propozycja)]], wygląd przyjęty w D-260). Dziś w grze są atrapy z makiety. **Nic tu nie jest decyzją** — Karol i Paweł wybierają wariant (pytanie 236 w [[Pytania otwarte]]). Przed wyborem nic nie wgrywamy do Roblox (D-288).

## W skrócie
- **Polecam wariant środkowy:**
  - 7 karnetów (Game Pass): STARTER 99, VIP 249, 2X EXP 299, AUTO PASS 249, 2X FISH 99, +2 PEN SLOTS 149, ULTIMATE 599;
  - 3 paczki Diamentów (Developer Product): 150 / 700 / 3 000 za 49 / 199 / 799 R$.
- **Żadnego losowania za Robuxy (D-015).** Z atrap wypadają:
  - 2X LUCK: kłóci się z D-283, gdzie szanse rzadkości zmienia tylko drzewko;
  - jajko w MEGA PACK: jajka są tylko za Rybki (D-086).
- **Rybek nie sprzedajemy za Robuxy.** Dzięki temu jajka, kuźnia, koło ocen i sakwa nie są „płatnymi przedmiotami losowymi” w rozumieniu zasad Roblox. Szanse i tak pokazujemy (D-052, D-283).
- **Sufit:** gracz z całym sklepem przechodzi grę ok. 2,5 raza szybciej. Strażników nie przeskakuje i nie ma niczego, czego nie zdobyłby darmowy gracz.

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
- **Ile przyspiesza** (model v5 z 10.12, przed D-276 i D-280 — do przeliczenia przy optymalizacji):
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
