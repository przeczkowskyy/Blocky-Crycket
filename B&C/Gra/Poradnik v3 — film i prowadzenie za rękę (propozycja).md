---
status: propozycja
tags: [poradnik, pierwsze-minuty, retencja]
źródło: "Karol na czacie 2.01.2027: „zamiast tutorialu cutscenka po wyborze postaci z krótkim lore i co masz robić, tutorial jako filmik prowadzący gracza za rękę. Tutorial i to tepanie było niejasne dla ludzi. Tutorial powinien zawierać więcej naszych mechanik z gry, ale też żeby nie był za długi bardzo”; kształt, liczby i kolejność: agent"
---
# Poradnik v3 — film i prowadzenie za rękę (propozycja)

> [!info] W skrócie
> Po wyborze postaci gracz ogląda 20-sekundowy film z własnym kotem: o co chodzi i co będzie robić. Potem robi sam tylko pięć rzeczy, a kot biegnie do nich za królem. Ekran nigdzie nie gaśnie. Resztę mechanik widać w krótkim przelocie przez miasto, a każda tłumaczy się jednym zdaniem przy pierwszej wizycie.

## Dlaczego nie sam film
- **Film pokazuje, ale nie uczy.** Gracz zapamięta to, co sam zrobił.
- **Mamy na to liczbę.** Z pierwszej reklamy do pierwszej walki doszło 15 z 31 nowych graczy. Skrót startu z 1.01 nie ma jeszcze pomiaru.
- **Dzisiejszy poradnik ma 11 kroków** i między nimi gasi ekran i przenosi gracza. To właśnie „tepanie”, którego ludzie nie rozumieją.

## Film po wyborze postaci — wersja 2 (w budowie od 2.01.2027)
> [!quote] Karol, 2.01.2027, po obejrzeniu wersji 1
> „Naaah. Intro musi być bardziej kinowe. I nawiązywać do filmu komikwosego którego mamy na insta. jednak w tej cut scence nie pokazuj walk i innych mechanik bo to będzie w tutorialu.”

Film łączy się z pierwszym odcinkiem „Zero to Hero” z Instagrama ([[Seria z historią — Zamknięte bramy (propozycja)]]): te same rysunki, ten sam czarnoksiężnik, ten sam lektor. Kształt poniżej to propozycja agenta.

| Czas | Obraz | Napis na ekranie |
|---|---|---|
| 0–9 s | Strona komiksu w burzy: trzy kadry z filmu wskakują po kolei, kamera jedzie po papierze | ONE DARK NIGHT… · YOINK! · NO ONE DARED TO FOLLOW. |
| 9–17 s | Czwarty kadr jest żywy: kot gracza wchodzi do sali tronowej, najpierw w tuszu, potem wlewa się kolor | EXCEPT YOU. |
| 17–21 s | Czarnoksiężnik podnosi się z tronu, uderza kosturem, zielony błysk zalewa ekran | — |
| 21–27 s | Z portalu na rynek wypada ten sam kot, legendarna zbroja rozsypuje się na bruku, król prosi o pomoc | BACK TO LEVEL 1 |

- **Bez walk i mechanik** (walka, kucie, jajka, krainy) — to zostaje dla poradnika.
- Ostatnie ujęcie kończy się za plecami kota gracza, więc poradnik zaczyna się bez cięcia.

## Film po wyborze postaci — wersja 1 (odrzucona 2.01.2027)
| Czas | Obraz | Napis |
|---|---|---|
| 0–4 s | Rynek, król z kotką, cień czarodzieja ją porywa | An evil wizard stole my cat! |
| 4–8 s | Przelot nad pięcioma krainami, przed każdą zamknięta brama i Strażnik | 5 lands. 5 Guardians. |
| 8–15 s | Trzy szybkie ujęcia: walka, kucie u kowala, wyklucie peta | Fight. Forge. Hatch. |
| 15–20 s | Kamera wraca do kota gracza, król rzuca mu klucz | Your turn, hero! |

Film powstaje w silniku gry, z kotem i klasą gracza. Bez pliku wideo i bez nowych nagrań.

**Stan 2.01.2027:** wersja 1 była gotowa w Studio, wyłączona dla graczy; Karol ją odrzucił, zastępuje ją wersja 2. Dwie różnice: zamiast przelotu nad mapą są areny ze Strażnikami, a król nie rzuca klucza (klucz gracz dostaje od niego w poradniku).

## Pięć rzeczy, które gracz robi sam
1. **Walka ze slime'em** — pierwsza najpóźniej 45 s po wyborze postaci.
2. **Wykucie broni** u kowala.
3. **Druga walka** z nową bronią: widać, że ten sam kot bije mocniej. Tego dziś w poradniku nie ma.
4. **Jajko** i założenie peta.
5. **Pierwsza umiejętność** z drzewka.

Cel: całość do 4 minut razem z filmem.

## Zamiast teleportów
- Kamera pokazuje cel, król rusza, a kot biegnie za nim sam po świecącej ścieżce (3–5 s).
- Gracz może w każdej chwili przejąć sterowanie.
- Na dłuższych odcinkach kot biegnie szybciej. Bez czarnego ekranu.

## Reszta mechanik
- **Przelot przez miasto (10 s), po piątym kroku:** mag, biżuteria, questy, mistrz gier, pojedynki, ranking, portal. Przy każdym jeden napis.
- **Jedno zdanie i dłoń przy pierwszej wizycie** u maga, przy biżuterii, ulepszaniu, questach i mistrzu gier. Rybki na pierwszą próbę gracz dostaje dopiero tam.
- **Później, gdy jest powód:** łączenie petów (gdy są trzy takie same), portal (po pierwszym Strażniku), pojedynek (gdy w grze jest druga osoba).

## Koszt i ryzyko
- Przebudowa pakietów `swiat/poradnik` i `swiat/brama_klodka` oraz nowa scena filmu. To największa praca z całej listy uwag.
- Ryzyko: gracz w połowie starego poradnika musi przejść na nowy bez utraty postępu.
- **Pomiar:** do pierwszej walki dochodzą co najmniej dwie trzecie nowych graczy, a poradnik kończy co najmniej połowa.
- **Zmienię zdanie, jeśli** po samym skrócie startu z 1.01 dwie trzecie nowych graczy dojdzie do walki. Wtedy wystarczą film i bieg zamiast teleportów.

## Powiązane
- [[Poradnik v2 — przebieg Karola z 14.12 (propozycja)]] · [[Poradnik — pierwsze minuty gracza (propozycja)]] · [[Pytania otwarte]]
