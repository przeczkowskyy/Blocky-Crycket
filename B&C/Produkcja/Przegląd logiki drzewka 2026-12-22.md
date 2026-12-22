---
status: propozycja
tags: [produkcja, drzewko, balans, propozycja]
---
# Przegląd logiki drzewka 2026-12-22

Polecenie Karola (22.12, czat): „przeglądnij jeszcze logikę drzewka i jego komponentów. Wydaje mi się teraz mało urozmaicone, a bloki statystyk w drzewku dają to samo”. Dane: `src/shared/SkillTreeData.luau`, `src/server/SkillTree.server.luau`, symulator walki (`tools/walka/silnik.py`, potwory czterech krain, 60–150 walk na pole). Pytanie do decyzji: 273 w [[Pytania otwarte]].

> [!done] Zdecydowane i wykonane 22.12.2026
> Karol wybrał wariant (a), czyli krok 1 i 2 (D-320). Są w grze; stan i końcowe liczby: [[Okno drzewka umiejętności]], sekcja „Stan implementacji”. Krok 3 (wybór ścieżki) czeka na opinie testerów. Reszta notatki opisuje stan sprzed zmiany.

## Co wyszło
1. **Bloki statystyk naprawdę dają to samo.** Każdy z sześciu heksów pierwszego pierścienia daje +10 punktów za poziom. Opisane „+2%” zaczyna się liczyć dopiero wtedy, gdy 10% bazy przekroczy 50 punktów: STR i CON około 35–50 poziomu, reszta między 45 a 145. W czterech otwartych krainach gracz tego prawie nie zobaczy.
2. **STR II i CON II są gorszym zakupem niż pierwsze.** Do ok. 22–32 poziomu dają te same +10 za poziom, a kosztują 375 Diamentów zamiast 225.
3. **ALL STATS bije wszystko.** Za 450 Diamentów daje 10–13 punktów procentowych wygranych, a pojedyncza statystyka za 225–375 daje 1–4.
4. **Premia słabnie z każdą krainą.** Stałe +50 punktów to dużo w Lesie i prawie nic na Pustyni (STR I: Las +7, Pustynia +1,5 u Wojownika).
5. **Sześć umiejętności i pasywek prawie nic nie zmienia** (druga w slocie obok głównej umiejętności): TOXIC STACKS 0,0; BARRIER −0,7; FOCUSED MAGIC +0,5; HUNTER'S EYE +0,9; STONE SKIN +1,2; FOCUS +1,3. Dobre dają 5–8.
6. **Do Strażnika Dżungli gracz ma jeden slot**, więc przez trzy krainy każda kupiona pasywka jest bezużyteczna: walka z samą pasywką to 16–26% wygranych, z atakiem 55–61%.
7. **Nie ma żadnego wyboru.** Wybór specjalizacji (D-054) nie istnieje, więc dwaj Wojownicy kończą z identycznym drzewkiem. Gałąź dochodu to pięć heksów „więcej Rybek albo XP”.
8. Poziomy 1–5 głównych umiejętności działają bardzo dobrze (+12–17 punktów) i to dziś najlepszy zakup w drzewku.

## Propozycja (nie w grze)
Plansze: `assets/makiety/drzewko-rozne-heksy/plansza_1.jpg` (teraz i propozycja) i `plansza_2.jpg` (heksy klas, wybór ścieżki). Miejsca heksów, ceny, ikony gałęzi i zapisy graczy bez zmian: kto kupił poziomy, ma je dalej, zmienia się tylko działanie. Silnik walki zna wszystkie te premie, nie trzeba go ruszać.

### Krok 1: dziewięć różnych heksów walki
Zysk = punkty procentowe wygranych za 5/5, średnio z czterech krain (Wojownik / Zwiadowca / Mag).

| Heks dziś | Propozycja | Za poziom | Zysk 5/5 |
|---|---|---|---|
| STR I | BIG PAWS (Mag: SPELL POWER) | zwykłe ciosy +3% (Mag: umiejętności +3%) | 4,8 / 4,6 / 2,8 |
| CON I | BIG HEART | życie +2% | 5,5 / 5,2 / 5,9 |
| INT I | IRON GUARD / DEADLY AIM / MANA SPARK | blok +1,2% / obrażenia krytyka +5% / mana na start +5 | 5,3 / 5,1 / 3,9 |
| DEX I | QUICK FEET | unik +1% | 2,9 / 4,8 / 2,9 |
| ARM I | THICK FUR | Pancerz +5% | 5,9 / 2,8 / 3,1 |
| LUCK I | LUCKY CLAW | szansa na krytyk +1,5% | 4,1 / 4,4 / 3,1 |
| STR II (LV 15) | ARMOR BREAK / QUICK DRAW / CHEAP SPELLS | Pancerz wroga −3% / mana na start +8 / koszt many −2% | 2,5 / ok. 2 / 3,6 |
| CON II (LV 15) | NINE LIVES | raz na walkę, poniżej 35% życia: leczenie +2% życia | 3,7 / 3,9 / 4,1 |
| ALL STATS (LV 30) | bez zmian | +1% do wszystkich, co najmniej +10 | bez zmian |

Całe drzewko walki na maksa daje dziś 13–17 punktów, w propozycji 26–30, bo premie nie słabną w późnych krainach. Kosztuje ok. 2850 Diamentów, a gracz po czterech krainach zebrał ok. 1050, więc w praktyce różnica to kilka punktów. Do pilnowania w symulacji długości gry (cel ok. 8 h).

### Krok 2: naprawa martwych umiejętności i slot wcześniej
- TOXIC STACKS, BARRIER, FOCUSED MAGIC, HUNTER'S EYE, STONE SKIN i FOCUS dostają mocniejsze liczby, tak żeby każda dawała co najmniej 4 punkty jako druga w slocie.
- SKILL SLOT II po Strażniku Bagna zamiast Dżungli (dopuszczone w notatce przy D-292 „jeśli testy pokażą nudę”).

### Krok 3: wybór ścieżki od poziomu 20 (D-054)
Jeden z dwóch heksów, zmiana za Diamenty: Wojownik BERSERKER albo PALADIN, Zwiadowca ASSASSIN albo RANGER, Mag PYROMANCER albo ARCHMAGE. Pierwsze liczby w symulatorze: 5–11 punktów, do wyrównania.

## Zdanie agenta (D-114)
Zgadzam się z Karolem, dane to potwierdzają. Polecam krok 1 i 2 od razu: największa zmiana w odczuciu przy małym ryzyku, bo zapisy i silnik zostają. Krok 3 osobno, po pierwszych opiniach testerów, bo wymaga nowego elementu okna. Zmienię zdanie, jeśli testerzy powiedzą, że wolą proste „+STR”, które widać w statystykach postaci (dziś okno ekwipunku pokazuje premię z drzewka przy statystyce; po zmianie premie walki trzeba tam dopisać osobno).

## Powiązane
- [[Drzewko umiejętności postaci]] · [[Okno drzewka umiejętności]] · [[Audyt drzewka umiejętności 2026-12-14]] · [[Pytania otwarte]] · [[00 Start]]
