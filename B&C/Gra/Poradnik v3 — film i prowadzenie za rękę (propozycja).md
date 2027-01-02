---
status: propozycja
tags: [poradnik, pierwsze-minuty, retencja]
źródło: "Karol na czacie 2.01.2027: „zamiast tutorialu cutscenka po wyborze postaci z krótkim lore i co masz robić, tutorial jako filmik prowadzący gracza za rękę. Tutorial i to tepanie było niejasne dla ludzi. Tutorial powinien zawierać więcej naszych mechanik z gry, ale też żeby nie był za długi bardzo”; kształt, liczby i kolejność: agent"
---
# Poradnik v3 — film i prowadzenie za rękę (propozycja)

> [!info] W skrócie
> Po wyborze postaci gracz ogląda 34-sekundowy film z własnym kotem: kto porwał kotkę króla i po co gracz rusza w drogę. Można go pominąć. Potem robi sam tylko pięć rzeczy, a kot biegnie do nich za królem. Ekran nigdzie nie gaśnie. Resztę mechanik widać w krótkim przelocie przez miasto, a każda tłumaczy się jednym zdaniem przy pierwszej wizycie.

## Dlaczego nie sam film
- **Film pokazuje, ale nie uczy.** Gracz zapamięta to, co sam zrobił.
- **Mamy na to liczbę.** Z pierwszej reklamy do pierwszej walki doszło 15 z 31 nowych graczy. Skrót startu z 1.01 nie ma jeszcze pomiaru.
- **Dzisiejszy poradnik ma 11 kroków** i między nimi gasi ekran i przenosi gracza. To właśnie „tepanie”, którego ludzie nie rozumieją.

## Film po wyborze postaci — wersja 2 (do oceny od 2.01.2027)
> [!quote] Karol, 2.01.2027, po obejrzeniu wersji 1
> „Naaah. Intro musi być bardziej kinowe. I nawiązywać do filmu komikwosego którego mamy na insta. jednak w tej cut scence nie pokazuj walk i innych mechanik bo to będzie w tutorialu.”

Film łączy się z pierwszym odcinkiem „Zero to Hero” z Instagrama ([[Seria z historią — Zamknięte bramy (propozycja)]]): te same rysunki, ten sam czarnoksiężnik, ten sam lektor i ta sama muzyka. Kształt poniżej to propozycja agenta.

| Czas | Obraz | Napis na ekranie |
|---|---|---|
| 0–10 s | Strona komiksu w burzy: czarnoksiężnik porywa kotkę, król płacze, nikt nie ma odwagi iść do zamku. Kamera jeździ po papierze, postacie i chmury się ruszają | ONE DARK NIGHT… · YOINK! · MY CAT!!! · NO ONE DARED TO FOLLOW. |
| 10–15 s | Czwarty kadr jest żywy. Kamera wpada do środka: kot gracza w legendarnej zbroi podnosi miecz | …EXCEPT YOU. · THE KINGDOM'S BEST HERO |
| 15–19 s | Kotka w klatce, a obok czarnoksiężnik na tronie śmieje się i uderza kosturem | THE DARK SORCERER |
| 19–24 s | Pod bohaterem otwiera się zielony portal. Spada, a zbroja i poziomy lecą z niego po kolei | IT DID NOT GO WELL. · LEVEL 100 → LEVEL 1 |
| 24–29 s | Ląduje na rynku bez niczego, zbroja rozsypuje się po bruku, zapłakany król prosi o pomoc | BACK TO LEVEL 1 · PLEASE… SAVE MY CAT! |
| 29–34 s | Kot marszczy brwi, wskazuje na zamkniętą bramę, a kamera siada za jego plecami | SAVE THE KING'S CAT! |

- **Bez walk i mechanik** (walka, kucie, jajka, krainy) — to zostaje dla poradnika.
- Film kończy się na żywym kocie gracza, więc poradnik zaczyna się bez cięcia.
- **SKIP od drugiej sekundy:** przycisk, spacja, Enter albo B na padzie.
- **Kto go zobaczy:** nowy gracz, raz, zaraz po PLAY na wyborze postaci. Pierwszy obraz pojawia się po 0,3 s, a po filmie od razu rusza poradnik. Gdy film nie może ruszyć, po 4 s gra zaczyna się bez niego.
- **Sprawdzone w Studio:** cały przebieg na komputerze i na ekranie wielkości telefonu, przerwanie w każdym ujęciu (kamera, światło, okna i muzyka wracają), siedem ras kota. Próba do powtarzania: `swiat/poradnik/testy/proba_filmu.py`.
- **Nie sprawdzone:** prawdziwy telefon.
- **Dla graczy wyłączony.** Ścieżka z lektorem jest gotowa, ale nie jest wgrana do Roblox. Włączenie i wgranie dopiero po zgodzie Karola.

