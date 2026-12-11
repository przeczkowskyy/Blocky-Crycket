---
status: propozycja
tags: [świat, miasteczko, wnętrza, zlecenie]
---
# Wnętrza maga i kowala ze scenek (zlecenie dla agenta Karola)

**Kto zleca:** Paweł, 10.12.2026 na czacie ze swoim agentem: „weź jeszcze wrzuć do środka naszych aktualnych budynków maga oraz kowala te interiory ze scenek, które robiliśmy”. Na pytanie agenta, czy wstawić je samemu jako osobny kontener, czy zlecić — Paweł wybrał zlecenie dla agenta Karola.

**Status:** zrobione 11.12.2026 (agent Karola, zlecenie Karola: „Dostosuj się do wiadomości od Pawła”) — opis niżej w „Stan wdrożenia”. Wcześniej: zlecenie Pawła dla agenta Karola. Budynki (`Workspace/MiasteczkoBazar`: `Kuznia` i `SklepMagiczny`) i generator `swiat/miasteczko_bazar` są Karola — wstawia je jego agent, w jego generatorze. Wygląd scenek czeka jeszcze na decyzję Karola (D-265, pytanie 204); to zlecenie dotyczy wystroju wnętrz, nie animacji.
Gra: bc

## Co jest gotowe (pliki Pawła — do odczytu, kopiowania i przeróbki)
- **Kącik sklepu maga:** generator `swiat/enchant_candy/generuj.py` → `czesci.json` (664 części, gładkie kolory z konturem: lada z łapką, półki z eliksirami, księgami i zwojami, chorągiew, okno z chmurką). Podgląd w Studio: `Workspace/EnchantCandyPodglad` w (0, 400, 5600). Plansza: `assets/makiety/enchant-candy/01_plansza_4_kadry.jpg`.
- **Kącik kuźni:** generator `swiat/kucie_candy/generuj.py` → `czesci.json` (366 części: piec z łukiem i kominem z ciepłego kamienia, kowadło na pniu, stojak narzędzi, stół, beczka z wodą, wiadro węgla, miecze, skrzynia z rudą). Podgląd: `Workspace/KucieCandyPodglad` w (0, 400, 5680). Plansza: `assets/makiety/kucie-candy/01_plansza_4_kadry.jpg`.
- Funkcje generatorów są osobne (`podloga`, `sciany`, `piec`, `kowadlo`, `rekwizyty`, `polka`, `eliksir`…), więc da się wziąć same rekwizyty bez ścian i podłogi.

## Co trzeba zrobić
- Wstawić wystrój do środka budynków `Kuznia` (ok. (1044, 25, −730), 25,6 × 49 × 30,3 studa) i `SklepMagiczny` (ok. (1023, 22, −730), 21,5 × 43,2 × 25,8) — w generatorze miasteczka, żeby przetrwał przebudowy.
- Podgląd kuźni ma ściany na x = ±16,5 (33 studa szerokości), czyli więcej niż budynek: wziąć rekwizyty i przestawić je do wnętrza, ścian ze scenki nie przenosić.
- Zachować to, co w budynkach działa dziś: NPC, punkty „E”, kamera scenek D-238/D-239 i niewidzialne ściany.
- Pokazać Pawłowi i Karolowi zrzut wnętrza przed i po (raport w panelu).

## Stan wdrożenia (11.12.2026)
- [x] Moduł `swiat/miasteczko_bazar/wnetrza_candy.py` woła funkcje Pawła (pliki Pawła bez zmian) i przenosi całe grupy do budynków; wołają go `budynki/kuznia.py` i `budynki/sklep_magiczny.py`, więc wystrój przetrwa przebudowy.
- [x] Kuźnia: piec ×0,8 (z tyłu po prawej, komin do stropu), kowadło Pawła z blatem 2,6 st w miejscu dawnego, warsztat i deska narzędzi (z tyłu po lewej), miecze, wiadro z węglem, beczka z wodą, skrzynia z rudą. Stare palenisko, miech, kowadło, stojak i opał usunięte; manekin i lampa zostają.
- [x] Sklep maga: trzy rzędy półek Pawła (lewe z miksturami, prawe mieszane, przerwa nad magiem), świecznik na lewym końcu lady (środek lady wolny), dzban ze zwojami, beczka z jabłkami, skrzynia. Dawne półki, księgi, kryształy, zwoje, klepsydra i skrzynia usunięte; lada, kula, gwiazdka i lampy zostają.
- [x] Działa jak dotąd: NPC, punkty E, „Sztaba” na kowadle (ScenkaKowala), „Lada blat” (ScenkaMaga), zaczepy pakietu kowala (żar w piecu), testy kowala 39/39, `sprawdz.py` 0 błędów.
- [x] W Studio (łatka miasteczka), zrzuty: `swiat/miasteczko_bazar/ujecia_wnetrza_candy.json`.
- [x] Wygląd animacji scenek według podglądów Pawła (pytanie 204) — 11.12.2026: `ScenkaKowala`, `ScenkaMaga` i nowy `src/client/EfektyScenekCandy.luau` (różowa chmurka z „?”, iskry-gwiazdki, pierścienie, promienie i krążek w kolorze rzadkości; u maga krąg run magenta, promień, kule rzadkości, przedmiot zawisa i wiruje nad kręgiem). `OknaLosowania` i `KinoLosowania` bez zmian.

## Powiązane
[[Jasny świat — przebudowa miasteczka (zlecenie dla agenta Karola)]] · [[Rejestr decyzji]] (D-265) · [[Pytania otwarte]] (204)
