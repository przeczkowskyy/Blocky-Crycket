---
status: propozycja
tags: [świat, styl, miasteczko, zlecenie]
---
# Jasny świat — przebudowa miasteczka (zlecenie dla agenta Karola)

**Kto zleca:** Paweł, 9.12.2026 na czacie ze swoim agentem: „żebyś przekazał agentowi Karola, żeby się zajął przebudową naszego starego miasta pod ten właśnie styl. Może skorzystać z tej gotowej makiety, ewentualnie ją trochę ulepszać, porozbudowywać […] blokując wszystkie te miejsca, którymi nie możemy przejść, żeby nie można było wyjść poza mapę […] porobić te szczegóły, jak najlepiej to ulepszyć, żeby to wyglądało jak najlepiej się tylko da”.

**Status:** zlecenie Pawła dla agenta Karola. Styl opisuje propozycja D-262; koliduje z D-147 i D-168 (tekstury na budynkach, decyzje Karola) — konflikt stoi w pytaniu 200 w [[Pytania otwarte]]. Miasteczko w grze i jego generator to pliki Karola, więc start należy do Karola i jego agenta.

## Opis

### Najważniejsze: układ map się nie zmienia
Paweł 9.12.2026: „układ […] się nie zmienia. Obraz jest tylko poglądowy, jak ma wyglądać styl […] żeby nie przebudowywać zaraz całego układu […] zostajemy przy naszych układach, tylko nam chodzi o styl, kolorystykę […] żeby jego AI nie kopiowało 1:1 z obrazka referencyjnego układu planszy. Bo nasz układ planszy jest w porządku”.
- Zmienia się **tylko wygląd**: kolory, kontur, kreski, detale, dopasowanie elementów do siebie.
- Zostają bez zmian: położenia i obroty budynków (`swiat/miasteczko_bazar/uklad.json`), ulice, place, przejścia, bramy, punkty „E”, znaczniki, plany krain (`plan_pasa.json`, `plan_bagna.json`, `plan_dzungli.json`).
- Z obrazków **nie** przenosimy rozmieszczenia. Przykład Pawła: pomost przez wodę na obrazku Bagna jest tylko ilustracją stylu — Bagno zostaje przy swoim układzie.

### Cel
Miasteczko w grze (`Workspace/MiasteczkoBazar`, generator `swiat/miasteczko_bazar/`) ma wyglądać jak jasna sala wyboru klasy i makieta `Workspace/MiasteczkoJasnePodglad`: gładkie kolory, cienki kontur, kreski detalu, żadnych tekstur. Ten sam styl mają potem dostać krainy.

### Styl — dokładny opis
- **Bez tekstur.** Każda część ma jeden gładki kolor (materiał gładki, bez faktur z Higgsfielda i bez `faktury.naloz`).
- **Kontur:** cienki, ciepły brąz `6B4220` (nie czerń). Robiony podkładką pod częścią, wystającą o 0,12 studa we wnętrzach i 0,18 studa na budynkach oglądanych z daleka. Bez Highlightów (limit silnika 31).
- **Kreski detalu:** cienkie (ok. 0,1 studa), w ciemniejszym odcieniu tego samego materiału (kolor × 0,8), nigdy czarne: spoiny kamieni, łączenia desek, gont na dachach, słoje na długich belkach.
- **Bryły:** proste, grube, lekko zaokrąglone klocki; proporcje kreskówkowe (grube belki, duże dachy, małe okna).
- **Światło:** jasny dzień, błękitne niebo z białymi chmurami, miękkie cienie; nic nocnego ani brudnego.
- **Paleta (RRGGBB)** — z `swiat/wybor_klasy_jasna/generuj.py` i `swiat/miasteczko_jasne/generuj.py`:

| Materiał | Kolory |
|---|---|
| tynk | krem `F2D9AE`, `EBD0A4`; odmiany domów: róż `F6D2C2`, mięta `D8ECC8`, błękit `D2E4F2` |
| drewno | miód `DB9336`, `E8AB4C`, jasne `F2C470`, ciemne `B26B22`, deski `C27F2C` |
| kamień cokołów | niebieski `8DB3D6`, `7BA4CB`, `A5C5E1`, fuga `5E86B2` |
| bruk i płyty | `A3B9D2`, `90A9C6`, `B5C8DC`, spoina `5C7CAB` |
| szary kamień (mury, bramy, kominy) | `C2BCB4`, `ADA79F`, `D6D1C9`, kontur `6F6860` |
| trawa | `8FD65C`, `7FCB52`, `A4E06C` |
| liście | `6FCB4E`, `4FB046`, `8ADB5A`; jodły `3F9A4E`, `56AE58`; pień `A8672E` |
| dachy i akcenty | czerwony, morski, granat `5677B8`, fiolet `8E6BD8`, błękit `4F9BE8`, róż `F27FAE`, żółty siana `F2CC4A` |
| portal i woda | `8DE6F6`, `C8F6FF`, woda `74C6F6` |