## Film po wyborze postaci — wersja 1 (odrzucona 2.01.2027)
| Czas | Obraz | Napis |
|---|---|---|
| 0–4 s | Rynek, król z kotką, cień czarodzieja ją porywa | An evil wizard stole my cat! |
| 4–8 s | Przelot nad pięcioma krainami, przed każdą zamknięta brama i Strażnik | 5 lands. 5 Guardians. |
| 8–15 s | Trzy szybkie ujęcia: walka, kucie u kowala, wyklucie peta | Fight. Forge. Hatch. |
| 15–20 s | Kamera wraca do kota gracza, król rzuca mu klucz | Your turn, hero! |

Film powstaje w silniku gry, z kotem i klasą gracza. Bez pliku wideo i bez nowych nagrań.

**Stan 2.01.2027:** wersja 1 była gotowa w Studio, wyłączona dla graczy; Karol ją odrzucił i zastąpiła ją wersja 2. Dwie różnice: zamiast przelotu nad mapą są areny ze Strażnikami, a król nie rzuca klucza (klucz gracz dostaje od niego w poradniku).

## Pięć rzeczy, które gracz robi sam
1. **Walka ze slime'em** — pierwsza najpóźniej 45 s po wyborze postaci.
2. **Wykucie broni** u kowala.
3. **Druga walka** z nową bronią: widać, że ten sam kot bije mocniej. Tego dziś w poradniku nie ma.
4. **Jajko** i założenie peta.
5. **Pierwsza umiejętność** z drzewka.

Cel: całość do 4 minut razem z filmem.

**Stan 2.01.2027 wieczorem:** pięć kroków jest gotowych w Studio. Gracze ich nie widzą, czekają na ocenę Karola.
- **Kolejność:** król i brama → pierwsza walka → wykucie broni → druga walka → jajko i pet → pierwsza umiejętność → przelot przez miasto → pożegnanie króla.
- **Czas** (próba na symulowanym telefonie, dotyk): pierwsza walka 22 s po wyborze postaci, a całość z filmem 3 min 38 s.
- **Długość walk:** serwer liczy 12 możliwych przebiegów i bierze wygrany z dużym zapasem życia, za pierwszym razem ok. 18 s, za drugim najkrótszy. Ciosy, życie i łup są prawdziwe. Po poradniku walki losują się jak dawniej.
- **Waluta:** gracz dostaje 400 Rybek na broń i jajko, a na koniec zaczyna od 0 Rybek i 0 Diamentów (D-330).
- **Sprawdzone w Play:** symulowany telefon (28 z 28 punktów), komputer, stary zapis, ponowne wejście do gry, gracz bez ruchu, ekran startu, scenka króla i film otwarcia. Konsola bez błędów.
- **Nie sprawdzone:** prawdziwy telefon i prawdziwi nowi gracze.

## Zamiast teleportów
- Król rusza, a kot biegnie za nim sam (3–7 s). U góry i u dołu są wtedy czarne pasy jak w filmie, a przyciski znikają.
- Na tych odcinkach kot biegnie szybciej niż zwykle. Sterowanie wraca do gracza u celu.
- Jedno przeniesienie zostało na samym początku: pod zasłoną gracz staje przy królu.
- **Inaczej niż w pierwszym planie:** nie ma świecącej ścieżki i nie można przejąć sterowania w połowie biegu. Biegi są na to za krótkie.

## Reszta mechanik
- **Przelot przez miasto (10 s), po piątym kroku** (gotowy): kowal, mag, portal, mistrz gier i karczmarz. Przy każdym jeden napis.
- **Jedno zdanie i dłoń przy pierwszej wizycie** u maga, przy biżuterii, ulepszaniu, questach i mistrzu gier. Rybki na pierwszą próbę gracz dostaje dopiero tam. To drugi etap, jeszcze niezrobiony.
- **Później, gdy jest powód:** łączenie petów (gdy są trzy takie same), portal (po pierwszym Strażniku), pojedynek (gdy w grze jest druga osoba).

## Koszt i ryzyko
- Przebudowa pakietów `swiat/poradnik` i `swiat/brama_klodka` oraz nowa scena filmu. To największa praca z całej listy uwag.
- Ryzyko: gracz w połowie starego poradnika musi przejść na nowy bez utraty postępu.
- **Pomiar:** do pierwszej walki dochodzą co najmniej dwie trzecie nowych graczy, a poradnik kończy co najmniej połowa.
- **Zmienię zdanie, jeśli** po samym skrócie startu z 1.01 dwie trzecie nowych graczy dojdzie do walki. Wtedy wystarczą film i bieg zamiast teleportów.

## Powiązane
- [[Poradnik v2 — przebieg Karola z 14.12 (propozycja)]] · [[Poradnik — pierwsze minuty gracza (propozycja)]] · [[Pytania otwarte]]
