---
status: propozycja
tags: [technika]
---
# Umowa agentów

Techniczna strona gry z [[Polecenie Pawła 25.12.2026]]: co budujemy, kto co robi, jak części się łączą. Gra po angielsku, kod i komentarze po polsku.
Zasady skilli: plik `Crycket11/KONTRAKT.md`. Opis gry dla ludzi: [[00 Start]].

## Druga runda ([[Uwagi Pawła po pierwszym graniu 25.12.2026]])
**Ta część ma pierwszeństwo przed resztą notatki.**

### Świat: jeden ciąg, bez portali
- Jeden korytarz między ścianami: **rząd sześciu zagród** (najdalej w +Z) → pusty plac → łąka → pustynia → candy (coraz dalej w −Z). Gracz przechodzi z pasa do pasa na nogach, bez ekranu przejścia.
- **Lobby i wszystkie boiska mają tę samą orientację**, różnią się tylko przesunięciem w Z. Bramka każdego pasa stoi przy −Z.
- Zagrody mają wejście w −Z (na plac). Kotek startuje na placu i patrzy w −Z, na pasy. Lewa i prawa strona placu są puste.
- Sklepy stoją na końcu placu, po bokach wejścia na łąkę, przodem do zagród. Środek jest wolny i widać przez niego boisko.
- Z pasa do pasa przechodzi się po obu stronach bramki. Nad przejściem łuk z nazwą następnego pasa i wymaganą siłą.
- **Skille grają zawsze w jednym miejscu świata** (`BoiskoDane.CF`), więc to świat się przesuwa: przed strzałem pas, na którym stoi gracz, trafia dokładnie w `BoiskoDane.CF`. Robi to `Swiat.kotwicz(nr)`, rzadko, raz po zmianie pasa.
- Wszystkie trzy pasy i lobby są zbudowane naraz. Budżet razem: do 3000 instancji. Żywa siatka bramki (`Bramka.em`) tylko na czynnym pasie, bo edytowalnych siatek może być naraz 8.

**`wspolne/Swiat.luau`** (MAPA):
- `Swiat.nr` — który pas stoi w `BoiskoDane.CF` (na starcie 1); `Swiat.pas(nr) → CFrame` układu boiska tego pasa; `Swiat.lobby() → CFrame` układu lobby. Nigdy nie zapamiętuj ich wyniku na stałe.
- `Swiat.Z[nr]` — przesunięcie: punkt boiska = punkt lobby − `V3(0, 0, Swiat.Z[nr])`.
- `Swiat.gdzie(p) → nr` — `p` w układzie lobby; 0 = plac. Granica pasa to jego tylna linia (`TYL`).
- `Swiat.wypchnij(p, r) → p` — kolizje całego świata w układzie lobby (sklepy, zagrody, ściany, płoty, bramki, trybuny).
- `Swiat.dodaj(folder | funkcja(v))` — co ma jechać ze światem przy przesunięciu. Części liczone co klatkę ze `Swiat.pas/lobby` też mogą tu być, niczego to nie psuje.
- `Swiat.kotwicz(nr) → Vector3` — przesuwa świat i zwraca, o ile (zero, gdy nic nie trzeba).
- `LobbyDane.CF` zostaje jako wartość na start (używa jej serwer). U klienta: `Swiat.lobby()`.
**`Boisko.nowe(rodzic, strefa)`** — metody jak dotąd, buduje się w miejscu swojego pasa. Nowe: `s:czynne(tak)` (piłka i żywa siatka). `s:nastroj` i `s:fala` woła się tylko na czynnym; niebo i sąsiednie pasy załatwia MAPA.
**`LobbyDane`**: `BRAMY` znikają. `ZAGRODY[i].ulepsz = { p, r }` — miejsce przed zagrodą, gdzie wciska się E. `Lobby`: `s:mojaZagroda(nr)` — świecący krąg w tym miejscu, tylko u właściciela.

