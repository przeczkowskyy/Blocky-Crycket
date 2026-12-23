# Potwory Gór — szkice (Blender, bez Higgsfielda)

Status: **Kamienny Pasterz przyjęty jako wzór stylu (D-314, Paweł 20.12.2026); cztery potwory przyjęte po poprawkach (D-315); klipy — wersja 1; umiejętności — wersja 2 do oceny (21.12); Galewing Eagle zastąpił Windcairna (D-316, D-317; efekty orła w wersji 2 do oceny)**. Opis krainy: `B&C/Gra/Góry — plan krainy (propozycja).md` (§3). W grze i w Studio tego nie ma.

| Plik | Co |
|---|---|
| `podglad/straznik.jpg` | Kamienny Pasterz: przód, bok, tył i jedna skala z kotem oraz Strażnikiem Pustyni |
| `podglad/potwory.jpg` | Cztery potwory: przód, tył i jedna skala z kotem oraz Pasterzem |
| `baran_dzwonnik.py`, `swistak_skalnik.py`, `kopczyk_wichrow.py`, `yeti_szronobrody.py` | Bellhorn Ram, Cragtooth Marmot, Windcairn (archiwum: wymieniony na orła, D-317; nie ma go w `IDS`), Rimebeard Yeti: `zbuduj()` zwraca `Stwor`; bez klipów |
| `orzel_wichroskrzydly.py`, `podglad/orzel.jpg` | Galewing Eagle — Mag Gór zamiast kopczyka (D-317): model, 9 klipów w `klipy/orzel_wichroskrzydly.py`; plansza z `render.py orzel`; w Studio od 21.12 na miejscu kopczyka (`IDS[2]` w `wdroz.py`): pokaz w trzech zagrodach Windy Pass i próbne walki |
| `kamienny_pasterz.py` | model: `zbuduj()` zwraca `Stwor` (18 kości, zaczepy, bryły); bez klipów |
| `granit.py` | własny język brył rodziny Gór: `glaz`, `turnia`, `lupek`, `dachowka`, `podmuch`, `sopel`, `runa`, `slepia`, `czapa`, `dzwon` i paleta |
| `klipy/<id>.py` | klipy potwora: `dodaj(p)`, `CHWILE` (klatki trafień), `KROK_STUDY` (studów na cykl chodu); `klipy/narzedzia.py` — krzywe, poza z warstw, zapis klucza co klatkę |
| `podglad/klipy_<id>.mp4` | film wszystkich klipów potwora, jeden po drugim |
| `podglad/efekty_<id>.mp4` | umiejętności potwora w próbnej walce, nagrane w Play (`video_capture` Studio MCP + `do_gry/proba_film.luau`: walka w czasie ręcznym, okna wokół umiejętności odtwarzane w prawdziwym tempie; cięcie w ffmpeg według czasów zwróconych przez skrypt) |
| `podglad_klipu.py` | filmy i arkusze klatek klipów; `--zloz` skleja film do `podglad/` |
| `do_gry/wdroz.py` | droga do Studio: `siatki` → `wgraj` → `wstaw` → `szablon` → `klipy` → `pokaz` (potwory na szkicu pasa), `walka`, `usun`; stan zasobów w `do_gry/zasoby.json`, próbki klipów w `do_gry/dane/` |
| `do_gry/PokazPotworow.client.luau` | pokaz na mapie, tylko w Studio: potwory krążą po zagrodach i pokazują ruchy, gdy gracz podejdzie |
| `render.py` | rendery i plansza; silnik wspólny z `swiat/pustynia_potwory/render.py` |

    python -B swiat/gory_potwory/render.py robocze            # trzy ujęcia do folderu tymczasowego
    python -B swiat/gory_potwory/render.py straznik           # plansza podglad/straznik.jpg
    python -B swiat/gory_potwory/render.py potwory            # plansza podglad/potwory.jpg

**Wersja 3 (20.12.2026):** Paweł o szkicu 2: wygląd i atrybuty w porządku, ale Pasterz ma mieć „swój look/styl”, a nie być „przerysowaną kopią strażnika pustyni z lekko zmienionymi modelami”; wybrał nową bryłę. Przyczyna podobieństwa: wersje 1 i 2 składały się z cegiełek Pustyni (`blok`, `pylon`, `rysa`, `slepia`, `brwi`). Wersja 3 ich nie używa.

