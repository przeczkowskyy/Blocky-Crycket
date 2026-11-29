---
status: propozycja
tags: [gra, balans, walka, trening, przedmioty]
źródło: "polecenie Pawła w Claude Code 2026-11-29 wieczorem"
---
# Balans v4 — Pancerz, trening i Strażnicy (propozycja)

> [!info] W skrócie
> - Paweł 29.11: „nic się prawie nie bije, a ma się strasznie dużo zdrowia… bossowi walę chore obrażenia, a on mi prawie nic… nie chcemy graczowi zabrać możliwości grindowania… może przeciwników zeskalować”.
> - Policzone na silniku walki (port Pythona, te same wzory co gra): wrażenie jest prawdziwe i ma trzy przyczyny — Pancerz, pasmo treningu i strojenie Strażnika pod gracza bez treningu.
> - Propozycja: trening nigdy nie staje, ale ponad pasmo poziomu działa słabiej; Strażnik strojony pod gracza wytrenowanego; Pancerz w procentach; broń z własnym przedziałem obrażeń.
> - Nic z tej notatki nie jest w grze. Skrypty prób: `tools/balans_proby/`.

## Co pokazały liczby (Wojownik, 10. poziom, Strażnik Gaju, 300 walk)
| Profil gracza | Życie | Pancerz | Cios gracza: surowy → po Pancerzu Strażnika | Cios Strażnika: surowy → po Pancerzu gracza | Zwykłych ciosów do wygranej: gracz / Strażnik | Wygrane |
|---|---|---|---|---|---|---|
| bez treningu | 869 | 69 | 79 → 22 (1% życia Strażnika) | 83 → 21 (2% życia gracza) | 73 / 42 | 45% |
| trening do limitu (2 × poziom na statystykę) | 1087 | 114 | 95 → 38 (2%) | 83 → 21 (2%) | 42 / 52 | 100% |
| 40 punktów ponad limit | 1524 | 204 | 127 → 70 (4%) | 83 → 21 (1%) | 23 / 73 | 100% |
| jak profil Pawła (+70 na statystykę) | 1634 | 226 | 135 → 78 (5%) | 83 → 21 (1%) | 21 / 79 | 100% |

Trzy wnioski:
1. **Pancerz jest „pełny” od początku.** Pancerz odejmuje od ciosu stałą liczbę, ale najwyżej 75%. Już gracz bez treningu dobija do tego sufitu, więc Strażnik zawsze bije za 25% swojego ciosu, a każdy kolejny punkt Pancerza nic nie daje. Stąd „on mi prawie nic”.
2. **Zwykły cios to 1–2% życia.** Obie strony stoją na suficie redukcji, więc walka to 40–70 małych ciosów i kilka umiejętności. Stąd „mało się bije, dużo zdrowia”.
3. **Sam trening do limitu wygrywa grę.** Strażnik jest strojony pod gracza bez treningu (45%). Limit z D-165 pozwala dołożyć po 20 punktów do każdej z sześciu statystyk — to prawie drugie tyle, ile gracz ma z poziomów — i szansa skacze do 98–100%. Sprzęt i sklep nie mają już czego dodać.

## Propozycja
1. **Trening bez ściany.** Tempo treningu zawsze to samo (bez „10 razy wolniej”). Punkty do pasma 2 × poziom działają w pełni, punkty ponad pasmo coraz słabiej (w próbie: nadwyżka podniesiona do potęgi 0,5 — 40 punktów ponad pasmo działa jak 6). Gracz może grindować bez końca i liczba zawsze rośnie, ale AFK nie zastępuje gry. Pasmo rośnie z poziomem i po pokonaniu Strażnika.
2. **Strażnik jako egzamin.** Strojony pod gracza wytrenowanego do pasma, nie pod gołego: w próbie życie × 1,55 i cios × 1,4.
3. **Pancerz w procentach.** Redukcja = Pancerz / (Pancerz + 13 × poziom atakującego), najwyżej 60%. Każdy punkt coś daje, nic się nie zatyka.
4. **Broń z własnym przedziałem obrażeń** (niżej).
5. **Nie skalować potworów do siły gracza.** Gdyby potwór rósł razem z graczem, trening przestałby cokolwiek znaczyć — to gorsze niż dzisiejszy limit.

