---
status: propozycja
---
# Wskazówki celu dla nowego gracza

> **17.12.2026 — usunięte z gry.** Karol po własnym przejściu: „Wywal zupełnie te GOALE”. Pakiet zdjęty z listy wydania
> (`tools/publikacja_bc.json` → `poza_wydaniem`), kontener `Workspace/WskazowkiGry` usunięty ze Studio. Źródła zostają
> w repo (testy innych pakietów czytają `ustawienia.json`); powrót = `python -B swiat/wskazowki_gry/zbuduj.py` i wpis
> na liście wydania.

> **30.11.2026 — bez treningu.** Kroki `d_trening` / `d_trening_miasto`, cel `trener`, pola stanu `trenowal` / `trening_wzmacnia` i źródła `trening`, `trenerzy`, `atrybut_treningu`, `stan_gracza_trening` usunięte: po przegranej wskazówka mówi zawsze „słabszy potwór” (w krainie) albo TELEPORT (w mieście).

> **26.11.2026 (sala treningowa):** „potrenował” = atrybut gracza `TreningAFK` (stanowiska AFK, skrypt Pawła
> `src/server/TreningAFK.server.luau`), a nie `TreningGra` mini-gier — mini-gry są wyłączone z gry
> (`swiat/trening_proba`, `mini_gry.w_grze = false`). Tekst kroku `d_trening_miasto`: „Potrenuj u trenera — E i wybierz ćwiczenie”.

**Status: propozycja** (17.11.2026, raport przejścia gry `swiat/przejscie_gry/RAPORT_PRZEJSCIA.md`, M3: „brak celu
w pierwszej minucie”). Teksty i kolejność kroków nie są kanonem — do decyzji Karola i Pawła.

> **W skrócie.** Kontener `Workspace/WskazowkiGry` (atrybut `Wygenerowane`) z samym kodem klienta. U góry ekranu
> mała linijka celu z krzyżykiem (jedno kliknięcie chowa wskazówki do końca sesji), a do tego strzałka przy przycisku
> TELEPORT albo znacznik ▼ nad celem w świecie. Krok wynika ze stanu gracza, nie ze sztywnego scenariusza. Niczego nie
> wysyła do serwera, cudzych instancji tylko czyta. Schowane w walce, przelocie, chmurach, mini-grze i przy wyborze
> klasy.

## Kroki

| Kiedy | Tekst (z `ustawienia.json`) | Cel |
|---|---|---|
| (a) po wyborze klasy, poza lasem | Otwórz TELEPORT i wybierz Las | strzałka przy TELEPORT |
| (b) w lesie, przed pierwszą wygraną | Podejdź do potwora i wciśnij E | ▼ nad najbliższym potworem (do 160 st) |
| (c) po pierwszej wygranej, ze stanem gracza | Zdobywaj poziomy (masz N) — Strażnik czeka na końcu lasu | ▼ nad Strażnikiem |
| (c) bez stanu gracza | Strażnik Gaju czeka na końcu lasu | ▼ nad Strażnikiem |
| (d) po przegranej, gdy trening wzmacnia walkę | Wróć do miasta i potrenuj u trenera / Potrenuj u trenera… | ▼ nad Kamieniem Powrotu / trenerem |
| (d) po przegranej bez stanu gracza | Spróbuj słabszego potwora — poziom widać nad głową | ▼ nad potworem |
| (e) po Strażniku | Brama otwarta — idź dalej, za arenę Strażnika | ▼ za bramą |
| za bramą | Bagno już wkrótce… (albo „Idź dalej — przed tobą Bagno”, gdy stoi `BagnoPasGra`) | — |
| (e) po Strażniku lasu, gdy stoi Bagno | Brama otwarta — idź do Bagna / w mieście: Bagno otwarte: TELEPORT → Bagno | ▼ za bramą lasu / strzałka |
| w Bagnie | jak w lesie: potwór → „Zdobywaj poziomy (masz N) — Strażnik Topieli na końcu Bagna” → po Strażniku Topieli „Brama do Dżungli otwarta — Dżungla już wkrótce” | ▼ nad potworem / Strażnikiem Topieli / bramą |
| (f) Rybki ≥ cena jajka biomu, w którym jest gracz (w mieście: lasu), i jeszcze żadnego jajka tego biomu (17.11.2026, stoi `PetyProba`) — przed innymi krokami, nie za bramą | od 26.11.2026 (stare inkubatory usunięte, jajka ze scenką Pawła): w mieście: Masz dość Rybek na jajko — stoi przy zagrodzie petów / w lesie: Masz dość Rybek na jajko: Kamień Powrotu → jajko przy zagrodzie / w Bagnie: Masz dość Rybek na jajko Bagna — stoi przy pomoście / w Dżungli: Masz dość Rybek na jajko Dżungli — stoi na tarasie | ▼ nad leśnym jajkiem w mieście / nad Kamieniem Powrotu lasu / nad jajkiem biomu (punkt E jajka, a gdy streaming go nie dał — model) |
| (g) kowal (18.11.2026, stoi `KowalProba`): zapasowy przedmiot (`KowalZapasy` > 0) albo Złoto i materiały na ulepszenie (`KowalMoznaUlepszyc`), jeszcze żadnego ulepszenia (`KowalUlepszen` = 0) — **tylko zamiast (c)**, więc nigdy przed TELEPORT, pierwszą walką, jajkiem, treningiem po przegranej ani bramą | Masz zapasowy przedmiot — rozbierz go u kowala w bazarze / Możesz ulepszyć przedmiot u kowala w bazarze; w lesie i Bagnie: Zapasowy przedmiot do rozbiórki: Kamień Powrotu → kowal / Możesz ulepszyć przedmiot: Kamień Powrotu → kowal | ▼ nad punktem E kowala (`KowalProba/Kuznia/E`) / nad Kamieniem Powrotu |

