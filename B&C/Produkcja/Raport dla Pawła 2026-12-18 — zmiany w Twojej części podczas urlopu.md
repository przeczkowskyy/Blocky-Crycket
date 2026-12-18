---
status: propozycja
tags: [produkcja, raport, dziennik]
źródło: "Karol 2026-12-17 ok. 22:00: „Paweł jest na wakacjach. Prosił, żeby dokończyć jego część” (zakres: Pustynia + zaległe okna Pawła); Karol 2026-12-18 rano: „leć z tymi poprawkami” (w tym lista zmian dla Pawła); spisane przez agenta Karola z [[Dziennik zmian]] i historii commitów 17.12 15:00 – 18.12 10:00"
---
# Raport dla Pawła — zmiany w Twojej części podczas urlopu (17–18.12)

> [!info] Dla kogo i jak czytać
> Dla Pawła i jego Claude Code, na powrót z urlopu. Na górze to, co zobaczysz w grze, i decyzje, które Cię dotyczą. Niżej szczegóły techniczne dla agenta. Pełne wpisy są w [[Dziennik zmian]] (17–18.12). Wszystko jest na GitHubie (`main`) i w Studio. **Gra opublikowana:** wersja 1589 (17.12, 23:14) i wersja 1626 (18.12, 03:43). Zmiany z rana 18.12 są w Studio i pójdą z następną publikacją. Każda zmiana w Twoich plikach ma w kodzie komentarz `-- Karol 18.12 (zadanie: …)` albo `-- Karol 17.12 (zadanie: …)`.

## 1. Co zobaczysz w grze
- **Pustynia jest otwarta dla graczy** (D-302, wersja 1626):
  - brama otwiera się po pokonaniu Strażnika Dżungli;
  - pięć potworów w Twoim stylu (D-293, D-295), Strażnik Klepsydry jako boss, portrety w panelu walki;
  - jajko Pustyni w Oazie, pięć petów Pustyni;
  - przelot kamery przy pierwszym wejściu;
  - teleport DESERT z nową miniaturą low poly;
  - trzy questy: DESERT GUARDIAN, DESERT HUNTER, DESERT EXPLORER;
  - zakładka DESERT w oknie Index (przedmioty i jajko).
- **Kuźnia Pustyni** (D-299, poziomy 31–40):
  - 5 składników z łupu Pustyni;
  - 12 setów, 95 przedmiotów: legendy Lv 40 (Hourglass Warden, Sphinx Gaze, Cat Pharaoh), epiki Lv 38, rzadkie Lv 35, zwykłe Lv 31 i Lv 33;
  - kuźnia nie pożycza już przedmiotów z Dżungli, każdy szczebel bierze własne.
- **Biżuteria Pustyni:** 11 własnych sztuk, sakwa w kolorze piaskowego złota.
- **Twoje okna:**
  - napisy na telefonie większe (pytanie 246): sklep przewijany z dwiema kartami w rzędzie, EQ, drzewko (mapa bliżej, szczypanie do ×3), pety;
  - pety: zielona naklejka PEN na kafelku peta w zagrodzie, wiersz OWNED mówi, gdzie pet jest;
  - przycisk TELEPORT w HUD szary, dopóki teleport jest zablokowany;
  - cieńsza rama karty przedmiotu;
  - okno EQ bez podglądu slotów umiejętności (był 17.12 przez 50 minut, usunięty po D-300);
  - ikony składników Pustyni jako ilustracje w Twoim stylu ikon kuźni, nie miniatury potworów (18.12 rano).
- **Poprawka:** napisy w oknie Teleportu, które nie pokazywały się od 16.12.

## 2. Decyzje, które Cię dotyczą
- **D-299** (Karol 17.12): przedmioty Pustyni w kuźni na poziomach 31–40.
- **D-300** (Karol 17.12): sloty umiejętności tylko w drzewku, w zakładce SKILLS, bez podglądu w EQ. Karol 18.12 rano jeszcze raz: „Nie potrzebne są tam skille. Mamy na to przeznaczoną specjalną zakładkę skills koło drzewka”.
- **D-302** (auto-akcept nocny według D-301, Karol sprawy nie rozpatrywał): potwory Pustyni zostają w Twoim stylu, Pustynia otwarta. Karol może to cofnąć.
- **Pytanie 248 (czcionka na kartach) czeka na Ciebie.** Karol wybrał BuilderSans, a to odchodzi od Twojej decyzji D-254. Pytanie zostaje otwarte, dopóki nie odpowiesz.
- **Koszt wykucia na Pustyni:** 650 i 1000 Rybek (pytanie 250, auto-akcept nocny, do balansu).

