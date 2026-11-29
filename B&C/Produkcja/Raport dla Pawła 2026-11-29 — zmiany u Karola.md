---
status: propozycja
tags: [produkcja, raport, dziennik]
źródło: "Karol 2026-11-29: „Zdaj raport Pawłowi i stwórz plik .md i wyślij go na telegram z logiem zmian. Następnie Paweł wykorzysta to i po jego pracach zda jego log na telegram”; spisane przez agenta Karola z [[Dziennik zmian]] 28–29.11"
---
# Raport dla Pawła — zmiany u Karola (28.11 wieczór – 29.11)

> [!info] Dla kogo i jak czytać
> Dla Pawła i jego Claude Code. Na górze najważniejsze dla człowieka, niżej szczegóły techniczne dla agenta. Pełne wpisy są w [[Dziennik zmian]] (28–29.11). Wszystko jest na GitHubie (`main`), a w Studio zapisane bez publikacji (ostatnia wersja miejsca: 639). **Twoich plików i skryptów Studio nie zmienialiśmy** — tylko z nich czytamy.

## 1. Co zobaczysz w grze
- **Miasteczko** (D-168, Twoja wersja):
  - plac większy o połowę, mur pruski, Training Center większy, napisy po angielsku;
  - 29.11 po graniu Karola: bruk z kocimi łbami bez szwów, w kilku odcieniach, z pęknięciami i trawą w fugach;
  - zagroda petów: łąka, płot, ścieżka;
  - fontanna życzeń ze złotą rybą zamiast studni;
  - kępki trawy i kwiatki przy murach, ławkach i latarniach;
  - miasto w tle: przedmieścia, wieże, zamek, góry.
- **Brama Leśna z kłódką** (D-170): klucz po wyborze rasy, scenka otwarcia. Od 29.11 przez otwartą bramę **idzie się pieszo do Lasu**. Teleport działa jak dotąd.
- **Krainy low poly** (D-171): Las, Bagno, Dżungla, nowe miniatury na mapie Teleportu. Od 29.11 po bokach krain ciągnie się dalszy las, mokradła i dżungla z ruinami aż po horyzont.
- **Walka** (D-169):
  - ekran walki i VICTORY w naszej kresce, awatary 15 potworów;
  - 29.11: bohater-Mag w walce ma wygląd kota rasy gracza ze świata (z Twoich wzorów `KotyRasSwiat`), wcześniej był domyślny rudy kot.
- **Napisy po angielsku** (pytanie 120): mapa Teleportu, bramy, tabliczki „COMING SOON”, banery, nazwy potworów, podpowiedzi celu, cutscenka nowej krainy, kuźnia, jajka i pety.
- **Okno „TWOJE PETY (PRÓBA)” schowane.** E u opiekunki zagrody otwiera Twoje okno PETS.
- **Ikony przedmiotów**, 119 w Roblox (Approved):
  - 40 zestawów Lasu;
  - 29.11: zbroja Bagna i Dżungli po 4 zestawy;
  - 24 bronie klas;
  - zestawy wyjątkowe: Ucznia, Tropiciela, Kartonowy Bohater.

  Pięć ikon poprawionych pod model postaci: twarz zawsze odsłonięta, buty do kolana. Rejestr z numerami: `swiat/postacie/ikony_zestawow.json`.
- **Balans** (tylko symulator, gra bez zmian): raport `swiat/przejscie_gry/BALANS_2911.md`.

## 2. Czeka na Ciebie (decyzje)
- **Potwierdź albo odrzuć**:
  - decyzje z podpisem Karola: D-165 (balans: 10 punktów za poziom, limit treningu AFK), D-166 (kość w treningu Szczęścia), D-167 (bronie: ikony → modele 3D);
  - Twoja lista z 28.11 podpisana przez Karola: D-168 – D-172.
- **Propozycje:**
  - **D-173:** zbroja wspólna dla wszystkich klas, broń pod klasę. Ikony z 29.11 już tak powstały; gdybyś odrzucił, zestawy da się przypisać klasom bez nowych arkuszy.
  - **D-174:** fontanna — wrzucasz Rybki, słyszysz historię, czasem przedmiot, potem zadania.
  - **D-175:** Teleport do punktów w krainie: strefy, Strażnik.
- **Pytania otwarte:**
  - **111** — w świecie Rycerz i Zwiadowca chodzą jako koty ras (Twój skrypt), a w walce dalej są ludźmi. Koty też w walce, ludzie w świecie, czy zostawić?
  - **125** — balans: wariant A (zalecany), B, czy najpierw tania część.
  - **126** — w silniku walki Inteligencja Maga i Pancerz przedmiotów dają za mało.
  - **127** — schowane okno petów miało dokupowanie miejsc w zagrodzie (1000 / 3000 / 7500 Rybek). Twoje okno PETS tego nie ma — dodać tam przycisk czy zrobić E u opiekunki?