### Kto co robi teraz
| Kto | Pliki (tylko on je zmienia) |
|---|---|
| **MAPA** | `wspolne/LobbyDane`, `Lobby`, `Boisko`, `BoiskoDane`, `Swiat` (nowy), `Strefy/*` |
| **LOGIKA** | `wspolne/Katalog`, `wspolne/Wzory`, `serwer/**`, `narzedzia/balans/**` |
| **EKRAN** | `klient/Interfejs/{init,Hud,Okna,Pokaz,Baza}`, `wspolne/{Atlas,Grafiki}` (bez banerów) |
| **NOTATNIK** | `klient/Interfejs/Ksiega`, `klient/Notatnik` (nowy), `klient/Rzeczy`, `wspolne/Postac`, `modele/notatniki.py`, `wspolne/Modele/Notatniki/*` |
| **KAPSULA** | `klient/Otwieranie`, `wspolne/Zwierzaki/**`, `modele/zwierzaki*.py` |
| **DZWIEK** | `klient/Dzwiek`, `swiat/strzaly_dzwiek/**` |
| **sesja główna** | `klient/init.client`, `Inni`, `Trening`, `Podpowiedzi`, `Aura`, `Obroncy`, banery skilli, złożenie, dokumenty, git |

### Funkcje na styku
- `Wzory.cenaMiejsca(miejsca) → cena | nil`; akcja serwera `"zagroda", "powieksz"` → `{ miejsca, dochod }`. Pole stanu `miejsca` (na start 5, najwięcej 20) zapisuje się.
- `Wzory.ladowanie(predkosc)` — ile drogi na sekundę dolicza się do szczęścia. Klient i serwer używają tej samej.
- `Wzory.klasa(id, wariant, rozmiar) → 1–5` (kolejność `K.RZADKOSCI`) — barwa orbu.
- `Poz`: pozycja zawsze w układzie lobby, także na boisku; `co`: 0 nic, 1 trenuje, 2 czyta notatnik, 3 prowadzi piłkę, 4 strzela.
- `hud:szczescie(x, maks, skill, tempo)` — `tempo`: ile razy szybciej niż bez butów ładuje się szczęście.
- `hud:bramkarze(lista | nil)` — `{ { p = Vector3 w świecie, nazwa, sila, ma = czy gracz go pokona }, … }`; zastępuje `hud:bramkarz`.
- `pokaz:lot(x, u, kolor, skad)` — `skad`: miejsce piłki w świecie; stamtąd lecą małe koniczynki. `pokaz:lot(nil)` chowa.
- `Notatnik.graj({ id, m = model z Rzeczy.notatnik }) → n`; `n:wynik(w)`; `n:ustaw(t, dt, cf) → pozy` (`cf`: kotek w świecie; wynik trafia wprost do `Postac:ustaw`, np. `{ czyta = 0–1 }`); `n:rysuj(R)` po ustawieniu kotka; `n:kamera() → CFrame, FOV`; `n:usun()`. Napisy: `ksiega:notatnik(t, w, skad, koniec)` jak dotąd.
- Banery skilli: `B.obraz(rodzic, "baner_" .. id, …)`; numery wpisze sesja główna. Dopóki ich nie ma, baner składa się z barw i ikony skilla (`Skille.A[id]`).

### Okno Studio
Gdy w oknie gra Paweł, `okno.py` kończy się **kodem 4** i niczego nie rusza. Nie obchodź tego, pracuj poza Studio: `narzedzia/podglad` rysuje moduły bez niego, a testy czystych funkcji idą w `luau.exe`.

