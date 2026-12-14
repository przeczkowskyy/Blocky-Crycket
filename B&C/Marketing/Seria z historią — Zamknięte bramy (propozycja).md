---
status: propozycja
tags: [marketing, seria, lore, klipy, ai]
źródło: "Karol 2026-12-01: „możemy prowadzić cinematyki, może zrobimy jakąś małą serię z lorem”; scenariusz i sposób produkcji: agent 1.12.2026"
---
# Seria z historią — Zamknięte bramy (propozycja)

> [!info] W skrócie
> Krótkie odcinki filmowe (12–25 s) o świecie gry: mały rudy kot, zamknięte bramy krain i Strażnicy, którzy ich pilnują. Poważny lektor, filmowa muzyka i puenta z humorem. Obraz powstaje z prawdziwych zrzutów i renderów gry, więc wygląda jak nasza gra. Tytuł roboczy serii: **THE LOCKED GATE**. Fabuła jest propozycją marketingową — **nie jest kanonem gry**, dopóki nie zatwierdzą jej Karol i Paweł.

## Powrót do serii (Karol 14.12.2026)
Seria wraca jako pierwszy z dwóch nurtów marketingu: historia świata opowiadana odcinek po odcinku, w pełni generowana, z tym samym lektorem co odcinek 1 (głos „Arthur”). Fabułę i pierwszą scenę poda Karol — do tego czasu agent nie pisze własnej. Generujemy z nowego konta Higgsfield (plan Plus).

## Założenia serii
- **Bohater:** rudy pręgowany kot w białej koszuli i niebieskich spodenkach, z drewnianym mieczem (wygląd z gry). Mały, zadziorny, nie czyta tabliczek ostrzegawczych.
- **Świat:** tylko to, co jest w grze: brama z kłódką i łańcuchami, Strażnik Gaju, potem Strażnik Topieli i Wąż Stu Lian, król z kluczem do pierwszej bramy (zob. niżej), krainy Las → Bagno → Dżungla → Pustynia.
- **Ton:** zwiastun wielkiego filmu, który w ostatniej sekundzie puszcza oko (humor w duchu gry).
- **Budowa odcinka:** hak w pierwszej klatce (historia od środka) → zagrożenie → zwrot z humorem → ostatnia klatka wraca do pierwszej (pętla). Bez planszy tytułowej i końcowej; mała etykieta serii u góry i plakietka „AI”.
- **Język:** angielski, lektor mówi co innego niż napisy na ekranie.

## Jak powstaje odcinek (sprawdzone 1.12)
1. **Wzór wyglądu:** zrzut z gry albo render postaci (`obsada/wzory/` w katalogu marketingu).
2. **Kadr kluczowy** każdego ujęcia: generator obrazu z naszym wzorem jako odniesieniem — 2 kr. za kadr.
3. **Ruch:** kadr → 5 s ujęcia (model Kling 4.0 Flash, 7,5 kr.). Model Veo wymaga wyższego planu Higgsfield — niedostępny w planie starter.
4. **Dźwięk:** lektor (ok. 0,15 kr. za kwestię), muzyka (ok. 3 kr. za 16 s), efekty (0,2 kr.) — dźwięk bez pytania o zgodę.
5. **Montaż:** `tools/marketing/montaz.py`, lista `ujecia`, lektor, efekty, napisy z animacją, etykieta serii.
6. **Koszt odcinka z trzech ujęć:** ok. 32 kr. (3 kadry, 3 ujęcia, dźwięk). Przy budżecie 100 kr. na tydzień: dwa odcinki i zapas na reakcje.

