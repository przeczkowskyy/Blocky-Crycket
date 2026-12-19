---
status: propozycja
tags: [gra, balans, ekonomia, tempo, symulacja]
gra: bc
źródło: "Karol 19.12.2026 („leć wszystko z listy”, lista optymalizacji D-280): tabela tempa gry po statystykach ×10. Liczby z modelu przejścia na plikach gry (swiat/przejscie_gry/dlugosc_z_plikow.py → balans_v5.py, każda walka z silnika tools/walka/silnik.py) z nakładką opisaną w sekcji „Założenia”. Agent Karola, 19.12.2026; bez zmian w plikach gry, bez Studio."
---
# Tempo gry po ×10 — tabela (propozycja)

> [!info] Co to jest
> Ile trwa przejście każdej krainy po statystykach ×10 (noc 18/19.12) i gdzie tempo odstaje od celu z D-280 w [[Rejestr decyzji]]: ok. 6 h na Las, Bagno i Dżunglę, czyli ok. 2 h na krainę. Pustynia (czwarta kraina, przedmioty Lv 31–40, D-299) jest policzona osobno. **Nic tu nie jest decyzją. Plików gry nie zmieniałem.** To symulacja, nie pomiar na graczach: mediana 30 graczy (po 10 na klasę).

## W skrócie
- **×10 nie zmieniło tempa.** Na starych założeniach modelu trzy krainy trwają 5,4 h, tyle samo co 14.12 przed skalą. Zmieniły się tylko liczby na ekranie.
- **Na zasadach z 16.12 czas zależy od stylu gracza.** Te zasady to: pomijanie walk tylko za Robuxy, tempo ×2 dopiero po Strażniku Bagna.
  - Gracz, który przed Strażnikiem dobija prawie do jego poziomu: trzy krainy w **6,9 h**.
  - Gracz, który idzie na Strażnika, gdy tylko ma szansę: trzy krainy w **4,6 h**.
  - Cel 6 h leży pomiędzy.
- **Skąd rozrzut:** z kutym sprzętem Strażnik Dżungli (Lv 45) pada na ok. 30. poziomie, a Strażnik Pustyni (Lv 65) na ok. 44. Pospieszny gracz omija wtedy dwie trzecie doświadczenia krainy. To pasuje do testerów, którzy 14–15.12 przeszli grę w 1–1,5 h.
- **Rybki niczego nie hamują.** Gracz wydaje od jednej czwartej do połowy tego, co zarabia, a po Dżungli ma ok. 130 tys. Rybek zapasu. Kuźnię hamują składniki, nie Rybki: wykucie 2,7 raza droższe w Dżungli nie zmienia czasu ani o minutę.
- **Najlepszy zestaw w symulacji:** próg poziomu przed walką ze Strażnikiem plus tempo ×2 po Strażniku Lasu. Oba style kończą wtedy trzy krainy w 5,8–6,3 h, a pospieszny gracz kończy Pustynię w ok. 1,9 h.

## 1. Tabela: typowy gracz po ×10, zasady z 16.12
Typowy gracz idzie na Strażnika najwcześniej 3 poziomy przed jego poziomem i bije potwory do 3 poziomów nad sobą. Rybki to atrybut Gold (D-146); w danych potworów nazywa się to „Złoto”.

