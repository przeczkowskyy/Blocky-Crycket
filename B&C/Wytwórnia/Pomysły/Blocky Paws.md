---
status: propozycja
typ: pomysł-gry
gra: Blocky Paws
etap: prototyp
zdanie: "Uliczny kot schodzi do kanałów, zbiera łup i włóczką przerabia zwykły miecz na legendę."
ocena_agenta: 
werdykt_agenta: 
ocena_karol: 
ocena_pawel: 
d1: 
d7: 
sesja_min: 
ccu: 
miejsce: https://www.roblox.com/games/113355812229244/BlockyPaws
tags: [wytwórnia, pomysł]
---
# Blocky Paws

**Zlecenie Karola (30.12.2026, czat):** „to jest nasza nowa gra (…), na którym będziemy tutaj pracować”. Grę zaczął Paweł. Rozwiązania opisane niżej to propozycja agenta, dopóki Karol albo Paweł w nie nie zagra i ich nie przyjmie.

## W skrócie
- **Co to jest:** gra akcji z łupem w stylu Path of Exile, z kotami i pikselami. Widok z góry, telefon i komputer.
- **Co już działa:** zaułek, lekcja na dachu, trzy poziomy kanałów z bossami, przedmioty, włóczki, drzewko, umiejętności, zadania, sprzedawanie, zapis.
- **Gdzie jest:** miejsce w grupie studia, wersja 24 opublikowana 30.12.2026 o 15:40. Gra jest prywatna.
- **Kod:** osobne repozytorium Pawła `przeczkowskyy/RobloxPOE`, folder `gra/`.

## Jak się w to gra
1. Kot budzi się w zaułku z jednym mieczem. Stary kot **Grandpa Mog** opowiada, jak Król Szczurów ukradł Wielki Kłębek.
2. Mog zabiera kota na **dach z wielką plandeką**. Lekcja ma 11 kroków: chodzenie, cios, przewrót, szczury, hełm, włóczka, umiejętność, klasa i osiłek na koniec. Można ją pominąć i do niej wrócić.
3. Z zaułka schodzi się do **kanałów**. Mapa odsłania się dopiero tam, gdzie kot był.

| Poziom | Boss | Co jest obok głównej drogi |
|---|---|---|
| The Old Drain | Gnaw the Digger, wyskakuje spod ziemi | gniazda szczurów, skrzynie, zadanie |
| Flooded Halls | Big Gloop, wielki szlam | ukryte przejście z tajną skrzynią, lampa Finna |
| Rat King's Court | The Rat King, trzy fazy walki | łup za całą krainę |

## Ulepszanie: dwa rodzaje włóczki
- **Zwykła włóczka** podnosi rzadkość i daje losowe ulepszenie. Tak było u Pawła i tak zostaje.
- **Włóczka stylu** też podnosi rzadkość, ale z góry wiadomo, co da. Jest ich sześć: Ember (ogień), Frost (zimno), Storm (błyskawica), Lucky (szczęście), Swift (szybkość) i Iron (obrażenia albo pancerz).
- **Dwa ograniczenia:** najwyżej dwie włóczki stylu na przedmiot, a z potworów wypadają kilka razy rzadziej niż niebieska.
- **Dlaczego limit:** bez niego gracz odkładałby same pewne włóczki i losowe przestałyby cokolwiek znaczyć. Z limitem dwa miejsca się planuje, a trzy zostają na szczęście.

## Zmiany z 30.12.2026
- **Ekran:** na komputerze widać więcej mapy, a ikony są mniejsze. Telefon ma osobny układ przycisków.
- **Szybkość ataku** jest podstawową cechą każdej broni: sztylet bije szybko i lekko, młot wolno i mocno.
- **Sprzedawanie:** ok. 20% ceny ze sklepu, zaznaczanie całej rzadkości jednym kliknięciem, cofnięcie pomyłki.
- **Drzewko:** po najechaniu widać krótką scenkę, co robi dane pole. Strzałka „GOOD PICK” podpowiada, dokąd iść.
- **Zapis postępu** z ochroną przed graniem na dwóch serwerach naraz.
- **Strona gry:** nowa ikona, okładka i cztery miniatury, złożone z modeli z gry.

## Co zmierzono
| Pomiar | Wynik |
|---|---|
| Czas jednej klatki w kanałach na komputerze Karola | 3,6 ms |
| Dodatkowa pamięć | ok. 90 MB |
| Gnaw, bot na 7. poziomie, startowy miecz, bez uników | 27 s, 2 mikstury |
| Big Gloop, bot na 14. poziomie | 39 s, bez mikstur |
| The Rat King, bot na 20. poziomie | 47 s, 4 mikstury |

Pełny zestaw testów gry przeszedł bez błędów. Po nim wzmocniono bossów i skrócono jeden napis.

## Czego jeszcze nie wiadomo
- **Prawdziwy telefon.** Gra rysuje każdy piksel sama, więc na słabym telefonie może być wolna. Sprawdzony jest tylko układ ekranu.
- **Zapis na serwerze Robloxa.** Testy przeszły na udawanym magazynie. Trzeba wejść do gry, coś zdobyć, wyjść i wrócić.
- **Oszukiwanie.** Walka i łup liczą się na urządzeniu gracza. Przed handlem albo rankingiem trzeba to przenieść na serwer.
- **Czy to bawi człowieka.** Trudność ustawiono na bocie.

## Ryzyko
- **Każdy gra sam.** Nie widać innych kotów, a na Robloxie gry rosną przez granie ze znajomymi.
- **Wierne POE już stoi puste:** „Path Of Pixels” miało 29.12 ok. 220 graczy przy 97% dobrych ocen ([[Kocie zaklęcia]]). Musi nas odróżniać coś więcej niż koty.
- **Drzewko ma 378 pól**, a kot kończy kanały z ok. 20 punktami. Dokładanie pól ma sens dopiero po drugiej krainie.

## Pomysły na dalej (💡 propozycje agenta)
1. **Kanały we dwoje do czterech.** Największa zmiana dla liczby graczy i najdroższa, więc po pierwszych testach.
2. **Włóczka widoczna na broni:** owinięta rękojeść w kolorze ognia albo lodu. Inni od razu widzą, co masz.
3. **Kot z kanałów wraca z trofeum:** korona Króla Szczurów stoi potem w zaułku.
4. **Powtarzanie kanałów z utrudnieniem**, na przykład „szczury wybuchają, ale łupu jest dwa razy więcej”.

## Zobacz też
- [[Kocie zaklęcia]] — wcześniejszy pomysł na grę w tym stylu, składanie zaklęć z klejnotów
- [[Coś w stylu POE]]