## Odcinek 1 — „Didn't get the memo” (pilot)
| Czas | Obraz | Lektor | Napis na ekranie |
|---|---|---|---|
| 0–4 s | kot stoi tyłem przed ogromną bramą z kłódką; powolny najazd, świetliki | „For a hundred years… no one opened this gate.” | „100 YEARS. NOBODY GOT THROUGH.” |
| 4–8,5 s | Strażnik Gaju budzi się nad małym kotem, kryształ pulsuje | „Because of him.” | „THE GROVE GUARDIAN” |
| 8,5–12,5 s | zbliżenie: kot mruży oczy, zadziorny półuśmiech, unosi drewniany miecz | „This cat… didn't get the memo.” | „…and one very small cat.” |
| 12,8–13,7 s | powrót na bramę (pętla) | — | — |

- Opis posta (propozycja): „The smallest knight in the kingdom vs. a 100-year-old problem. Ep. 1” + `#roblox #robloxgame #cats #lore`.
- Stan: zob. sekcję niżej.

## Pomysły na kolejne odcinki
- **Odc. 2 — „The key”:** król wręcza klucz z wielką pompą… do złej bramy.
- **Odc. 3 — „Round two”:** kot wraca do Strażnika z patelnią zamiast miecza (prawdziwa broń z gry).
- **Odc. 4 — „What's behind it”:** brama pęka; za nią bagno i coś, co mruga w wodzie.
- **Odc. 5 — „ROAR”:** jajko, groźny ryk w ciemności… i „mew”.

## Zmiany w grze ważne dla serii (2.12.2026, według sesji budującej grę)
- **Bramy — dwa rodzaje:** pierwszą bramę (z miasteczka do Lasu) otwiera **klucz od króla**, potem kamera przelatuje nad Lasem. Bramy między krainami nie mają klucza: po pokonaniu Strażnika kłódka drży, pęka i spada łańcuch, potem przelot nad nową krainą. Brama z kłódką i łańcuchami oraz Strażnik Gaju wyglądają jak w odcinku 1.
- **Bohater:** Wojownik i Zwiadowca walczą jako koty rasy gracza; atak zależy od broni (proca i łuk strzelają z miejsca). Domyślny rudy kot w białej koszuli zostaje; zbroje, hełmy i kocie nakrycia głowy widać tylko po założeniu.
- **Miasteczko:** przy portalu stoi gniazdo na gem, portal ma spiralę cząsteczek; w miejscu sali treningowej jest większa zagroda petów, obok kowala kuźnia; nowe niebo z konturami chmur.
- Pomysły na odcinki poniżej powstały przed tymi zmianami i przed decyzją, że historię piszą Karol i Paweł — traktować je jako luźne podpowiedzi.

## Stan (1.12.2026)
- [x] Kadry kluczowe odcinka 1 (brama, Strażnik, zbliżenie na kota) — wierne grze.
- [x] Lektor, muzyka i efekty odcinka 1.
- [x] Trzy ujęcia w ruchu i montaż odcinka 1: 13,7 s, 1080 × 1920, 24 klatki/s, głośność −15,6 LUFS; czeka w zakładce Marketing na akceptację. Koszt: 28,5 kr. obraz i ruch + ok. 4 kr. dźwięk.
- [x] Ocena Karola (1.12 wieczór): „Bardzo ładne, super animacja. Ja i Paweł jesteśmy giga zadowoleni… fantastycznie to wyglądało”. Seria idzie dalej; do głosu lektora i muzyki uwag nie było.
- [ ] **Historia serii od Karola i Pawła:** „dopiszemy ci lore… zrobimy sobie taki odcinkowy lore” — odcinek 1 był generacją próbną, fabułę kolejnych odcinków piszą ludzie (wystarczy kilka zdań na odcinek), agent zamienia ją w scenariusze. Do tego czasu agent nie dopisuje własnej historii.
- [ ] Odcinki ze sztucznymi streamerami (Karol 1.12) — po doładowaniu Higgsfield, według [[Obsada wirtualnych streamerów]].

## Powiązane
- [[Formaty klipów]] · [[Studio marketingowe — plan]] · [[Obsada wirtualnych streamerów]] · [[00 Marketing]] · [[Koncepcja i Core Loop]]
