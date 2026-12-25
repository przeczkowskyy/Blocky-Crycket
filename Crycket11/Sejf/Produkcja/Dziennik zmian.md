---
status: polecenie
tags: [produkcja, dziennik]
---
# Dziennik zmian

Najnowsze na górze: data, kto, co się zmieniło.

## 2026-12-25 · Claude Code u Pawła (plac z klocków w pixel arcie, na próbę)
- **Polecenie Pawła:** „zrób jeszcze połączenie klocków i pixelartu”.
- **Jest:** czwarty wygląd placu, w grze jako MIX i na razie widoczny po wejściu. Wszystko zbudowane z klocków, a każda ścianka klocka ma skórę z pikseli. Ziemia jest płaska, prawdziwe wypustki mają dachy, szyldy, bramy i pomnik. Miejsca i kolizje bez zmian. W Studio klawisz L przechodzi przez MIX, BRICKS, PIXEL i CANDY. Porównanie z tych samych miejsc: [[Styl i grafika]].
- **Pliki:** `wspolne/Mieszanka.luau` (biblioteka), `wspolne/LobbyMieszany.luau` (plac), `wspolne/MieszankaAtlas.luau` i obraz C11AMix (robi je `narzedzia/mieszanka_atlas.py`), wiersz w `wspolne/Plac.luau`.
- **Przy okazji:** siła bramkarza nie prześwituje już przez sklepy, widać ją z placu tylko w przejściu na łąkę (`klient/init.client.luau`).
- **Pomiar:** ok. 178 tys. trójkątów (liczone poza Studio), w Play 276 części i 45 klatek na sekundę przy obciążonym komputerze, tyle samo co pozostałe wyglądy w tych warunkach.
- **Sprawdzone w Play:** start, sklepy, pomnik, zagroda z 15 zwierzakami od małych po kolosalnego, trening, przezroczystość budynków zasłaniających kotka, powrót na plac po przesunięciu świata, najmniejszy telefon w symulatorze (667 × 375). Konsola bez błędów.
- **Nie sprawdzone:** prawdziwy telefon, drugi gracz, zakupy w sklepach w tym wyglądzie (kod sklepów jest wspólny i się nie zmienił).
- **Wady:** sprzedawcy, zwierzaki i boiska zostały gładkie. Na telefonie licznik monet zasłania część szyldu GOALS.

## 2026-12-25 · Claude Code u Pawła (głowa kotka na pierwszej arenie)
- **Uwaga Pawła:** przed pierwszym strzałem na pierwszej arenie widać głowę kotka.
- **Przyczyna:** bramkarze i obrońcy z drugiej i trzeciej areny byli za daleko, żeby gra ich ustawiła. Zostawali w środku świata, a to miejsce leży na murawie przed bramką pierwszej areny.
- **Poprawka:** każdy raz staje na swoim miejscu, choćby był daleko, a przed pierwszą pozą czeka głęboko pod ziemią. Pliki: `klient/init.client.luau`, `wspolne/Postac.luau`.
- **Sprawdzone w Play:** na starej wersji głowa leży przed bramką, na nowej jej nie ma, a wszyscy bramkarze i obrońcy stoją na swoich arenach.

## 2026-12-25 · Claude Code u Pawła (plac startowy w pixel arcie, na próbę)
- **Polecenie Pawła:** ten sam plac w pixel arcie, żeby porównać z klockami.
- **Jest:** trzeci wygląd placu. Miejsca i kolizje bez zmian. W Studio klawisz L albo przycisk LOOK przechodzi po kolei przez PIXEL, CANDY i BRICKS, po wejściu widać PIXEL.
- **Pliki:** `wspolne/Piksele.luau` (biblioteka), `wspolne/LobbyPiksele.luau` (plac), `wspolne/PikseleAtlas.luau` i obraz C11APixel (robi je `narzedzia/piksele_atlas.py`). `wspolne/Plac.luau` ma teraz listę wyglądów, nowy to jeden wiersz.
- **Pomiar:** PIXEL jest najlżejszy, ok. 88 tys. trójkątów. Cukierkowy ma ok. 237 tys., klocki ok. 347 tys. (liczone poza Studio).
- **Sprawdzone w Play:** wszystkie trzy wyglądy, zagroda z 18 zwierzakami, sklepy, trening, notatnik, jeden skill, przejście na łąkę i powrót, przesunięcie świata, symulator telefonu Galaxy A16. Konsola bez błędów.
- **Nie sprawdzone:** prawdziwy telefon, drugi gracz, pierwsze wczytanie obrazka na wolnym łączu.
- **Wady:** ostra granica z gładką łąką, a zwierzaki, sprzedawcy i bramka treningowa zostały gładkie.

