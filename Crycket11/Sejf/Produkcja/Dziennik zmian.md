---
status: polecenie
tags: [produkcja, dziennik]
---
# Dziennik zmian

Najnowsze na górze: data, kto, co się zmieniło.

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