| Kraina | Potwory (Strażnik) | Poziom gracza: start → koniec (1. próba Strażnika) | XP z walk | Walk (na poziom) | Walka: pokaz ×1 / w tempie gracza / cały cykl / z AUTO | Rybki z walk | Wydane: kuźnia / oceny / jajka | Zostaje po krainie | Czas krainy (walki + miasto) | Wobec 2 h |
|---|---|---|---|---|---|---|---|---|---|---|
| Las | Lv 1–9 (10) | 1 → 10 (9) | 6,4 tys. | 108 (12) | 18 s / 18 s (×1) / 31 s / ok. 25 s | 9,0 tys. | 2,3 tys. / 1,0 tys. / 1,2 tys. (49%) | 3,9 tys. | **82 min** (52 + 30) | −38 min |
| Bagno | Lv 10–24 (25) | 10 → 22 (22) | 79 tys. | 198 (16,5) | 21 s / 21 s (×1) / 33 s / ok. 27 s | 38 tys. | 10,3 tys. / 2,4 tys. / 3,0 tys. (41%) | 27 tys. | **149 min** (104 + 41) | +29 min |
| Dżungla | Lv 26–44 (45) | 22 → 42 (42) | 591 tys. | 336 (16,8) | 14 s / 8 s (×2) / 20 s / ok. 14 s | 145 tys. | 35,6 tys. / 1,5 tys. / 6,8 tys. (30%) | 132 tys. | **185 min** (114 + 69) | +65 min |
| **Trzy krainy** | | | 676 tys. | 642 | | 192 tys. | 64 tys. (33%) | | **6,9 h** (417 min) | **+55 min wobec 6 h** |
| Pustynia | Lv 45–64 (65) | 42 → 62 (62) | 1,69 mln | 356 (17,8) | 15 s / 5 s (×4) / 17 s / ok. 11 s | 225 tys. | 50 tys. / 0,8 tys. / 10,8 tys. (27%) | 288 tys. | **167 min** (103 + 63) | +47 min |
| **Cztery krainy** | | | | 1 017 | | | | | **9,8 h** | |

- **Kolumna „walka”:** pokaz ×1 to sama walka z silnika (wstęp, tury, finał). „W tempie gracza” to pokaz po przyspieszeniu z drzewka. Cały cykl to dodatkowo dojście do potwora (9 s) i karta wyniku (3 s).
- **AUTO** (AUTO PASS, D-303) walczy w tym samym tempie i nie pomija walk. Na zegarze daje najwyżej kilka sekund na walkę: dojście i kartę wyniku bez ręki gracza, szacunek ok. −6 s jak pakiet „auto” w [[Balans v5 — gra na ok. 8 godzin (propozycja)]]. AUTO zmienia to, że gracz nie musi stukać, a nie długość gry.
- **Przegrane** (w liczbie walk): Las ok. 20, Bagno ok. 37, Dżungla ok. 31, Pustynia ok. 52. Strażnik pada w 1.–2. próbie.
- **Zagroda petów** daje przez całą grę ok. 35 tys. Rybek, ok. 8% tego, co dają walki.
- **Diamenty:** ok. 1 900 zdobytych, ok. 1 700 wydanych na drzewko. Zakładam, że heksy tempa (60 + 120 + 200) gracz kupuje od razu po odblokowaniu; przy takim dochodzie to realne.
- **Czas na poziom** (z miastem): Las ok. 9 min, Bagno ok. 12 min, Dżungla ok. 9 min, Pustynia ok. 8 min. Najdłuższa przerwa bez awansu: 19 min.

## 2. Gracz pospieszny: idzie na Strażnika, gdy szacuje co najmniej 30% szansy
| Kraina | Poziom: start → koniec (1. próba) | Walk | XP z walk | Rybki z walk / wydane | Czas krainy |
|---|---|---|---|---|---|
| Las | 1 → 9 (8) | 95 | 5,4 tys. | 7,8 tys. / 4,1 tys. | 79 min |
| Bagno | 9 → 20 (19) | 150 | 57 tys. | 27 tys. / 12 tys. | 110 min |
| Dżungla | 20 → 31,5 (**30**, Strażnik Lv 45) | 152 | 195 tys. | 47 tys. / 22 tys. | **86 min** |
| **Trzy krainy** | | 397 | | | **4,6 h** (275 min) |
| Pustynia | 31,5 → 45 (**43,5**, Strażnik Lv 65) | 137 | 589 tys. | 77 tys. / 34 tys. | **74 min** |
| **Cztery krainy** | | 528 | | | **5,9 h** (rozrzut 4,1–11,7 h) |