## 2026-12-25 · Claude Code u Pawła (plac startowy z klocków, na próbę)
- **Polecenie Pawła:** jedna strefa na próbę w klockowym stylu, zanim zdecyduje o całej grze. Tego samego ranka dopisał: zrobić też wersję w pixel arcie i porównać.
- **Jest:** plac z klocków z wypustkami, w barwach łąki. Miejsca i kolizje bez zmian. Klawisz L albo przycisk LOOK przełącza wygląd, tylko w Studio.
- **Pliki:** `wspolne/Klocki.luau` (biblioteka), `wspolne/LobbyKlocki.luau` (plac), `wspolne/Plac.luau` (przełącznik).
- **Pomiar na tym komputerze:** 60 klatek na sekundę w obu wyglądach. Klocki: 352 instancje i ok. 347 tys. trójkątów; cukierkowy: ok. 640 instancji i ok. 237 tys. trójkątów. Trójkąty to szacunek z podglądu poza Studio.
- **Sprawdzone w Play:** przełącznik w obie strony, zagroda ze zwierzakami i szyldem, sklep, powrót na plac po przesunięciu świata, widok z łąki. Konsola bez błędów.
- **Nie sprawdzone:** telefon.
- **Do decyzji Pawła:** który styl → [[Zadania]].

## 2026-12-25 · Claude Code u Pawła (panel admina, trzecia runda uwag)
- **Polecenie Pawła:** panel, w którym sam doda sobie skille, PAWS i siłę i obejrzy wszystkie animacje. Opis: [[Ekrany]], „Panel admina”.
- **Jak działa:** klawisz P albo przycisk ADMIN. Strzał, kapsuła i notatnik grają od ręki dla wybranego skilla, bramkarza, wyniku i zwierzaka. R powtarza ostatnią animację.
- **Bezpieczeństwo:** o uprawnieniach decyduje serwer. Panel ma każdy w Studio, a w opublikowanej grze tylko jej właściciel. Pokazy strzałów i kapsuł nie dają nagród.
- **Sprawdzone w Play:** dodawanie i zerowanie liczb, komplet skilli i butów, Galaxy Yarn kontra Cardboard Titan (gol), Inkborn Dragon kontra Tidal Claw (obrona), kapsuła HUGE GOLD, notatnik z Zero Hour, powtórka, reset. Serwer: 55 071 sprawdzeń bez błędu.
- **Uwagi Pawła po drugim graniu** spisane w [[Uwagi Pawła po drugim graniu 25.12.2026]], zadania w [[Zadania]].
- **Dźwięki Cardboard Titan i Galaxy Yarn są w grze:** na polecenie Pawła („sam dodaj sobie ten dźwięk”) nagranie poszło przez okno głównej gry, bo tylko tam Studio ma zgodę na wgrywanie. Numer 118194305715774, moderacja jeszcze trwa. Miernik w Play: oba tory grają przez cały pojedynek. Ze słuchu nikt tego nie sprawdził.

## 2026-12-25 · Claude Code u Pawła (druga runda: poprawki po pierwszym graniu)
Uwagi: [[Uwagi Pawła po pierwszym graniu 25.12.2026]]. Pracowało sześciu agentów i sesja główna.
- **Mapa:** sześć zagród w rzędzie, pusty środek placu, ściany. Portali nie ma: z placu biegnie się prosto na łąkę, dalej na pustynię i cukierkowy stadion.
- **Ekran:** monety i siła bez tła, plecak po lewej z [Tab], pasek poziomu nad slotami, tylko zajęte sloty, plecak w kafelkach, mniejszy wskaźnik szczęścia.
- **Boisko:** kamera obraca się swobodnie, siła stoi nad bramkarzem bez tła, w locie małe koniczynki wpadają w dużą i szczęście rośnie na żywo. Szybsze buty szybciej ładują szczęście.
- **Notatnik:** kotek trzyma go w łapkach i czyta, kamera stoi za nim, kartki się przewracają, znaki układają się na banerze skilla, pod spodem tłumaczenie i „1 in N”.
- **Kapsuła:** nowy model piłki, trzy szarpnięcia, orb w barwie rzadkości i wielkości zwierzaka. Zwierzak odlatuje i nic po nim nie zostaje. Model, który stał na boisku, pochodził z zagrody: pokazywała nowego zwierzaka, zanim dostał miejsce.
- **Zagroda:** 5 miejsc na start, każde następne za monety, najwięcej 20.
- **Dźwięk:** nagranie nie jest już przewijane w trakcie sceny. Miernik na wyjściu pokazuje dźwięk przez cały pojedynek Galaxy Yarn kontra Cardboard Titan. Nikt go jeszcze nie słuchał.
- **Znalezione przy ostatniej próbie i naprawione:** pierwszy strzał czekał ok. 5 s na zbudowanie sceny, teraz scena buduje się już na placu (start po 0,7 s). Kto nacisnął SHOOT i czeka, temu obrońca nie zabierze piłki. Po kapsule kamera krąży wokół kotka i nie gubi go z kadru. Na telefonie przyciemnienie sięga krawędzi, zakładki plecaka łapią palec, a Home stoi pod plecakiem.
- **Sprawdzone w Play:** nowy gracz bez ułatwień od treningu do pierwszego zwierzaka, łąka, pustynia i candy, kapsuła zwykła i złota legendarna, zakup miejsca w zagrodzie, sklepy, plecak ze sprzedażą, notatnik, SKIP, Home. W symulatorze dwa telefony i iPad. 60 klatek na sekundę, pamięć nie rośnie od biegania ani strzałów.
- **Testy:** serwer 55 066 sprawdzeń bez błędu, obrońcy, dźwięk, ekran, kapsuła.
- **Nie sprawdzone:** prawdziwy telefon, pad, kilka osób naraz, zapis postępu, odsłuch.
- **Czeka na człowieka:** wgranie nagrania z nowymi okrzykami → [[Zadania]].