## Pętla gry
1. **Lobby:** zagrody graczy, trzy sklepy, trzy bramy stref. Gracz biega rudym kotkiem.
2. **Trening:** klawisz 1 → kotek stawia bramkę, staje naprzeciwko i sam w nią kopie. Każde kopnięcie: +siła i pasek poziomu. Lepsza bramka = więcej siły.
3. **Strefa (boisko):** od każdego kroku rośnie szczęście, od ×1 do maksimum strefy. Koci obrońcy gonią: lekko wybijają piłkę albo ją przejmują i wykopują na początek strefy (szczęście wraca do ×1).
4. **Strzał** (można wcześniej, ale to się nie opłaca): gra animacja skilla. W locie piłki szczęście dolicza się aż do `szczęście strefy × szczęście skilla`.
5. **Wynik:** gol, gdy `siła gracza ≥ siła bramkarza`. Bez losowania. Nad bramkarzem stale widać wymaganą siłę.
6. **Nagroda po golu:** odrzucona piłka zmienia się w kapsułę, trzęsie się, otwiera, wypada orb światła i losuje się zwierzak („1 in N”; im większe szczęście, tym rzadszy). Zwierzak idzie do zagrody i daje monety na sekundę.
7. **Monety** (PAWS) → buty (szybkość), bramki (siła za kopnięcie), notatniki (losują skill). Skill daje siłę i mnożnik szczęścia.

## Jak stoi świat
- **Wszystko rysuje klient.** Serwer trzyma stan gracza i liczy wyniki.
- **Lobby** jest wspólne: `LobbyDane.CF`, daleko od boiska. Widać innych graczy i ich zagrody.
- **Strefa jest prywatna:** każdy klient rysuje swoje boisko zawsze w tym samym miejscu (`BoiskoDane.CF`), tylko w innym wystroju. Skille grają na nim bez zmian. W pamięci jest najwyżej jedna strefa.
- Układ boiska: bramka przy z = −33, tył boiska z = `TYL` (+58), gracz startuje przy z = 50. Układ lobby: opisuje go `LobbyDane`.
- Kamera wszędzie krąży wokół kotka tak, jak obróci ją gracz (`klient/Kamera.luau`). Skill, kapsuła i notatnik przejmują ją na chwilę: `Kamera.scena()`, potem `Kamera.wroc` albo `Kamera.postaw`.
- Scena strzału (`gotowa` w `init.client.luau`) buduje się w tle ok. 5 s. Na placu powstaje od razu ta dla najdalszego bramkarza, którego gracz już pokona.
- Postać gracza: niewidoczny znacznik z Humanoidem (`serwer/Start.server.luau`), kotka rysuje `Postac.luau`. Ruch liczy klient, kolizje to listy kół i prostokątów, nie fizyka.

## Kto co robi
| Kto | Pliki (tylko on je zmienia) |
|---|---|
| **MAPA** | `wspolne/LobbyDane.luau`, `wspolne/Lobby.luau`, `wspolne/Boisko.luau`, `wspolne/BoiskoDane.luau`, `wspolne/Strefy/*.luau` |
| **LOGIKA** | `wspolne/Katalog.luau` (liczby), `wspolne/Wzory.luau`, `serwer/**`, `narzedzia/balans/**` |
| **MODELE** | `modele/*.py`, `wspolne/Modele/**` (oprócz `init.luau`) |
| **ZWIERZAKI** | `modele/zwierzaki*.py`, `wspolne/Zwierzaki/**`, `klient/Otwieranie.luau` |
| **MECZ** | `pojedynek/Ataki/zwykly/**`, `pojedynek/Obrony/zwykla/**`, `klient/Obroncy.luau`, `wspolne/Skladanka.luau`, `pojedynek/Wspolne/**` |
| **sesja główna** | `klient/init.client.luau`, `klient/Interfejs*`, trening, notatnik, okna, grafiki, złożenie całości, dokumenty, git |

Cudzego pliku nie zmieniasz. Potrzebna zmiana → napisz w raporcie końcowym. Nikt poza sesją główną nie robi commitów, nie rusza sejfu `B&C/`, panelu ani `assets/manifest.json`.