Biomy (las-pas, Bagno) są w `ustawienia.json` → `zrodla.biomy`: kontener, moduł danych (`Moduly/DanePasa`), Kamień
Powrotu, atrybut pokonanego Strażnika. Biom rozpoznaje się po prostokącie `wejscie` z jego danych (Bagno ma
pierwszeństwo — jego początek leży w prostokącie lasu za bramą). Liczniki walk są osobne dla każdego biomu, więc
w Bagnie kroki zaczynają się od „potwora”, choć w lesie gracz już wygrywał.
**Wygląd Candy Sky (16.12.2026, Paweł: „wszystkie takie podpowiedzi … w naszym stylu”):** linijka celu to granatowa
pigułka z żółtą plakietką GOAL, białym tekstem Fredoka z ciemnym obrysem i czerwonym kółkiem z X (cel dotyku 40 px).
Strzałka przy TELEPORT i znacznik nad celem to żółta strzałka z zestawu (w lewo / w dół). Części bierze z modułu Pawła
`CandyMale` (`StarterPlayerScripts.Client`, `Shared.CandyKit.Male`) — tak samo jak podpowiedzi E. Szerokość pigułki
liczy się z tekstu (`TextService`). Ustawienia: `ui.candy_*` i `ui.etykieta`. Bez modułu zostaje dawny wygląd opisany niżej.
**Od 16.12.2026 wieczór (Karol, D-292: „pasek GOAL czytelniejszy, Candy Sky, dobry na telefonie”):** jak linijka celu
poradnika — biała pigułka (`candy_tlo` Biala), granatowy LuckiestGuy wielkimi literami (`candy_wielkie_litery`), bez
obrysu, pasek 52 px (tekst 20, telefon 15), kółko X 26 px; na telefonie długi cel w dwóch linijkach (`telefon_linie`).

Znaki (dawny wygląd): strzałka przy TELEPORT to „<” w GothamBlack (84 px), a znacznik w świecie to romb z ramki — znaki „◀” i „▼”
gra rysowała zastępczą, malutką czcionką (wspólna próba 17.11.2026).

W mieście kroki (c)–(e) mają wersję z „TELEPORT → Las” i strzałką przy przycisku. Kroki (d) „trening” i (c)
„poziomy” pokazują się tylko, gdy działa `Workspace/StanGracza` (`SerwerStanuGotowy`, a dla treningu
`TreningPodlaczony`) — bez niego trening i poziomy nic nie zmieniają, więc wskazówka by kłamała. Przegrana przestaje
liczyć się do (d), gdy gracz wejdzie na stanowisko Training Center albo wygra kolejną walkę.

## Skąd stan (tylko odczyt)

- atrybuty gracza: `Class`, `Level`, `PokonalStraznikaLasu`, `TreningGra` (stanowisko mini-gry); `Gold`; dla każdego
  biomu z jajkiem (`zrodla.biomy[].atrybut_ceny_jajka` i `atrybut_kupionych_jajek`; punkt celu `zrodla.biomy[].jajko` —
  punkt E jajka ze scenką i jego model, 26.11.2026): `PetyCenaJajka` /
  `PetyCenaJajkaBagna` / `PetyCenaJajkaDzungli` (cena następnego jajka) i `PetyKupioneJajka` / `PetyKupioneJajkaBagna` /
  `PetyKupioneJajkaDzungli` (ile jajek biomu gracz kupił) — pisze je `swiat/pety_proba`; `KowalDostepne`, `KowalZapasy`, `KowalMoznaUlepszyc`, `KowalUlepszen` — pisze je
  `swiat/kowal_proba` (bez kontenera `KowalProba` krok (g) się nie pokazuje);
