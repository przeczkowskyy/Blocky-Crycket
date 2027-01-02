---
status: propozycja
tags: [gra, mechanika]
---
# Arena (PvP)

> [!info] Co jest zdecydowane
> Pojedynki graczy, tablica honoru i nagrody tygodnia: **D-373** (Paweł, 1.01.2027). Liczby w tej notatce i wszystko niżej, poza zasadami z D-373, to propozycje.

## Pojedynki i tablica honoru (D-373) — w Studio od 2027-01-01, przed publikacją
- **Wyzwanie:** podejdź do gracza i naciśnij E. Drugi gracz ma 15 sekund na odpowiedź. Po dwóch odmowach jest 5 minut przerwy.
- **Walka:** liczy ją serwer, obaj widzą to samo na losowej arenie krainy. Gdy miałaby trwać ponad minutę, obaj biją tyle samo razy mocniej, więc szanse się nie zmieniają.
- **Rybki:** wygrana jak 3 zwykłe walki, przegrana jak 1. Najwyżej 20 płatnych walk dziennie.
- **Punkty:** wygrana 5–35 (za silniejszego więcej), przegrana zabiera ćwierć tego, co zyskał rywal. Poniżej zera się nie spada. Z tą samą osobą liczą się 3 walki dziennie.
- **Tydzień:** od poniedziałku 00:00 UTC. Nagrodę odbiera się w oknie HALL OF HONOR przy tablicy w miasteczku.

| Miejsce | Co najmniej punktów | Diamenty | Rybki (ile zwykłych walk) | Losowe legendarne pety | Przedmiot co najmniej |
|---|---|---|---|---|---|
| 1 | 100 | 500 | 150 | 3 | Legendary |
| 2 | 100 | 300 | 100 | 2 | Epic |
| 3 | 100 | 200 | 75 | 1 | Epic |
| 4–10 | 50 | 120 | 50 | – | Epic |
| 11–50 | 20 | 80 | 30 | – | Rare |
| 51–100 | 1 | 50 | 20 | – | – |
| 101–500 | 1 | 30 | 12 | – | – |
| 500+ | 1 | 15 | 6 | – | – |

- Kto ma wysokie miejsce, ale za mało punktów, dostaje nagrodę z niższego progu. Dzięki temu przy kilku graczach pierwsze miejsce nie jest za jedną wygraną.
- Trzech najlepszych ma numer przy nicku nad głową. Nad tablicą wisi szyld RANKING, widoczny z daleka jak DICE i ENCHANT.
- **Niesprawdzone:** pojedynek dwóch prawdziwych osób i zapis rankingu na żywym serwerze.
- **Kod:** `src/server/Pojedynki.server.luau`, `src/shared/PojedynkiDane.luau` (wszystkie liczby), `src/client/PojedynkiClient.client.luau`.

## Starsze pomysły (propozycje)

- Pomysł z późniejszej specyfikacji: dynamiczne pojedynki z innymi graczami i komiksowe dymki obrażeń („BAM!”, „POW!”, „CRIT!”).

## Ręczna walka turowa — pomysł Karola 2026-12-25 (propozycja)
- Zwykłe potwory biją się jak dziś. W lochach, PvP i walkach gildii ruchy kota wybiera gracz.
- Propozycja agenta, jak to wygląda na telefonie: w swojej turze gracz wybiera cios, umiejętność albo obronę. Ma na to ok. 8 sekund, potem kot wybiera sam. „Obrona” byłaby nowym ruchem, silnik go nie ma.
- Propozycja agenta na start PvP: walka z zapisanym kotem innego gracza, którym kieruje gra. Działa także wtedy, gdy w grze jest mało osób.
- Kiedy i od czego zacząć: [[Pytania otwarte]], pytanie 291.
- **Karol 2027-01-02** (czat, pytanie 291): wybieranie przycisków w walce uważa za zbędne i męczące dla gracza, choć część graczy o to prosiła. Walka zostaje automatyczna, ręcznej nie budujemy.
- **Karol 2026-12-30** (odpowiedź dla gracza, który zapytał o PvP): PvP dojdzie, gdy dodamy gildie. Do tego potrzeba więcej graczy.
- Ten sam gracz zapytał o grę we dwoje i troje. To jego pomysł, nikt go jeszcze nie ocenił.
- **Drugi gracz spoza zespołu, 2026-12-31**, po ostatnim bossie: chce grać z innymi, „coś jak bitwa, żeby zobaczyć, kto jest silniejszy”.

## Prosta arena przed gildiami — propozycja agenta 2026-12-31
- **Walka:** kot gracza kontra zapisany kot innego gracza o podobnej sile. Obydwoma kieruje gra, więc przeciwnik nie musi być w grze.
- **Po co:** to cel po ostatnim bossie i odpowiedź na pytanie „kto jest silniejszy”. Działa także przy kilku graczach.
- **Zakres pierwszej wersji:** kilka walk dziennie, ranking tygodnia, nagroda w wyglądzie, bez przewagi w walce i bez strat dla zaatakowanego.
- **Co już jest:** silnik walki liczony na serwerze, zapis statystyk i ekwipunku, areny krain. **Czego brakuje:** zapisu kopii kota do wspólnej puli, doboru przeciwnika, rankingu i okna.
- **Ryzyko:** walka gracz na gracza nie była sprawdzana pod kątem równowagi klas. To trzeba policzyć przed budową.
- Pytanie 304 rozstrzygnęło D-373: najpierw pojedynki graczy, którzy są w grze. Walka z zapisanym kotem zostaje na później.