## Wspólne części
- `Katalog.luau` — wszystkie przedmioty, skille, strefy, zwierzaki. **`id` są stałe**; liczby stroi LOGIKA.
- `Modele/init.luau` — siatki z tabel: `Modele.nowy(dane, skala) → { dom = Folder, cz = { { m = MeshPart, kosc = "..." } }, st = { [kosc] = Vector3 } }`. Format danych jest ten sam co w `DaneKota.luau` (tysięczne części studa, trójkąty z numerem barwy). Kształty wczytują się raz, potem są kopiowane.
- `Liczby.luau` — `skrot(n)`: duże liczby z literą (12.3K).
- `L.siatka()` (w `pojedynek/Wspolne/Klocki.luau`) — **jedyny sposób na nową siatkę.** U gracza w Play działa naraz tylko 8 edytowalnych siatek; dziewiąta kończy się błędem „memory budget limits” i lobby się nie wczytuje. Kolejka daje najwyżej 5 i zwalnia miejsce po upieczeniu. Nie wołaj wprost `AssetService:CreateEditableMesh()`. W Edit tego limitu nie widać.
- `Grafiki.luau` — numery wgranych obrazów (sesja główna).
- Arkusze wzorów (Higgsfield, 25.12): `assets/raw/Crycket11/gra1_buty.png` (12 butów), `gra2_bramki.png` (9 bramek), `gra3_zwierzaki.png` (12 zwierzaków), `gra4_ikony.png`, `gra5_okna.png`. Kolejność na arkuszu = kolejność w `Katalog.luau`, rzędami od lewej.

## Moduły i ich funkcje
**LobbyDane** (MAPA): `CF`; `START` (Vector3 w układzie lobby); `SKLEPY = { buty, bramki, notatniki }`, każdy `{ p = Vector3, r = promień wejścia, kasa = CFrame sprzedawcy }`; `BRAMY = { trawa, pustynia, candy }`, każda `{ p, r }`; `ZAGRODY[1..6] = { cf = CFrame środka (−Z to wejście), szer, gl }`; `KOLIZJE = { { x, z, r } | { x, z, sx, sz, kat } }`; `GRANICE = { x0, x1, z0, z1 }`.
**Lobby** (MAPA): `Lobby.nowe(rodzic) → s`; `s:ustaw(t, dt, { gracz = Vector3 })` (sprzedawcy, bramy, ozdoby); `s:pokaz(tak)`; `s:tabliczka(nr, tekst)` — podpis zagrody.
**Boisko** (MAPA): `Boisko.nowe(rodzic, strefa)`; dotychczasowe metody bez zmian (`ustaw`, `ustawPilke`, `oddaj`, `nastroj`, `fala`, pola `bramka`, `pilka`, `domBramki`), do tego `s:usun()`. `strefa`: `"trawa" | "pustynia" | "candy"`.
**Zwierzaki** (ZWIERZAKI): `Zwierzaki.nowy(id, wariant, rozmiar) → z`; `z:ustaw(cf, { t, dt, bieg, skok })`; `z:sylwetka(tak)`; `z:pokaz(tak, rodzic)`; `z:usun()`. `Zagroda.nowa(rodzic, zagroda)` (wpis z `LobbyDane.ZAGRODY`, liczone od `LobbyDane.CF`); `:pety(lista)`; `:ustaw(t, dt)`; `:usun()`.
**Otwieranie** (ZWIERZAKI): `Otwieranie.graj({ wynik, pilka = CFrame, kotek = CFrame, kamera, napis = function(co, dane) end }) → o`; `o:ustaw(dt) → koniec?`, `o:kamera() → CFrame, FOV`, `o:przyspiesz()`. `wynik = { id, wariant, rozmiar, szansa, dochod, nowy }`. Napisy rysuje interfejs: moduł woła `napis("tasma", { szansa, nazwa })`, `napis("wynik", wynik)`, `napis("koniec")`.
**Obroncy** (MECZ): `Obroncy.nowe(rodzic, strefa) → s`; `s:ustaw(t, dt, { p, v, pilka, ma }) → nil | { co = "wybita", v = Vector3 } | { co = "wykopana" }`; `s:reset()`; `s:pokaz(tak)`; `s:usun()`. Pozycje w układzie boiska.
**Skladanka** (MECZ): `S.zbuduj(atak, obrona, gol, silaA, silaO)`; dwie ostatnie to prawdziwe liczby na planszach.
**Wzory** (LOGIKA): czyste funkcje, te same na serwerze i u klienta: `silaRazem(stan)`, `szybkosc(stan)`, `zaKopniecie(stan)`, `xpMax(poziom)`, `szczescie(strefa, skill)`, `szansa(...)`.