## 3. Suma wobec 6 h
| Wariant | Trzy krainy | Pustynia | Cztery krainy | Rozrzut czterech krain |
|---|---|---|---|---|
| Stare założenia modelu: połowa znanych walk pominięta, ×2 od startu (punkt odniesienia) | 5,4 h | 2,7 h | 8,3 h | 7,5–12,1 h |
| Typowy, zasady z 16.12 | **6,9 h** | 2,8 h | 9,8 h | 8,5–11,9 h |
| Pospieszny, zasady z 16.12 | **4,6 h** | 1,2 h | 5,9 h | 4,1–11,7 h |
| Typowy z SKIP PASS (Robux) | 4,7 h | 2,3 h | 7,1 h | 6,5–10,0 h |
| Propozycja A1 (próg), pospieszny | 6,2 h | 1,9 h | 8,3 h | 7,6–10,8 h |
| Propozycje A1 + B (próg i ×2 po Lesie), pospieszny | **5,8 h** | 1,9 h | 7,9 h | 7,0–10,0 h |
| Propozycja B (×2 po Lesie), typowy | **6,3 h** | 2,8 h | 9,3 h | 8,1–12,1 h |

## 4. Założenia
- **Model** (narzędzie w repo): `swiat/przejscie_gry/dlugosc_z_plikow.py` czyta grę z plików, `balans_v5.py` gra za gracza, a każdą walkę liczy silnik `tools/walka/silnik.py` (×10 jest w silniku). Dane z plików gry przy każdym uruchomieniu:
  - krzywa doświadczenia 14 × L^2,2 (`tools/walka/tempo.py`); bohater: pula 300 + 50 na poziom, broń 80 + 10 na poziom, sprzęt ×2,5 (D-272);
  - potwory, poziomy zagród i łup z `swiat/{las,bagno,dzungla,pustynia}_pas_gra/zrodla/DanePotworow*.luau` i `przeciwnicy.py`;
  - koszty wykucia (100 / 250 / 450 / 650), koło ocen i łup składników z `swiat/kuznia/ustawienia.json`; jajka (300 / 750 / 1 700 / 2 700) i zagroda z `swiat/pety_proba`;
  - Diamenty 10 za poziom i 100 za Strażnika; heksy tempa i ich warunki z `src/shared/SkillTreeData.luau`.
- **Nakładka na model** (liczona w pamięci, bez zmian w repo; do wpisania na stałe — w „Do ustalenia”):
  1. katalogi przedmiotów (`swiat/postacie/bronie_klas_sklep.json` i stałe zbroi w `dlugosc_z_plikow.py`) są w dawnych punktach, więc model mnoży je ×10 — tak, jak od ×10 robi gra w `swiat/kowal_proba/dane.py`;
  2. D-291: darmowy gracz nie pomija walk (stary model pomijał połowę znanych);
  3. tempo z drzewka (D-292): Las i Bagno ×1, Dżungla ×2 (po Strażniku Bagna), Pustynia ×4 (×3 po Dżungli, ×4 od poziomu 40); gracz kupuje heks od razu;
  4. Pustynia jako czwarta kraina z plików gry: wykucie 650, przedmioty Lv 31–40, jajko 2 700.
- **Czas poza walką** to założenia modelu v5: dojście 9 s (rzadki potwór 15 s), karta wyniku 3 s, wizyta w mieście 40 s najwyżej co 5 min, wykucie 14 s, rolka koła 3 s, jajko 25 s, poznawanie krainy 5 min w Lesie i 2 min w pozostałych. **Miasto to 30–40% czasu gry i największa niepewność modelu.**
- **Gracz:** kuje wsad 8 składników, kręci oceny do S, kupuje 4 jajka na krainę, bije potwory, z którymi wygrywa co najmniej w 75%, drzewko kupuje od najtańszego heksa.
- **Czego model nie zna:**
  - biżuterii u maga (sakwy 120 / 300 / 550 / 900 Rybek), więc gracz w grze jest trochę silniejszy niż w modelu, czyli trochę szybszy;
  - enchantera, questów i mistrza gier (dodatkowe Diamenty i Rybki);
  - gwiazdek petów (D-286);
  - dokładnej kuźni D-283: model losuje rzadkość starą tabelą szczęścia, która daje rozkład podobny do dzisiejszych stałych 63,5 / 25 / 8,5 / 2,5 / 0,5%;
  - poradnika (poza 5 min poznawania Lasu) i kilku graczy na serwerze.