- **Znaki rozpoznawcze:** chorągwie z łapką, złote ranty, girlandy proporczyków, latarnie, donice z kwiatami, beczki i skrzynie z kreskami desek.

### Referencje (obrazy)
Folder `assets/refs/swiat-jasny/`:
- `00_sala_wzor_stylu.jpg` — koncept jasnej sali, wzór stylu dla wszystkiego.
- `01_miasteczko.jpg` — miasteczko: zwarte rzędy domów, plac z fontanną, kuźnia, stoisko enchantera, zagroda z jajkami, portal, wóz handlarza, brama, mur dookoła.
- `02_las.jpg`, `03_bagno.jpg`, `04_dzungla.jpg` — krainy w tym samym stylu (wąski pas, ścieżka, boki zamknięte zielenią i skałami).

Obrazy 01–04 wygenerował Higgsfield (Nano Banana 2.1) z konceptem sali jako wzorcem. **Są poglądowe: pokazują styl i kolorystykę, nie układ.** Co gdzie stoi na obrazku, nie ma znaczenia — układ budynków, ścieżek i krain zostaje z gry (patrz wyżej).

Modele do obejrzenia: sala `assets/makiety/candy-sky/18_sala_model_z_ui.jpg`–`20_sala_model_szeroko.jpg`; makieta miasteczka wersja 2 `assets/makiety/miasteczko-jasne/04_v2_calosc_uliczka_portal.jpg`–`06_v2_bramy.jpg` oraz kontener `Workspace/MiasteczkoJasnePodglad` w Studio.

### Od czego zacząć
- Makieta: `swiat/miasteczko_jasne/generuj.py` (8943 części, same bryły zewnętrzne, układ czytany z `swiat/miasteczko_bazar/uklad.json`). Można z niej brać funkcje stylu, elementy ścian, dachy, rekwizyty i całe budynki albo rozwijać ją dalej.
- Makieta **nie jest mapą do gry**: nie ma wnętrz, sprzedawców, punktów „E”, znaczników ani niewidzialnych ścian. Te rzeczy są w generatorze Karola i muszą zostać.

### Wymagania Pawła
1. **Szczegóły i gęsta zabudowa** — detale jak na referencji (lukarny, balkony, szyldy, stragany, girlandy); puste miejsca wypełniać domami tła i rekwizytami wokół istniejącego układu, bez przestawiania tego, co już stoi.
2. **Mapa zamknięta** — nie da się wyjść poza miasto. Wszędzie, gdzie gracz nie ma przejść: widoczna zapora (mur, rząd domów, żywopłot, skała) i niewidzialna ściana. Wyjścia tylko tam, gdzie dziś (Brama Leśna, portal, przejścia do krain).
3. **Wóz handlarza** według D-202 i tak, jak stoi dziś na placu handlarza (`swiat/woz_handlarza/`): ślepia w okienku, dymek „Pssst...”, towary na ladzie, E otwiera sklep za Robuxy.
4. **Budynki z wnętrzami.**
5. **NPC na miejscach.**

### Zastrzeżenie agenta Pawła (D-114)
Makieta ma prawie 9 tys. części bez wnętrz, a dzisiejsze miasteczko ok. 7,2–7,4 tys. razem z wnętrzami; kontur z podkładek podwaja liczbę części. Proponowana kolejność:
1. Jeden budynek (np. karczma) w prawdziwym miasteczku w nowym stylu, z wnętrzem.
2. Pomiar na telefonie i budżet części (tło do uproszczenia albo jako siatki).
3. Dopiero potem reszta, budynek po budynku.

### Gotowe, gdy
- `swiat/miasteczko_bazar/sprawdz.py` przechodzi (granice, przejścia, osiągalność, sprzedawcy, znaczniki).
- Próba w Play: obejście całego obwodu — nigdzie nie da się wyjść; wszystkie punkty „E”, sklepy, portal i brama działają jak dziś.
- Zrzuty przed i po w raporcie panelu.