## 2026-12-25 · Claude Code u Pawła (cała pętla gry działa w Studio)
- **Jest cała pętla:** trening → strefa i szczęście → strzał → kapsuła ze zwierzakiem → monety → sklepy → skille z notatników.
- **Lobby:** trzy sklepy ze sprzedawcami, sześć zagród, trzy bramy. **Strefy:** łąka, pustynia, cukierkowy stadion.
- **Modele:** 12 butów, 9 bramek, 3 notatniki, 12 zwierzaków w czterech wariantach i pięciu wielkościach.
- **Serwer** liczy siłę, monety, gole i losowania. 53 tys. sprawdzeń bez błędu; tempo gry z symulacji: [[Ekonomia i balans]].
- **Naprawione po drodze:** u gracza mieści się naraz tylko 8 edytowalnych siatek, więc wszystkie modele biorą je z jednej kolejki. Japońska nazwa Zero Hour w notatniku zgadza się teraz z tą w scenie (零時逆転).
- **Sprawdzone w Play:** lobby, sklepy, plecak, buty na łapach, notatnik, trzy strefy, skille kontra bramkarze, dwa strzały z rzędu, pomijanie, inni gracze (udawani z serwera), mały telefon w symulatorze. 60 klatek na sekundę na tym komputerze.
- **Nowy gracz bez ułatwień (Play):** trening do 25 siły, brama, bieg z piłką, strzał, kapsuła i pierwszy zwierzak przeszły za jednym razem. Poprawiony napis nad bramkarzem, który wchodził pod pasek szczęścia. Usunięty stary, nieużywany plik szatni.
- **Strzałka do celu:** gdy piłka albo brama jest poza ekranem, strzałka przy kotku pokazuje, w którą stronę biec.
- **Kapsuła:** nowy kadr, kotek stoi z boku, a zwierzak w dolnych dwóch trzecich ekranu. Naprawione smugi światła, które rysowały się w złym miejscu.
- **Dźwięk:** 21 z 21 odtwarzaczy gotowych. Miernik potwierdza dźwięk przy zwykłym strzale, skillu smoka i kapsule. Nikt go jeszcze nie słuchał.
- **Podgląd bez Studio** (`narzedzia/podglad/podglad_gry.py`) znowu działa i zna trzy strefy (`--strefa`).
- **Mapy po poprawkach:** z tyłu boisk nie ma już wysokich drzew i lizaków, które zasłaniały kamerę; girlanda w lobby nie wchodzi na tabliczki. Sprawdzone w Play w sześciu rogach trzech stref, 60 klatek na sekundę.
- **Nie sprawdzone:** prawdziwy telefon, pad, zapis postępu, kilka osób naraz.
- **Nowe pytanie:** co ma robić siła po pokonaniu bramkarza candy → [[Pytania otwarte]] 3.

## 2026-12-25 · Claude Code u Pawła (początek pełnej gry, osobny sejf)
- **Polecenie Pawła (nagranie):** z prototypu robimy grę z lobby, sklepami, treningiem, szczęściem, obrońcami, notatnikami i zwierzakami → [[Polecenie Pawła 25.12.2026]].
- **Polecenie Pawła (czat):** gra dostaje własny sejf Obsidian. To jest ten sejf.
- **Zrobione:** pięć arkuszy grafik, katalog przedmiotów, umowa dla agentów.
- **Wcześniejsza historia** (prototyp z 24–25.12) jest w dzienniku BLOCKY & CRYCKET.