## Zasady rodziny Gór (wzór: `kamienny_pasterz.py`, D-314)
Pustynia to **budowla**: równe ciosane płyty z fazą, symetria, zygzakowate rysy, twarz-maska z ciężką brwią, pięści z palcami. Góry to **skała**:
- **Głazy w fasetach** (`glaz`): każdy inny, bez prostych kątów. Dłoń to jeden głaz z kciukiem, stopa to płaski kamień bez palców.
- **Warstwy łupka** (`lupek`): płyty o nierównym obrysie ułożone jedna na drugiej albo jak dachówki (brzuch, kaptur).
- **Turnie** (`turnia`): poszarpany szczyt z krzywym czubkiem i nierówną linią śniegu.
- **Asymetria:** lewa i prawa strona różnią się kształtem głazów; sylwetka jest zgarbiona albo przechylona.
- **Twarz w mroku:** czarna wnęka i dwa świecące półksiężyce (`slepia`), bez brwi i bez rzeźbionej maski.
- **Znak krainy: spirala** (`runa`, znak wiatru i rogu) zamiast zygzaka. Świeci tylko lodowy błękit: oczy, spirale, latarnia, serce dzwonu.
- **Sople sześciokątne** (`sopel`), mech jako miękkie kępy jak runo, śnieg tylko jako czapy na wierzchu.
- **Kolor:** liliowy granit w trzech tonach, mech w trzech tonach, stary brąz oszczędnie; jeden żywy akcent — czerwony sznur.
- **Dzwon** jest znakiem krainy: każdy potwór Gór może mieć brąz albo dzwonek.
- **Każdy potwór od zera (D-314):** własna bryła i układ ciała; nie przerabiać modeli ani układów potworów Pustyni i nie importować brył z `swiat/pustynia_potwory/` poza klasą `Stwor`, geometrią elipsoidy (`na_el`) i silnikiem renderu.
- **Oczy bez wnęki:** na łbie z ciemnego głazu powieka ma kolor łba i jest płytka (`slepia(..., powieka="bazalt", pow_gl=0.2)`).

## Klipy (wersja 1, 20.12.2026)
    python -B swiat/gory_potwory/podglad_klipu.py <id> <folder poza repo> wszystkie     # film i arkusz 8 klatek każdego klipu (ok. 30 s na klip)
    python -B swiat/gory_potwory/podglad_klipu.py <id> <folder poza repo> --zloz        # arkusz wszystkich klipów + podglad/klipy_<id>.mp4

- Klip to funkcja `fn(q, f)`: dopisuje obroty (`q.obr`) i przesunięcia (`q.prz`) kości w klatce `f`; warstwy się sumują. `q.wokol` pochyla tułów wokół linii stóp albo bioder, żeby stopy zostały na ziemi.
- Rig nie ma skali w klipach. Rzeczy, które mają zniknąć (wiatr kopczyka przy upadku), zjeżdżają pod ziemię; w grze kod je wygasi.
- Pętla z pełnym obrotem kończy się na 360°, nie na 0. Kontrola biblioteki pisze wtedy „pętla skoczy” — to fałszywy alarm (kopczyk).
- Kamień 3 kopczyka (głowa z oczami) nigdy nie kręci się wokół osi.
- Doskoki (szarża barana, skok świstaka, dysk i krąg kopczyka) mają robocze odległości; do zmierzenia na scenie walki.
- Efektów w klipach nie ma: sopel, zaspa, stożek szronu, kręgi dzwonu, błysk zębów dojdą w grze.

## W Studio (21.12.2026)
    python -B swiat/gory_potwory/do_gry/wdroz.py siatki|wgraj|wstaw|szablon|klipy|pokaz [id …]

- Wgrywanie tylko w trybie Edit i tylko za zgodą człowieka (Paweł 21.12: „Tak, wgraj”). Zmieniony klip: samo `klipy <id>`; zmienione kości albo zaczepy: także `szablon <id>`.
- Kontenery: `ReplicatedStorage/GoryPotwory` (rigi, dane klipów, skrypty; atrybut `Wygenerowane`) i wspólna biblioteka `ReplicatedStorage/SiatkiPotworow`.
- Strefy pokazu pochodzą z `swiat/gory_pas/znaczniki.json`, przesunięte o `PRZESUN_X = 600` tak jak szkic pasa w Studio.
- Kamienny Pasterz: kostur, dzwon i latarnia są w klipach ustawiane na końcu klatki (`_wbity`, `_wreku`, `_wisi` w `klipy/kamienny_pasterz.py`); tułów i prawa ręka nie dostają obrotów ry / rz w klipach z wbitym kosturem.
- W świetle gry granit potworów jest bledszy niż w Blenderze.

## Góry w grze (23.12.2026)
Prawdziwe walki, nagrody i Strażnika daje `swiat/gory_pas_gra` (D-328). Ten pakiet dostarcza rigi, klipy i `EfektyGor`.
Portrety do karty przeciwnika: `python -B swiat/gory_potwory/render.py portrety` → `swiat/test_walki2/ikony/<id>.png` (gotowe, jeszcze niewgrane).

## Próbne walki i efekty (21.12.2026)
    python -B swiat/gory_potwory/do_gry/walka.py [--ziaren 300]     # tabela wygranych klas wzorcowych (bez Studio)
    python -B swiat/gory_potwory/do_gry/wdroz.py walka              # do Studio (tylko Edit)

