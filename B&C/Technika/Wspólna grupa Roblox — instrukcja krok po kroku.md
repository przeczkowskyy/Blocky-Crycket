---
status: propozycja
tags: [technika, roblox, wydanie]
---
# Wspólna grupa Roblox — instrukcja krok po kroku

Dla Karola i Pawła, na 27.12.2026 rano. Cel: CatCraftia należy do grupy, a obaj mają w niej prawa. Kierunek jest ustalony od listopada (D-044), grupę zakłada Paweł ([[Pytania otwarte]] #31).

## Zanim zaczniecie
- **Przeniesienia nie da się cofnąć.** Gra nie wróci na prywatne konto. Kolejne przeniesienie jest możliwe najwcześniej po 30 dniach.
- **Zróbcie to przed otwarciem gry.** Przy przenoszeniu gra staje się prywatna i wyłączają się serwery. Dziś nikomu to nie przeszkodzi, po premierze wyrzuciłoby graczy.
- **Link i numer gry zostają te same.**
- **Właściciel grupy ma ostatnie słowo** o grze i pieniądzach. Roblox nie rozstrzyga sporów w grupie.

## Ustalcie między sobą
1. Jak dzielicie Robuxy (procent dla każdego).
2. Jak nazywa się grupa. Konta marketingowe mają nazwę „Blocky Crycket Studio” (D-318), więc ta sama nazwa pasuje.

## Krok 1. Paweł: konto
1. Potwierdzony adres e-mail i włączona weryfikacja dwuetapowa.
2. Sprawdzenie wieku (i tak jest potrzebne do otwarcia gry).
3. Co najmniej 100 Robuxów na koncie, tyle kosztuje grupa.

## Krok 2. Paweł: grupa
1. Wejdź na create.roblox.com.
2. Lewy górny róg, przełącznik konta → **plus** → **Create Group**.
3. Wgraj logo, wpisz nazwę, kliknij **Purchase**.

## Krok 3. Karol: wejście do grupy
1. Karol dołącza do grupy.
2. Paweł tworzy rolę „Partner” i włącza jej wszystkie prawa: edycję gier i zasobów, publikowanie, testowanie, statystyki, produkty za Robuxy, przychody i wypłaty, zarządzanie rolami.
3. Paweł nadaje Karolowi tę rolę. Karol też musi mieć włączoną weryfikację dwuetapową, bez niej części praw nie da się nadać.

## Krok 4. Agent: kopia i przerwa w pracach
1. Agent Karola zapisuje w Studio aktualną wersję i sprawdza, że wszystko jest na GitHubie.
2. Obaj i obaj agenci wychodzą ze Studio. Zmiany zrobione w trakcie przenoszenia przepadają.

## Krok 5. Paweł: przeniesienie
1. create.roblox.com → **Creations** → CatCraftia → **Publish Settings** → **Game details**.
2. **Initiate ownership transfer** → przeczytaj **Transfer Details** → **Next**.
3. Wybierz grupę, wpisz nazwę gry, kliknij **Initiate transfer**.
4. Otwórz prośbę po stronie grupy (powiadomienie albo strona gry) i kliknij **Accept transfer**.
5. Zwykle trwa to kilka minut. Gdy pojawi się „Failed to initiate transfer”, nie próbujcie w kółko, tylko zróbcie zrzut dla agenta.

## Krok 6. Agent: sprawdzenie po przeniesieniu
- [x] Studio otwiera grę z konta Karola i pozwala publikować. (27.12)
- [x] Modele, ikony i tekstury się wczytują. (27.12)
- [ ] Muzyka i dźwięki grają. W razie ciszy trzeba dać grze dostęp do nich jeszcze raz.
- [ ] Produkty i przepustki są w sklepie, ceny się zgadzają.
- [x] Zapis gracza sprzed przeniesienia wczytuje się po przeniesieniu. (27.12)
- [ ] Zmieniają się prawa do panelu admina: w grupie zależą od rangi. W wersji dla graczy panelu i tak nie ma.

## Krok 7. Dalej do premiery
1. Karol: gra na telefonie i jeden prawdziwy zakup za Robuxy.
2. Paweł: ocena treści gry (Publish settings → Content ratings → **Get a rating**). Lepiej po przeniesieniu, bo nie wiadomo, czy ocena przechodzi razem z grą.
3. Po „OK” Karola gra staje się publiczna (Publish settings → Manage Audience → **Public**).

## Pieniądze
- Robuxy sprzed przeniesienia zostają na koncie Pawła, późniejsze idą do grupy.
- Podział ustawia się w grupie: **Finances** → **Payouts** → stały podział w procentach.
- Nowa grupa nie wypłaca od razu. Dokładnego terminu Roblox nie podaje, twórcy na forum piszą o co najmniej dwóch tygodniach.

## Czego nie wiemy na pewno
- Dokumentacja Robloxa nie mówi wprost, co się dzieje z przepustkami, produktami, zapisami graczy, oceną treści i reklamami. Twórcy na forum piszą, że przechodzi wszystko poza animacjami, a dźwiękom trzeba dać dostęp. Dlatego jest krok 6.
- Wgrane animacje po przeniesieniu przestają działać. Nas to nie dotyczy, bo ruch kotów i potworów w grze jest zapisany w danych (`src/shared/KlipyKota`, `swiat/test_walki2/zrodla/Klipy.luau`).

## Źródła (czytane 26.12.2026)
- Dokumentacja Robloxa: [przeniesienie gry](https://create.roblox.com/docs/projects/game-ownership-transfer), [grupy](https://create.roblox.com/docs/en-us/projects/groups), [prywatność zasobów](https://create.roblox.com/docs/en-us/projects/assets/privacy)
- Forum Robloxa: [ogłoszenie o przenoszeniu](https://devforum.roblox.com/t/transfer-experiences-to-groups-track-group-activity/3299360), [co przechodzi, a co nie](https://devforum.roblox.com/t/limited-availability-transfer-your-experience-to-your-group/2567881), [nie ma drogi powrotnej na konto](https://devforum.roblox.com/t/feedback-on-experience-ownership-transfer/4316500), [relacja twórcy](https://devforum.roblox.com/t/when-you-transfer-a-game-to-a-group-what-assets-does-it-transfer-over/3334767), [wypłaty w młodej grupie](https://devforum.roblox.com/t/group-payouts-locked-for-28-days/4057122)

Zob. [[Zadania]], [[Pytania otwarte]].