## Sieć (`ReplicatedStorage.Siec`, tworzy serwer)
- `Akcja` (RemoteFunction): `(nazwa, ...) → ok, wynik | "powód po angielsku"`
  - `"kup", "buty"|"bramki"|"notatniki", id` · `"zaloz", "buty"|"bramki"|"skille", id` (skill `"zwykly"` = bez skilla)
  - `"otworzNotatnik", nr` → `{ skill, rzadkosc, szansa, nowy }`
  - `"strefa", id | nil` (wejście i wyjście) · `"strzal", szczescie` → `{ gol, sila, wymagana, szczescie, pet = wynik | nil }`
  - `"zagroda", "wstaw"|"zdejmij"|"najlepsze"|"sprzedaj", uid`
- `Kop` (RemoteEvent, klient → serwer): jedno kopnięcie treningowe; serwer pilnuje tempa.
- `Stan` (RemoteEvent, serwer → klient): kawałek stanu do scalenia; pierwszy raz całość.
- `Publiczne` (RemoteEvent, serwer → wszyscy): `{ [userId] = { nazwa, zagroda = nr, pety = lista, but, skill, poziom } }`, tylko zmiany; `false`, gdy gracz wyszedł.
- `Poz` (UnreliableRemoteEvent): pozycja kotka w lobby, serwer rozsyła innym.

**Stan gracza:** `monety, sila, poziom, xp, xpMax, buty = { [id] = true }, but, bramki = { [id] = true }, bramka, notesy = { id, … }, skille = { [id] = ile }, skill, zagroda = { pet, … }, plecak = { pet, … }, miejsca, nrZagrody, strefa, dochod`. Pet: `{ uid, id, wariant, rozmiar, dochod }`.

## Praca na jednym komputerze
Komputer jest obciążony: **jedno okno Studio i jeden Blender naraz.** Przed użyciem weź zamek, po użyciu oddaj:
```
python -B Crycket11/narzedzia/zamek.py wez studio <KTO>      # kod 3 = zajęte, rób coś innego i wróć
python -B Crycket11/narzedzia/zamek.py oddaj studio <KTO>
```
Tak samo `blender`. Zamek sam wygasa po 6 minutach; nie trzymaj go podczas pisania kodu.
- Okno Studio: tylko `Crycket11.rbxl`, przez `narzedzia/okno.py` (`wgraj`, `luau`, `zrzut`…). Okna CatCraftia nie dotykać.
- Swój moduł pokazuj w trybie Edit w folderze `workspace.Podglad_<KTO>` i kasuj go po sobie. Kamera i zrzut: `zrzut_edit` w `okno.py`.
- Sprawdzenie składni: `luau-compile.exe --null <plik>` (ścieżka w zleceniu).
- Polecenia do ok. minuty. Obrazy oglądaj na jednej planszy zbiorczej, nie po jednym.

## Styl
Candy Sky: gładkie, błyszczące, grube kształty jak zabawki, czyste plamy barw. Bez kolczastych gwiazdek. Żółty wychodzi w Roblox zielonkawo, a krem szaro, więc palety o ton cieplejsze. Budżet na telefon: lobby do ok. 2500 części, strefa do ok. 900, zwierzak do 1500 trójkątów, but do 900, bramka do 2000.