### Wynik próby (10. poziom, Strażnik Gaju, 200 walk na pole; dziś → propozycja)
| Profil | Wojownik | Zwiadowca | Mag |
|---|---|---|---|
| bez treningu | 46% → 0% | 49% → 0% | 45% → 0% |
| trening do pasma | 100% → 62% | 98% → 60% | 100% → 60% |
| 40 punktów ponad pasmo | 100% → 86% | 100% → 78% | 100% → 76% |
| jak profil Pawła (+70) | 100% → 86% | 100% → 81% | 100% → 81% |

Walka trwa jak dziś (ok. 25–30 tur, 40–47 s). Krótsze walki z większymi ciosami (życie obu stron × 0,55: 11–15 tur, 20–26 s) są możliwe, ale rozjeżdżają klasy (Zwiadowca 46%, pozostali 56%) — wymagają osobnego strojenia.

Gracz bez treningu nie przejdzie Strażnika — to celowe: trening do pasma trwa ok. 9 minut na wszystkie statystyki, a sprzęt i pet dokładają resztę. Zwykłych potworów próba nie zmienia.

## Broń z przedziałem obrażeń
Paweł 29.11: „żeby broń miała przedział damage'a… broń może bić od 3 do 10, a inna od 5 do 6. Żeby to RNG jakoś rozbudować”.
- Dziś każdy cios ma ten sam rozrzut ±10% (silnik: `rozrzut_min` 0,9, `rozrzut_zakres` 0,2), a broń tylko dodaje „Damage +N” do wzoru poziomu.
- Propozycja: broń ma własny rozrzut — **pewna** ±5%, **zwykła** ±15%, **dzika** ±40% (dzika z o 5% wyższą średnią, żeby ryzyko się opłacało). Silnik używa tego samego rzutu co dziś, więc wzorce zgodności się nie zmieniają.
- Najtańsza droga przez istniejące tory: nowy modyfikator `rozrzut` w `tools/walka/dane_walki.json` i pasywki broni, które przedmiot kowala już umie nieść (pole `pasywki`).
- W opisie przedmiotu jest od 29.11 wiersz „Hit 61–75” (dzisiejszy rozrzut ±10%, poziom gracza i premia broni) — plik `src/client/PodpowiedzPrzedmiotu.luau`. Po zmianie silnika ten wiersz pokaże przedział broni.

## Zdanie agenta (D-114)
Zgadzam się z diagnozą Pawła i z tym, że grind ma zostać. Nie zgadzam się ze skalowaniem przeciwników do gracza (punkt 5). Wzorów silnika, stanu gracza i kowala nie zmieniałem: mają lustra w Pythonie i wzorce zgodności, a liczby broni i zestawów ma i tak przeliczyć zadanie „Balans 29.11” po stronie Karola — dwie równoległe zmiany tych samych liczb by się rozjechały. Zmienię zdanie, jeśli symulator przejścia Karola (`swiat/przejscie_gry/symulacja_przejscia.py`) pokaże, że z propozycją typowy gracz utyka na Strażniku częściej niż w 10% przypadków.

## Czego ta notatka nie rozstrzyga
- Liczb dla Bagna i Dżungli, ceny sprzętu i wpływu petów — to rachunek symulatora przejścia.
- Czy pasmo ma rosnąć po Strażniku (propozycja z [[Tempo gry — trening, klucze i bossowie (propozycja)]]).

Powiązane: [[Pytania otwarte]] (125, 126, 135), [[Rejestr decyzji]] (D-165, D-184, D-185), [[Walka v2 — silnik, klasy i umiejętności]], [[Przedmioty — pula Lv 1–10, 5 na slot (propozycja)]].