- W Play (tylko Studio) przy potworze na szkicu pasa jest przycisk „Fight”. Walka idzie na prawdziwym silniku i odtwarzaczu, bez łupu i zapisu.
- `walka.py` → `POTWORY`: baza z Lasu, klasa, poziom, modyfikatory i wygląd umiejętności (`um`: umiejętność silnika → klip i nazwy efektów). Od 23.12.2026 liczby bierze z `swiat/gory_pas_gra/przeciwnicy.py`, więc próba i gra walczą tak samo.
- `EfektyGor.luau`: pociski `sopel`, `oddech` (oddech yeti i rząd sopli z ziemi), `wiatr` (z latarni Pasterza), `fala_dzwonu`, `owca_bieg`, `piora` i `klatka_pior` (orzeł, wersja 2: wachlarz piór ze smugami wiatru i trafienie `piora_trafienie`; klatka z lodowymi prętami stoi przez całe ogłuszenie — ozdoba `klatka_pior` w `M.WYGLADY` zamiast pnączy silnika, podpięta polem `wyglady` w `walka.py`); wybuchy `lod_gor`, `szron` (szczęki z sopli), `granit`, `dzwon`, `dzwon_wielki`, `krysztal`, `zaspa`, `sniezny_glaz`, `owca` (powala cel), `klatka_trafienie`; aura `gwizd` (z echem); `M.nowaWalka(fx)` — strażnik nory świstaka przy uniku. Każde wywołanie dopisuje się do atrybutu `OstatnieEfektyGor` na `Workspace/GoryWalka`.
- **Pasterz, 21.12 wieczór (do oceny, pytanie 268):** Bell Toll w wersji 3 — `grzebienFali` (słupki ze stopą i półprzezroczystą taflą, drgają jak wykres dźwięku) zamiast płaskich łuków, grubsze pierścienie (`pierscienLot` działa też w pionie), przy celu dźwięk bije w górę. Kamienna owca: tabela `OWCA` (39 brył, kształty `kula` / `blok` / `walec`, grupy z osiami w `OWCA_OSIE`: łeb, nogi, dzwonek, ogon; `OWCA_LEB` powiększa łeb). Owca zatrzymuje się 3,5 studa przed środkiem celu, bo rogi sięgają 3,2 studa przed jej środek.
- Nagrywanie (`proba_film.luau`): scena pokazuje się kilka sekund po starcie walki, skrypt czeka 6 s na stojącym czasie; przed nagraniem warto raz puścić `proba_skan.luau`. Ekran wyboru rasy (`PlayerGui.ClassSelect`) trzeba ukryć u klienta.
- Podgląd efektu bez Play: `do_gry/podglad_efektu.luau` (wiersz `USTAW`, tryb Edit; na końcu `usun = true`).
- Próba w Play w czasie ręcznym: `do_gry/proba_skan.luau` (lista umiejętności potwora w walce) i `do_gry/proba_krok.luau` (przewiń do chwili τ i podaj kamerę do zrzutu), oba w datamodelu Client. Ziarno walki: atrybut `ZiarnoTestowe` na `Workspace/GoryWalka` po stronie serwera. Konsola Studio dostaje z `require` osobną kopię modułów, dlatego sceną steruje uchwyt `Proba`.
- Zmiana efektu wymaga `wdroz.py walka` w Edit i nowego Play.
- **Umiejętność „z miejsca”** (potwór nie podbiega): w `walka.py` wpis z `"styl": "pocisk"` i własnym pociskiem; klip musi wypuszczać efekt w klatce 13 (`CHWILE`), bo silnik wyrównuje tę klatkę do ok. 0,4 s i przyspiesza dłuższy zamach nawet 2,5 raza. `predkosc` 12–16 daje lot 0,6–0,7 s. `"odstep": n` w `POTWORY` odsuwa potwora od gracza o n studów.
- Efekt, który ma wychodzić z potwora przez cały czas (wiatr z latarni, oddech), czyta co klatkę zaczep `Punkt_Pocisk` napastnika (`aktorPrzy`, `zaczep`).
- Powalenie celu (`powalenie`) i nora (`straznikNory`) działają w kroku efektów, po pozach i klipach sceny — nie zmieniają wspólnego silnika. Do gry trzeba je przenieść do silnika (pytanie 268).
- `WalkaKlient` stawia pod sceną tymczasową posadzkę w modelu areny (odtwarzacz chowa obce części w pudle sceny); zniknie, gdy Góry dostaną arenę walk.

## Do zrobienia
Ocena klipów i umiejętności w wersji 2 przez Pawła (pytanie 268); ocena efektów orła w wersji 2; nazwa „Windcairn” w strefie Windy Pass na szkicu pasa (`swiat/gory_pas/plan.py`); set Maga (pytanie 269); liczby potworów i własna arena walk (warstwa gry); kolory potworów pod światło gry; film Pasterza bez nowego klipu `unik`.
