---
status: propozycja
tags: [gra, balans, trening, bossowie]
---
# Tempo gry — trening, klucze i bossowie (propozycja)

Źródło: uwaga Pawła w Claude Code, 2026-11-29: „mogę poawkować 10 minut na salce z treningami i grę zespeedrunować, nawet itemy nie są mi potrzebne… żeby to było entertainment dla gracza, żeby nie było dużego czekania, a żeby rzeczywiście musiał spędzić trochę czasu”. Nic z tej notatki nie jest wdrożone ani zatwierdzone. Liczby stanu gry pochodzą z raportu agenta Karola `swiat/przejscie_gry/BALANS_2911.md` (symulator przejścia, 29.11) i z `src/shared/TreningAFKDane.luau`.

## Co wiemy dziś (dane, nie wrażenie)
- **Trening:** pełny pasek co 4,8 s daje +1 punkt. Od 27.11 działa limit z D-165: do 2 × poziom gracza punktów na statystykę trening idzie normalnie, powyżej 10 razy wolniej. Na 10. poziomie to 20 punktów na statystykę, czyli ok. 1,5 minuty na jedną.
- **Symulator po limicie:** minuta treningu oszczędza 0,4–0,5 minuty walki (przed limitem: 3,6). Typowy gracz kończy trzy krainy w ok. 80 minut.
- **Sprzęt:** cały sklep zbrojmistrza podnosi szansę z bossem o ok. 12 punktów procentowych, a gra ze sklepem i bez niego trwa tyle samo. To potwierdza zdanie Pawła, że „itemy nie są potrzebne”.
- **Bossowie Bagna i Dżungli:** typowy gracz bije ich za pierwszym razem w 83–84% (cel 55–70%).
- **Czego nie wiemy:** czy wrażenie „10 minut i po grze” pochodzi z profilu sprzed limitu (profil Pawła w Studio ma Siłę 98 na 10.–11. poziomie), ze wzmacniaczy u trenera (D-164), czy limit jest po prostu za luźny. Najtańszy test: świeży profil, stoper, sam trening i bossowie.

## Zdanie agenta (D-114): zgoda z kierunkiem, z poprawką
Paweł ma rację co do objawu: jeśli stanie w sali zastępuje walkę i zakupy, pętla gry (walcz → zdobywaj → kupuj → idź dalej) nie ma sensu. Nie zgadzam się tylko z samym „wydłużeniem”: dłuższe paski treningu to więcej czekania, a nie więcej zabawy. Gra ma trwać dłużej dlatego, że gracz robi kolejne rzeczy, nie dlatego, że dłużej stoi.

## Propozycja: pięć zmian, od najtańszej
1. **Klucz i boss jako próg treningu.** Trener uczy tylko do progu krainy: w Lesie do 2 × poziom, ale nie więcej niż np. 25 punktów na statystykę, dopóki gracz nie pokona bossa Lasu. Klucz z bossa otwiera bramę i podnosi próg. Trening przestaje być drogą na skróty, bo jego sufit przesuwa tylko walka. To wiąże się z nowymi kluczami do bram (D-170 i scenki kluczy).
2. **Trening aktywny zamiast AFK.** Stanie daje dzisiejsze tempo, a trafienie w rytm (klik w zielone pole paska) daje ×2–×3. Kto chce szybciej, gra w mini-grę; kto stoi, dostaje mało. To zamienia czekanie na rozrywkę.
3. **Sprzęt, który widać** — wariant A z pytania 125 (bronie puli +25%, osiem zestawów, przycisk „kup komplet”, w sklepie „szansa z bossem 41% → 58%”).
4. **Bossowie jako egzamin, nie formalność:** mocniejszy cios bossów Bagna i Dżungli i „litość” po porażce (też z wariantu A), żeby gracz bez sprzętu przegrał raz czy dwa i poszedł do sklepu, ale nie utknął.
5. **Mieszane zagrody** (z wariantu A): seria tego samego potwora z 18 walk do 8, czyli mniej nudy przy tej samej długości gry.

## Jak ma wyglądać pierwsza godzina (cel)
- 0–2 min: wybór rasy, NPC daje klucz, brama, las.
- 2–20 min: Las — walki, pierwszy zakup w 2. minucie, pierwsze jajko ok. 8. minuty, trening do progu, boss Lasu ok. 20. minuty (wygrana za 1. albo 2. razem), klucz do Bagna.
- 20–50 min: Bagno; 50–80 min: Dżungla. Co kilka minut nagroda (dziś najdłuższa przerwa to 7–8 min; cel: do 5).

## Czego ta propozycja nie rozstrzyga
- Dokładnych progów treningu na krainę — trzeba je przeliczyć symulatorem Karola.
- Mini-gry treningu (punkt 2) — to nowy kod i UI; warto zrobić próbę na jednym stanowisku.
- Wzorów silnika walki (pytanie 126).

Powiązane: [[Pytania otwarte]] (125, 126), [[Rejestr decyzji]] (D-165, D-170), [[Dziennik zmian]].
