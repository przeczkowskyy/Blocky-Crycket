---
status: propozycja
tags: [produkcja, wydanie, optymalizacja, premiera]
źródło: "Karol 25.12.2026, czat: „Przed ostateczną publikacją zrobimy sobie jeszcze jedną wielką grand optymalizację i zobaczymy ostatecznie na grę”; „jutro byśmy wypuścili już ostateczną wersję dla wszystkich graczy z kampanią reklamową w Roblox… Ten przegląd zrobimy zaraz, jak agent Pawła i ty skończycie ostatecznie prace”"
---
# Wielki przegląd przed premierą (propozycja)

> [!info] W skrócie
> Jedna lista od dzisiejszej wersji dla testerów (25.12) do premiery dla wszystkich (26.12). Kolejność jest od Karola, zakres sprawdzania i godziny proponuje agent.

## Kolejność
1. **Dziś:** wersja dla testerów. Bez niej nie zmierzymy gry na prawdziwym telefonie.
2. **Koniec prac:** agent Pawła i agent Karola wypychają to, co skończone. Propozycja agenta: od 18:00 nic nowego w grze, tylko poprawki błędów.
3. **Wielki przegląd** (tabela niżej) i poprawki.
4. **Karol ogląda grę** na telefonie i komputerze.
5. **26.12:** ostateczna publikacja → gra publiczna → wejście z telefonu na koncie spoza zespołu → linki do twórców → po kilku godzinach bez poważnych błędów reklama.

## Co sprawdzam
| Obszar | Co | Stan |
|---|---|---|
| Wejście do gry | czas ładowania, co wczytuje się na ekranie ładowania, ile danych dostaje każdy gracz | **zrobione 25.12:** ekran ładowania 4,2 s zamiast 13,1 s i zamyka się przy 100%, nie przy 46% ([[Ekran ładowania]]); zostaje pomiar na telefonach testerów |
| Płynność i pamięć | klatki na sekundę, pamięć i liczba trójkątów w mieście, krainach i walce; po 24–25.12 doszło dużo nowych modeli | czeka na Studio |
| Pierwsze 10 minut | nowy gracz od wyboru kota do pierwszego peta, na telefonie i komputerze | samouczek 22 na 22 w Studio (25.12); zostaje próba na telefonie |
| Zapis | wyjście i powrót, szybki powrót, drugie urządzenie | wyjście, powrót i awaria zapisu sprawdzone w Studio (25.12); szybki powrót poprawiony: gra czeka na zapis zamiast pokazywać wybór klasy ([[Ekran ładowania]]); zostaje drugie urządzenie |
| Sklep za Robuxy | każdy produkt daje to, co obiecuje; losowania zgodne z zasadami Roblox | sprawdzone w kodzie: jajko za Robuxy nie ma ukrytej litości, a sklep pyta Roblox o zakaz losowań w kraju gracza; próba zakupów czeka na Studio |
| Sześć krain | walki, Strażnicy, jajka, wykuwanie i sety każdej krainy | próba walk 111 na 111 i kuźnia 15 na 15 (25.12); pełna próba krain w dużej regresji |
| Oszukiwanie | czy gracz może wysłać serwerowi coś, za co dostanie nagrodę albo zepsuje grę innym | **przejrzane 25.12:** cały kod serwera, który przyjmuje polecenia od gracza. Dziura jedna: wyjście i powrót odnawiały darmowy rzut u Mistrza Gier — poprawione |
| Panel admina | kto go widzi | **sprawdzone 25.12:** dwa konta (właściciel gry i konto z komputera Karola). Zalecenie agenta: wyciąć go z wersji na premierę |
| Błędy | konsola serwera i gracza po całej regresji | czeka na Studio |
| Tempo i ceny | czy nowe bronie, tarcze, pety i sety z 24–25.12 nie rozjechały balansu | w kolejce |

## Do załatwienia przez ludzi dziś
Terminy i wymagania z dokumentacji Roblox, stan na 18.12.2026: [publikowanie gier](https://create.roblox.com/docs/production/publishing/publish-games-and-places), [Ads Manager](https://create.roblox.com/docs/production/promotion/ads-manager), [Kids i Select](https://create.roblox.com/docs/production/publishing/kids-and-select).

- **Sprawdzony wiek i ocena treści (Paweł).** Konto właściciela musi mieć sprawdzony wiek. Przy publikacji Roblox pyta, czy gra ma treści z ograniczeniem wieku. Po odpowiedzi „No” gra otwiera się dla graczy 16+ ze sprawdzonym wiekiem.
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