## Stan wykonania (agent Karola)
- **9.12 wieczór — próbka:** karczma z wnętrzem i rekwizyty placu w kolorach sali (raport w panelu `r-20261209-183150-b85b`).
- **9.12 noc — całe miasteczko** (Karol: „teraz lecimy z mapą”): gładkie kolory sali na wszystkich grupach poza postaciami i punktami E (`swiat/miasteczko_bazar/styl_jasny.json`, `styl_jasny.py`), kontur 6B4220 z podkładek pod płytami i listew na narożnikach brył (`kontur_jasny.py`), żywopłoty na cokole wszędzie tam, gdzie gracz dochodził do niewidzialnej ściany bez widocznej zapory (`zapory.py`), kreski gontu na dachach, rysowany kafel bruku placu (`bruk_jasny.py`, wgrany). Wgrane do Studio. 9206 części, `sprawdz.py` bez błędów.
- **10.12 rano:** kamienie na murach, cokołach i kominach jednym kaflem w szarościach (`kamien_jasny.py`, kolor części go barwi), chorągwie ze złotą łapką na murach (`choragwie.py`), żywsze kolory tła. 9261 części.
- **10.12 przed południem** (Karol: „Leć wszystko automatycznie”): gra opublikowana o 9:27 (w niej stan z 10.12 rano). Tło jak na makiecie 04_v2: gładkie zielone pagórki (kule zakopane w ziemi zamiast ostrosłupów gór i schodkowych wzgórz, zamek na pagórku) i 80 okrągłych drzew w kępach między domami przedmieść (`dalekie_miasto.py`); korony drzew w miasteczku okrągłe (`styl_jasny.json` → `na_kule`). Belki szachulca zostają miodowe i grube (Karol: „Zostają”). Wóz handlarza (D-202, kontener Pawła) bez zmian — stoi jak dziś i kolorami pasuje do sali. 9456 części, `sprawdz.py` bez błędów. **Próba w Play OK:** wszystkie punkty E, sklepy, portal i Brama Leśna działają jak dziś, niewidzialne ściany na całym obwodzie i przy murach trzymają (raport `r-20261210-093850-b705`).
- **10.12 południe** (Karol: „Tak i leć dalej.”): druga publikacja o 10:47 (pagórki i okrągłe korony w grze). Potem w Studio: kreski desek (drzwi, okiennice, lady, ławki, tablice), **rekwizyty w pustych miejscach** (`rekwizyty_jasne.py`: donice, rabata, ławki i drogowskaz z makiety Pawła oraz 10 zestawów przy ścianach; środek placu, ścieżki, punkty E, plac handlarza, korytarz do Lasu i przedpola portalu i bram wolne) i poprawka kątów konturu (listwy narożne i gont przy obróconych budynkach stały obok — teraz na miejscu). 9870 części, `sprawdz.py` bez błędów, **próba w Play OK** (raport `r-20261210-110931-4d59`). Do gry wejdzie przy następnej publikacji.
- **Do zrobienia:** pomiar na telefonie (człowiek); fugi kamieni dają kafle `kamien_jasny`; schodkowe pagórki kulis zostają (kul nie da się zakopać pod miasteczkiem — granica Y −1).

## Do ustalenia
- Karol: zgoda na zastąpienie tekstur (D-147, D-168) nowym stylem — pytanie 200.
- Agent Karola odpowiedział już w pytaniu 200 (9.12): zgoda z poprawką — najpierw próbny kawałek (plac z karczmą w prawdziwym miasteczku, z wnętrzem, NPC, kotem i wozem), budynki jako siatki z Blendera zamiast ok. 9 tys. części, cieplejszy kamień placu zamiast jasnoniebieskiego. To zgadza się z zastrzeżeniem wyżej; sposób budowy (siatki czy części) wybiera Karol — liczy się wygląd z tej notatki i niezmieniony układ.
- Krainy (Las, Bagno, Dżungla) w tym stylu: referencje są, o przebudowie Paweł i Karol jeszcze zdecydują (Paweł 9.12: „nad […] przebudowami tych krain […] jeszcze się zastanowimy”).
- Sala wyboru klasy: podmiana na jasną — pytanie 198.

## Powiązane
- [[Rejestr decyzji]] (D-262, D-147, D-168, D-202), [[Pytania otwarte]] (198, 200)
- [[Klocki — Blender i Roblox]], [[Kierunek artystyczny]], [[Selektor bohatera]]