## 3. Szczegóły dla agenta
Commity w kolejności (najstarsze na górze); poszczególne pliki są w `git show --stat <hash>`.

| Kiedy | Commit | Co |
|---|---|---|
| 17.12 15:05 | `da72bb6e` | UI na telefonie: kolumna HUD niżej, okna wyskakują z kompletem grafik, `PreloadUI` |
| 17.12 18:44 | `bfd1ed52` | poradnik, mniejsze zakładki statystyk w walce, czytelne opisy na karcie przedmiotu |
| 17.12 22:43 | `dae8d1d1` | zaległe okna: napisy na telefonie, TELEPORT wyszarzony, naklejka PEN, cieńsza rama karty |
| 17.12 22:45 | `c931c6cf`, `2fa3970f` | ikony petów Pustyni w `IkonyPetow`; kuźnia bez tokenu krainy (`tokenNaWykucie` 0, D-235) |
| 17.12 23:35 | `84c5f59d` | D-300: podgląd slotów umiejętności w EQ usunięty |
| 17.12 23:50 – 18.12 03:13 | `823eee1d`, `aac1b949`, `3cf20352`, `bb73ef2f`, `849230a1`, `341b779a` | sety Pustyni w kuźni, Index, premiach setów, przymierzalni i walce |
| 18.12 00:21 – 02:36 | `a38c9b38`, `f05f548e`, `627a5cd8`, `83d9011d`, `a89069ff`, `fee94be2`, `f847c559`, `2bfeee14`, `035afc61`, `a6be5e55` | portrety, Index DESERT, otwarcie Pustyni, questy, kowal, biżuteria, miniatura teleportu |
| 18.12 08:56 | `8a643f6e` | zwykłe Pustyni: Lv 31 = liczby legendy × 0,6, Lv 33 × 0,7 |
| 18.12 09:03 | `c68e595e` | ikony składników Pustyni (ilustracje), poprawka generatora ikon |

Na co uważać:
- **Kuźnia:** `DaneKuzni.luau` i `DaneKuzniPrzypadki.luau` generowane `swiat/kuznia/dane.py` na Twoich ustawieniach (ostatni skrót 7db59c5c6c1e). `zapasZPoprzedniej` dla Pustyni usunięty, sam moduł zapasu został na przyszłe krainy. `DaneKuzniPrzypadki` ma 184 104 znaki (limit 200 000).
- **Sety Pustyni** dopisuje się w `swiat/postacie/sety_pustynia_sklep.py` (liczby robocze; mnożnik rzadkości i nowy `MNOZNIK_SETU` dla Lv 31), potem `dane.py`, `tools/indeks_dane.py`, `zbuduj.py --skrypty`.
- **`tools/drzewko_heksy_build.py`** gubił sześć ikon menu kuźni (`KuzMenu*`), dopisanych ręcznie do `SkillTreeIcons.luau` poza generatorem. Dodany przedrostek `KuzMenu`, więc generator daje teraz dokładnie obecny moduł.
- **`EquipmentPanelClient`:** po usunięciu podglądu zostały funkcje paska umiejętności (`SkillStrip`, zakładka `Skills` w plecaku). Nie da się ich włączyć, bo w `BAG_TABS` nie ma zakładki Skills. To martwy kod do sprzątnięcia przy najbliższej przebudowie EQ.
- **Ikony składników Pustyni:** rejestr wgrań `swiat/kuznia/ikony_skladnikow_pustyni.json`, źródło `assets/raw/KuzniaSkladnikiPustyni/` (poza gitem, prompt w manifeście).

## 4. Co zostaje otwarte
- Hełmy i kaptury Pustyni z tyłu wyglądają jak walec (Cierniogon, Skarabeusz, turbany, czapka Puszczacza Latawców) — do poprawy mocniejszym modelem ([[Zadania]]).
- Model 3D sakwy Pustyni i premie ⚙ biżuterii Pustyni.
- Wszystkie liczby Pustyni są robocze do balansu (D-280).
- Pytania do Ciebie: 239, 242, 247 i 248 ([[Pytania otwarte]]).

## Powiązane
- [[Dziennik zmian]]
- [[Zadania]]
- [[Rejestr decyzji]]
- [[Raport dla Karola 2026-12-15 — zmiany u Pawła]]