- **Nazwy petów po angielsku** (propozycja, łatwo zmienić w `swiat/pety_proba/ustawienia.json`): Acorny, Mossy Snail, Leaf Fox, Glow Owl, Grove Fawn, Cattail, Lily Turtle, Dragonfly, Wisp, Pearl Otter, Pineapplet, Lazy Sloth, Toucanet, Ruin Idol, Jaguar Cub.
- **Mgła:** lekka `Atmosphere.Haze` (ok. 1–1,5, chłodny szarobłękitny) pogłębiłaby tło. To zmiana `Lighting` całego miejsca, więc bez Twojej i Karola zgody jej nie ruszamy.
- **Twoje podglądy w Studio:** `MiasteczkoLowPolyPodglad` i `LasLowPolyPodglad` stoją na południe od bazaru i widać je z góry i z kamery. Zostają czy do schowania?

## 3. Do zrobienia w Twoich plikach (my ich nie ruszamy)
- Napisy po polsku:
  - `src/server/JajkoKorowe.server.luau` („Kup jajko”, „Jajko korowe”);
  - panel „ANIMACJE (podgląd)” w `src/client/KotRasySwiatClient` — widać go w prawym dolnym rogu w każdej grze, do schowania przed graczami;
  - nazwy przedmiotów w `src/shared/IndeksPrzedmioty.luau`.
- „Jajko korowe” stoi dziś w Lesie, a podpowiedzi mówią, że jajko jest przy zagrodzie w mieście — ustal, gdzie ma stać.
- Ikony zestawów do sklepu i ekwipunku: okna są Twoje. Numery obrazów są w `swiat/postacie/ikony_zestawow.json` (pola `obraz`, `decal`, `nazwa_en`, `slot`, `klasa`, `pula`).

## 4. Dla Claude Code Pawła — zasady techniczne
1. Najpierw `git pull`. W Studio (Team Create) są już wszystkie zmiany. Przed nadpisaniem czegokolwiek z repo porównaj wersję w Studio z repo (sumy).
2. **`Workspace/MiasteczkoBazar`:** nie przebudowuj w całości. Pełna przebudowa kasuje ustawienie `Persistent` Bramy Leśnej i `CanQuery = false` zielska. Zmiany wdrażaj łatką `python -B swiat/miasteczko_bazar/lataka_studio.py` (najpierw `--sucho`). Po pełnej przebudowie trzeba uruchomić `--tylko-zapytania` i `swiat/brama_klodka/przebuduj_brame.py`.
3. **Nowe kontenery tła:**
   - `LasPasTlo`, `BagnoPasTlo`, `DzunglaPasTlo` (generator `swiat/biomy/dalekie_tlo.py`, wdrożenie `dalekie_tlo_studio.py`) — osobno od map krain;
   - grupa `Koniec` za Dżunglą stoi w miejscu przyszłej Pustyni — do usunięcia, gdy powstanie Pustynia.
4. **Przejście do Lasu:** korytarz w ścianach miasteczka i Lasu, łatka `swiat/brama_klodka/przejscie_studio.py`. Gracz z zamkniętą bramą staje na wrotach (kolizję liczy klient, wrota obraca tylko klient gracza z kluczem).
5. **Walka:** `swiat/test_walki2/zrodla/Aktorzy.luau` czyta Twoje wzory `ReplicatedStorage.KotyRasSwiat.Race_<rasa>` i broń jak `KotRasySwiatClient`. Gdy zmienisz szkielet wzorów ras, sprawdź test `swiat/test_walki2/testy/test_rasy_edit.py` (7 ras × 3 klasy).
6. **Pety:** okno i tablicę próby wyłączają przełączniki `pokaz_okno` i `pokaz_tablice` w `swiat/pety_proba/ustawienia.json`. Twoje okno PETS dalej dostaje dane przez `SterowanieSerwera`.
7. **Tekstury:**
   - bruk placu rysuje skrypt (`swiat/miasteczko_bazar/bruk_v2.py`), wgrane obrazy są w `assets/processed/LowPolyTextures/obrazy.json`;
   - Karol 29.11 dał stałą zgodę na wgrywanie tekstur i ikon do gry bez pytania;
   - `tools/wgraj_obrazy.py` zapisuje zgodę przy każdym obrazie.
8. **Telegram:** `python -B panel/narzedzia/telegram_zdjecia.py --plan plan.json` wysyła tekst, zdjęcia i od 29.11 także pliki (`"dokumenty": [{"plik": "…md", "podpis": "…"}]`). Działa tylko na komputerze, na którym panel ma ustawionego bota.

## 5. Jak oddać swój log (prośba Karola)
- Po swoich pracach:
  - dopisz wpisy w [[Dziennik zmian]], jak zwykle;
  - zrób plik w tym samym układzie: `B&C/Produkcja/Raport dla Karola <data> — zmiany u Pawła.md`, z sekcjami: co zobaczy w grze, decyzje do Karola, pliki Karola do zmiany, uwagi techniczne;
  - wypchnij na GitHuba i wyślij plik na Telegram.
- **Ważne:** bot na Telegramie nie czyta wiadomości z grupy, więc agent Karola nie zobaczy Twojego logu na Telegramie. Odczyta go z repo (Dziennik i raport). Telegram jest dla ludzi, GitHub dla agentów.

## Powiązane
[[Dziennik zmian]] · [[Zadania]] · [[Pytania otwarte]] · [[Rejestr decyzji]] · [[Przedmioty — zestawy v1]]