- **Model a testerzy:** przed ×10 model dawał ok. 5 h, a testerzy przeszli grę w 1–1,5 h. Profil pospieszny tłumaczy część tej różnicy (Strażnicy pokonywani dużo poniżej swojego poziomu). Reszta to prawdopodobnie krótszy czas w mieście, darmowe wtedy pomijanie walk i silniejszy wtedy poziom (przed D-272). Tego nie sprawdzałem osobno. Pewną liczbę da dopiero pomiar czasu krain u graczy.

## 5. Najsłabsze miejsca
1. **Dżungla i Pustynia: pospieszny gracz przelatuje.** Dżungla trwa wtedy 86 min zamiast 185, Pustynia 74 zamiast 167. Potworów Dżungli od ok. Lv 35 i Pustyni od ok. Lv 50 taki gracz w ogóle nie spotyka. Długość gry zależy od tego, kiedy gracz spróbuje Strażnika, i to jest dziś największa wada tempa.
2. **Bagno: najwięcej stukania.** Ok. 200 walk w tempie ×1, 33 s na walkę z dojściem, ok. 12 min na poziom (najwięcej w grze). Agent przy D-291 zapisał, że zmieni zdanie, jeśli gracze bez Robuxów odpadną w Bagnie. To jest to miejsce.
3. **Dżungla u typowego gracza trwa ok. 3 h** (cel 2 h): 336 walk i 590 tys. XP. Tempo ×2 skraca pokaz, ale walk jest najwięcej w grze.
4. **Rybki w nadmiarze:** po Dżungli ok. 130 tys., po Pustyni ok. 290 tys. niewydanych Rybek. Ceny kuźni, kół i jajek to wydatek, nie hamulec, więc nie nadają się do strojenia tempa.
5. **Las jest krótszy niż 2 h (ok. 80 min).** Zdanie agenta (D-114): to raczej dobrze, bo pierwsza sesja ma się kończyć sukcesem i nowym miejscem. Nie proponuję go wydłużać.
6. **Silniejsi Strażnicy zamiast progu grożą utknięciem.** Próba ze Strażnikami ×1,3 dała trzy krainy w 6,7 h, ale rozrzut czterech krain 5,6–18 h i Las 109 min: część graczy grzęźnie. Dlatego proponuję próg poziomu (A), a nie mocniejszych Strażników (F).

## 6. Propozycje zmian liczb
**A. Próg poziomu przed walką ze Strażnikiem** (zalecane). Poniżej progu arena pokazuje „REACH LEVEL 40”, jak heksy drzewka z warunkiem (`REQUIRES` w `SkillTreeData.luau`).
- Plik i pole: `swiat/{las,bagno,dzungla,pustynia}_pas_gra/zrodla/DanePotworow*.luau` → strefa `straznik`, nowe pole `poziomMin`. Do tego sprawdzenie w serwerze potworów (`swiat/las_potwory/zrodla/SerwerPotworow.server.luau`, wspólny dla krain) i dymek w kliencie. To kod, nie tylko liczba: ok. 1–2 h agenta z próbą Play.
- **A1:** Las 7, Bagno 20, Dżungla 40, Pustynia 55. Pospieszny: trzy krainy 4,6 → **6,2 h**, Pustynia 74 → 112 min, rozrzut czterech krain 4,1–11,7 → 7,6–10,8 h. Typowy prawie bez zmian, bo i tak czeka dłużej.
- **A2** (łagodniejszy): Bagno 17, Dżungla 37, Pustynia 57. Pospieszny: trzy krainy **5,9 h**, Dżungla 152 min zamiast 172.
- Uwaga: D-272 odrzuciło miękki próg doświadczenia z komunikatem „wykuj sprzęt”. Ten próg działa inaczej: nie zabiera doświadczenia, tylko nie wpuszcza na Strażnika za wcześnie, a sprzęt dalej jest potrzebny. Decyzja Karola.

**B. Tempo ×2 po Strażniku Lasu zamiast Bagna.**
- Plik i pole: `src/shared/SkillTreeData.luau` → `REQUIRES.Player_Speed2` (z `BOSS_BAGNA` na nowy warunek `PokonalStraznikaLasu`) i `PRICE.Player_Speed2` 60 → 40. Do końca Lasu gracz zdobywa ok. 200 Diamentów.
- Efekt: Bagno 149 → 111 min (typowy), trzy krainy 6,9 → **6,3 h**; razem z A1 (pospieszny) 6,2 → **5,8 h**.
- Uwaga: zmienia D-292. Karol 16.12 przesunął ×2 za Bagno („Przyspieszanie walk jest bardzo OP”). Propozycja dotyczy tylko ×2; ×3 i ×4 zostają, jak są.