- walki w lesie: u klienta na `LasPasGra` / `LasPotwory` odtwarzacz ustawia `OstatnieZiarno`, `OstatniWynik` i
  `OstatniStan = "wynik"` — jedna walka na wejście w stan „wynik” z nowym ziarnem (walka przerwana resetem się nie
  liczy); liczniki tylko w pamięci klienta (sesja);
- położenie: prostokąt `wejscie` i `brama.x` z modułu `LasPasGra/Moduly/DanePasa` (bez niego wskazówki zakładają
  „miasto”);
- cele: `LasPasGra/Stan` (potwory, Strażnik), `DanePasa.zaBrama`, `LasPasGra/Punkty/KamienPowrotu`,
  `MiasteczkoBazarGra/Punkty/E training_center` (tablica wejścia treningu zniknęła z mapy 26.11.2026),
  `JajkoKorowePodglad/PunktJajka` (leśne jajko w mieście), `JajkaBiomowPodglad/Punkt Jajko Bagna` / `… Dżungli`;
- ekrany: `HUD` (Pawła — tylko położenie przycisku TELEPORT), `TestWalki2Cutscenka`, `ClassSelect`;
  `TeleportChmury.Trwa`, typ kamery.

## Pliki

| Plik | Co to jest |
|---|---|
| `ustawienia.json` | jedyne źródło: teksty kroków, nazwy instancji innych pakietów, wygląd |
| `dane.py` | generator `zrodla/DaneWskazowek.luau` (+ przypadki wzorcowe); `--sprawdz` |
| `logika_wskazowek.py` | lustro `zrodla/LogikaWskazowek.luau` (wybór kroku, miejsce) |
| `zrodla/KlientWskazowek.client.luau` | klient: linijka celu, strzałka, znacznik, zbieranie stanu, haczyk testowy |
| `sprawdz_luau_wskazowek.py` | kontrola statyczna Luau (reguły jak w `swiat/las_potwory`, SetAttribute tylko na kontenerze, bez FireServer, bez przełączania cudzych ekranów) |
| `zbuduj.py` | budowa w Studio: `--sucho`, `--usun`, `--studio` |
| `testy/test_wskazowek.py` | 26 testów offline (dane, logika, Luau w luau_mini, styki z innymi pakietami, prywatność) |

## Budowa i wyłączenie

```
python -B swiat/wskazowki_gry/dane.py                 # po zmianie ustawień
python -B swiat/wskazowki_gry/testy/test_wskazowek.py # 26 testów, < 1 s
python -B swiat/wskazowki_gry/zbuduj.py --sucho       # bez Studio
python -B swiat/wskazowki_gry/zbuduj.py               # Studio w trybie Edit
python -B swiat/wskazowki_gry/zbuduj.py --usun        # gra wraca do stanu sprzed pakietu
```

Haczyk testowy (klient): `workspace.WskazowkiGry.Sygnaly.SterowanieKlienta:Invoke("stan" | "wylacz" | "wlacz" |
"zeruj" | "ustaw", pole, wartość)`; „stan” podaje też `znacznikNad` (punkt znacznika w świecie, 26.11.2026). Próba w Play: `swiat/przejscie_gry/proba_dymna.py` (punkty D11, D12).

## Czego nie sprawdzono (pakiet napisany bez Studio)

- Nic w grze: wygląd linijki i strzałki, położenie strzałki przy TELEPORT (HUD Pawła może ignorować pasek Robloxa —
  kod przelicza wcięcie), znacznik nad potworem w ruchu, telefon.
- Czy linijka nie zachodzi na panel bohatera lasu (u góry na środku, `PANEL_Y = 8`) — linijka stoi 56 px niżej.

## Do decyzji

- **Teksty i kolejność kroków** (propozycja) — czy (c) ma prowadzić do Strażnika od razu po pierwszej wygranej.
- **Wyłączenie na stałe:** dziś krzyżyk działa do końca sesji (bez zapisu). Zapis w profilu gracza — razem ze stanem
  gracza.
- **Bór (stary las):** traktowany jak miasto (krok „TELEPORT → Las”), bo wskazówki znają tylko las-pas.
