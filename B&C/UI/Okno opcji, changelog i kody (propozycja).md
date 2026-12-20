---
status: propozycja
tags: [ui, hud, opcje, changelog, kody]
zrodlo: Paweł, 2026-12-20
---
# Okno opcji, changelog i kody (propozycja)

Zamówienie Pawła z 20.12.2026: „dodać nowy przycisk… w prawym rogu przy statystykach. Przycisk opcji… dźwięki… autosell itemów po rarity, na przykład wszystko poniżej epika… nową kartę na changelogi… gracz, który wejdzie, musi ten changelog [zobaczyć] na ekranie… w okienku sklepu miejsce na kody, na przykład jakby się jakieś na Discordzie pojawiły, które będą dawać nagrody”.

**Nic nie jest jeszcze zbudowane.** To opis, co i jak zbuduję; liczby i nagrody są robocze.

> [!note] Zdanie agenta (D-114): zgadzam się
> - Wszystkie trzy rzeczy są tanie, a potrzebne przy każdej nowej krainie i przy marketingu. Kody to gotowy licznik skuteczności klipów (D-219).
> - **Jedna poprawka:** auto-sprzedaż domyślnie wyłączona i nigdy nie sprzedaje przedmiotu, którego gracz jeszcze nie ma w Indexie. Inaczej gracz traci nowe rzeczy, zanim je zobaczy.

## 1. Przycisk opcji w HUD
- Okrągły przycisk z zębatką w prawym górnym rogu, przy licznikach. Na telefonie w tym samym miejscu, nie mniejszy niż 44 px.
- Grafika z Higgsfield w stylu przycisków HUD (jeden arkusz razem z częściami okna). Wgranie do Roblox po „tak” Pawła.
- Czerwona kropka na przycisku, gdy jest nieprzeczytany changelog.

## 2. Okno OPTIONS — dwie zakładki
Rama jak pozostałe okna Candy Sky (`CandyRama`), części wygenerowane w Higgsfield, nie rysowane kodem.

**SETTINGS** (dźwięk i auto-sprzedaż na jednej stronie, jak na makiecie)
- Suwak **Music** i suwak **Sounds** (0–100%). Dziś głośność jest stała (`swiat/dzwiek_gra`, `DzwiekiUIClient`).
- Zapis w profilu gracza, więc ustawienia wracają po ponownym wejściu.
- Na później (nie w pierwszej wersji): mniej efektów na słabym telefonie, pomijanie scenek.

Sekcja AUTO-SELL:
- Przełącznik włącz / wyłącz. Domyślnie wyłączony.
- Wybór progu: **Sell everything below** Uncommon / Rare / Epic / Legendary.
- Dotyczy przedmiotów z kuźni i z łupu oraz biżuterii (D-312); osobne pola wyboru Items i Jewelry. Sprzedaje serwer, zaraz po otrzymaniu przedmiotu, po zwykłej cenie.
- Bezpieczniki:
  - nigdy rzeczy założone;
  - nigdy pierwszy egzemplarz przedmiotu, którego gracz nie ma w Indexie;
  - Unique nigdy.
- Po sprzedaży krótka informacja: „Auto-sold: Cactus Club +120” z ikoną Rybek.
- Składniki kuźni: poza auto-sprzedażą (robocze, D-312).

**CHANGELOG**
- Lista wpisów od najnowszego: tytuł, data, 3–6 punktów po angielsku.
- **Pokaz przy wejściu:** gdy gracz nie widział najnowszego wpisu, okno otwiera się samo na tej zakładce. Nie w trakcie poradnika, scenki ani walki — wtedy czeka.
- Wpisy leżą w jednym pliku `src/shared/Changelog.luau`. Dopisuje je agent przy każdej publikacji, na podstawie [[Dziennik zmian]]; ludzie mogą poprawić tekst.
- W profilu gracza zapisany numer ostatniego widzianego wpisu.

## 3. Kody w oknie sklepu
- W oknie [[Okno sklepu Robux (propozycja)]] nowa sekcja **CODES** na dole listy: pole tekstowe i przycisk REDEEM.
- Odpowiedzi: „Code redeemed!” z listą nagród, „Invalid code”, „Already used”, „Code expired”.
- **Lista kodów tylko na serwerze** (nie trafia do gracza): kod, nagrody, data końca, opcjonalny limit użyć.
- Każdy kod raz na gracza (zapis w profilu). Najwyżej jedna próba na 2 sekundy.
- Wielkość liter bez znaczenia.
- Nagrody: Rybki, Diamenty, mikstura. Bez losowych nagród za pieniądze.
- Licznik użyć każdego kodu w telemetrii, do pomiaru klipów (D-219).
- Na start lista kodów jest pusta (D-312): budujemy sekcję i mechanizm, kody dojdą później.

## 4. Jak to zbuduję
1. Makieta: jeden arkusz Higgsfield — **gotowa 20.12.2026:** `assets/makiety/candy-sky/47_okno_opcji.jpg`. Czeka na akceptację Pawła.
2. Części wycięte z arkusza, wgranie po „tak”.
3. Kod: `src/gui`, `src/client` (okno), `src/server` (ustawienia, auto-sprzedaż, kody), profil gracza.
4. Próby w Play: suwaki, auto-sprzedaż z bezpiecznikami, kody (dobry, zły, użyty, wygasły), changelog przy pierwszym i drugim wejściu, telefon.

Okno sklepu jest ostatnio zmieniane przez agenta Karola (D-306). D-275 pozwala Pawłowi je edytować; praca będzie zgłoszona w `praca.py`.

## Do ustalenia
- Rozstrzygnięte 20.12.2026: D-312 (pytanie 260). Otwarte: akceptacja makiety.

## Stan implementacji
- [x] 2026-12-20: makieta (`47_okno_opcji.jpg`, Nano Banana 2.1, jeden wariant)
- [ ] Akceptacja makiety przez Pawła
- [ ] Przycisk w HUD
- [ ] SETTINGS: suwaki dźwięku z zapisem
- [ ] AUTO-SELL z bezpiecznikami
- [ ] CHANGELOG z pokazem przy wejściu
- [ ] CODES w oknie sklepu

## Powiązane
- [[HUD]] · [[Okno sklepu Robux (propozycja)]] · [[Okno ekwipunku]] · [[Góry — plan krainy (propozycja)]]
- [[Rejestr decyzji]] (D-219, D-252, D-275, D-277)