**C. Rybki jako wydatek: droższe wykucie w Dżungli i Pustyni** (bez wpływu na tempo).
- Plik i pole: `swiat/kuznia/ustawienia.json` → `koszty.wykucie.dzungla` 450 → 1 200 i `koszty.wykucie.pustynia` 650 → 2 000.
- Efekt: czas bez zmian (sprawdzone: te same wykucia, ta sama minuta). Zapas Rybek po Dżungli 132 → 73 tys., po Pustyni 288 → 126 tys.
- Sens: Rybki zaczynają coś znaczyć przy kuźni, a zostaje zapas na łączenie petów (D-292) i sakwy. Pod same 6 h zmianę można odłożyć.

**D. Pustynia ok. 2 h zamiast 2,8 h**, jeśli nie będzie progu A.
- Pliki i pola: `swiat/pustynia_pas_gra/generuj_dane.py` i `DanePotworowPustyni.luau` → `poziomy` zagród (dziś 45–64, Strażnik 65).
- Efekt: tego wariantu nie liczyłem osobno. Z progiem 55 (A1) pospieszny gracz kończy Pustynię w ok. 1,9 h, więc prostsza droga to A1. Typowy gracz w modelu i tak dobija do 62. poziomu (ok. 2,8 h); z widocznym progiem prawdopodobnie spróbuje wcześniej. Plan Pustyni i tak ma poziomy 45–65 „do potwierdzenia” ([[Pustynia — plan krainy (propozycja)]]).

**E. Mniejszy łup składników** (sprawdzone, nie polecam).
- Plik i pole: `swiat/kuznia/ustawienia.json` → `lup.zwykly.max` 3 → 2.
- Efekt (pospieszny): trzy krainy 4,6 → 5,5 h, ale prawie cały przyrost idzie na Bagno (155 min), a Dżungla i Pustynia dalej przelatują (93 i 76 min). Rozrzut czterech krain sięga 13 h. Typowy bez zmian.

**F. Strażnicy ×1,3** (sprawdzone, nie polecam).
- Pliki i pola: statystyki Strażników w `tools/walka/dane_walki.json` (Las) i `swiat/{bagno,dzungla,pustynia}_pas_gra/przeciwnicy.py`.
- Efekt (pospieszny): trzy krainy 6,7 h, ale rozrzut czterech krain 5,6–18 h i Las 109 min (punkt 6 w „Najsłabszych miejscach”).

## Do ustalenia
- Karol: A1 czy A2 (czy w ogóle próg), B (zmiana D-292), C (teraz czy później).
- Nakładkę z „Założeń” (×10 katalogów, D-291, tempo z drzewka, Pustynia) wpisać na stałe do `swiat/przejscie_gry/dlugosc_z_plikow.py`, żeby każdy mógł powtórzyć te liczby jednym poleceniem.
- Zmierzyć czas krain u prawdziwych graczy: moment pokonania każdego Strażnika i poziom w tej chwili. Bez tego model zgaduje styl gracza, a to on decyduje o długości gry.

## Powiązane
- [[Rejestr decyzji]] (D-272, D-280, D-283, D-291, D-292, D-299, D-303)
- [[Balans v5 — gra na ok. 8 godzin (propozycja)]] — model, na którym stoi ta tabela
- [[Sklep za Robuxy — lista i ceny (propozycja)]] — ile przyspieszają produkty (liczone przed ×10)
- [[Auto-walka (D-287)]], [[Drzewko umiejętności postaci]], [[Kuźnia — składnik wybiera przedmiot (D-283)]], [[Diamenty z walk — liczby (propozycja)]], [[Pety]], [[Biżuteria — szkatułki, lista i łączenie duplikatów]]
- [[Walka v2 — silnik, klasy i umiejętności]] — co zmieniło ×10
- [[Pytania otwarte]], [[Zadania]], [[Dziennik zmian]]
