---
status: propozycja
tags: [produkcja, zadania, sesje, walka]
---
# Podział pracy — efekty umiejętności 2026-12-23

## Opis
Polecenie Pawła (22.12.2026, D-326): efekt każdej umiejętności potworów i gracza przerobić według arkusza referencyjnego, w kilku sesjach naraz, każda swoją krainę, a potem umiejętności gracza. Arkusze są gotowe (62). Podział i kolejność to propozycja agenta.

**Zasada: jedna umiejętność = jeden arkusz = własny plik `Scenka<Nazwa>.luau`.** Dzięki temu sesje nie wchodzą sobie w pliki.

## Kto co robi

| Sesja | Kraina | Potem gracz | Stan |
|---|---|---|---|
| 1 | Las (2) | Wojownik (7) | gotowe 23.12 |
| 2 | Bagno (7) | Zwiadowca (7) | gotowe 23.12 (zrobiła sesja 1) |
| 3 | Dżungla (7) | Mag (7) | gotowe 23.12 (zrobiła sesja 1) |
| 4 | Pustynia (11) | — | gotowe 23.12 (zrobiła sesja 1) |
| 5 | Góry (11) | — | gotowe 23.12 (orzeł i pasterz: sesja 5; baran, świstak i yeti: sesja 1) |

**Najlepiej dwie sesje naraz, najwyżej trzy.** Studio i kolejka do Play są jedne, a komputer liczy też podglądy. Sesja, która skończy, bierze następny wolny wiersz.

## Jak zrobić jedną umiejętność
1. Przeczytaj `swiat/test_walki2/README.md`, część „Nowy efekt umiejętności = jeden plik”: kolejność pracy, klocki, polecenia. Wzory: potwór `ScenkaTroll.luau`, `ScenkaStraznik.luau`, gracz `ScenkaWojownik.luau`.
2. Obejrzyj arkusz (`assets/refs/vfx_umiejetnosci/<klucz>.jpg`) i jego opis (`arkusze.py <klucz>`).
3. Złóż przedmioty z klocków i porównaj z arkuszem, dopiero potem układaj ruch.
4. Gotowe, gdy:
   - [ ] co najmniej sześć z ośmiu elementów arkusza widać w grze i wyglądają jak na arkuszu,
   - [ ] kot jest widoczny w chwili trafienia, a jego twarz 0,3 s później,
   - [ ] trafienie, krytyk i unik sprawdzone, także u pozostałych dwóch klas,
   - [ ] stan na głowie nie wchodzi pod paski życia i nie zasłania oczu,
   - [ ] najwyżej 130 klocków naraz, wszystkie testy zielone,
   - [ ] film z Play bez błędów w konsoli, wgrane do Studio, zatwierdzone i wypchnięte.
5. Ruch potwora też popraw, gdy zamach jest krótszy niż ok. 0,5 s albo nie pasuje do arkusza.

**Czego nie zmieniać:** obrażeń, czasów tur, kolejności zdarzeń, nazw na ekranie i ikon.

## Rozmiar efektów (D-335, Karol 24.12.2026)
Karol: Overhead Smash „jest za duży”. Od teraz przy każdym nowym efekcie:
- W chwili ciosu **widać kota**. Wielkie rzeczy (kometa, miecz, łapa, tarcza) stoją za kotem albo na przeciwniku, nie przed kotem.
- Efekt nie rośnie bez końca z rozmiarem potwora: skalę ograniczamy z góry (np. najwyżej 1,35).
- Zmniejszone 24.12: Overhead Smash, Shield Bash, Wild Claws, Sky Blade i Bell Slam.

## Lista umiejętności
Wpis podaje się narzędziom podglądu i filmu, np. `wojownik:rechotek:15:1:uderzenie_z_gory:wrog`. Znak ✅ = gotowe.

### Las
| Na ekranie | Wpis | Arkusz | Stan |
|---|---|---|---|
| Acid Splash | `wojownik:lesny_slime:1:1:kwasny_plusk:wrog` | `slime_acid_splash` | ✅ 22.12 |
| Thorn Maul | `wojownik:cierniowy_wilk:5:1:rozszarpanie:wrog` | `wilk_thorn_maul` | ✅ 22.12 |
| Spore Cloud | `wojownik:muchomornik:5:1:chmura_zarodnikow:wrog` | `muchomor_spore_cloud` | ✅ 23.12 |
| Trunk Slam | `wojownik:lesny_troll:10:1:ogluszajace_uderzenie:wrog` | `las_trunk_slam` | ✅ 23.12 |
| Root Grip | `wojownik:straznik_lasu:10:1:uscisk_korzeni:wrog` | `las_root_grip` | ✅ 23.12 |

### Bagno (poziom 15)
| Na ekranie | Wpis | Arkusz | Stan |
|---|---|---|---|
| Belly Flop | `wojownik:rechotek:15:1:uderzenie_z_gory:wrog` | `bagno_belly_flop` | ✅ 23.12 |
| Bubble Shield | `wojownik:bulgotnik:15:1:bariera:wrog` | `bagno_bubble_shield` | ✅ 23.12 |
| Will-o'-Wisps | `wojownik:bulgotnik:15:3:chmura_zarodnikow:wrog` | `bagno_will_o_wisps` | ✅ 23.12 |
| Log Chomp | `wojownik:klodoklap:15:1:miazdzacy_cios:wrog` | `bagno_log_chomp` | ✅ 23.12 |
| Chimney Smoke | `wojownik:ropucha_z_chatka:15:1:chmura_zarodnikow:wrog` | `bagno_chimney_smoke` | ✅ 23.12 |
| House Drop | `wojownik:ropucha_z_chatka:15:4:uderzenie_z_gory:wrog` | `bagno_house_drop` | ✅ 23.12 |
| Mud Wave | `wojownik:straznik_topieli:15:1:ogluszajace_uderzenie:wrog` | `bagno_mud_wave` | ✅ 23.12 |

### Dżungla (poziom 35)
| Na ekranie | Wpis | Arkusz | Stan |
|---|---|---|---|
| Camouflage | `wojownik:zwijogon:35:1:skupienie:wrog` | `dzungla_camouflage` | ✅ 23.12 |
| Tongue Lash | `wojownik:zwijogon:35:11:rozszarpanie:wrog` | `dzungla_tongue_lash` | ✅ 23.12 |
| Sleep Dust | `wojownik:gebokwiat:35:1:lodowy_pocisk:wrog` | `dzungla_sleep_dust` | ✅ 23.12 |
| Coconut Drop | `wojownik:kokosowy_silacz:35:1:ciecie:wrog` | `dzungla_coconut_drop` | ✅ 23.12 |
| Ancient Shell | `wojownik:pancernik_ruin:35:1:kamienna_skora:wrog` | `dzungla_ancient_shell` | ✅ 23.12 |
| Venom Spit | `wojownik:waz_stu_lian:35:1:zatruta_strzala:wrog` | `dzungla_venom_spit` | ✅ 23.12 |
| Bite | `wojownik:waz_stu_lian:35:1:rozszarpanie:wrog` | `dzungla_bite` | ✅ 23.12 |

### Pustynia (poziom 56)
| Na ekranie | Wpis | Arkusz | Stan |
|---|---|---|---|
| Rolling Boulder | `wojownik:skarabeusz_kulacz:56:1:miazdzacy_cios:wrog` | `pustynia_rolling_boulder` | ✅ 23.12 |
| Beetle Shell | `wojownik:skarabeusz_kulacz:56:1:kamienna_skora:wrog` | `pustynia_beetle_shell` | ✅ 23.12 |
| Molten Glass | `wojownik:piaskowir:56:1:kula_ognia:wrog` | `pustynia_molten_glass` | ✅ 23.12 |
| Sand Wall | `wojownik:piaskowir:56:1:bariera:wrog` | `pustynia_sand_wall` | ✅ 23.12 |
| Cactus Sting | `wojownik:skorpion_cierniogon:56:1:zatruta_strzala:wrog` | `pustynia_cactus_sting` | ✅ 23.12 |
| Claw Slam | `wojownik:skorpion_cierniogon:56:5:ogluszajace_uderzenie:wrog` | `pustynia_claw_slam` | ✅ 23.12 |
| Stone Pounce | `wojownik:kamienny_sfinks:56:1:uderzenie_z_gory:wrog` | `pustynia_stone_pounce` | ✅ 23.12 |
| Crystal Gaze | `wojownik:kamienny_sfinks:56:1:skupienie:wrog` | `pustynia_crystal_gaze` | ✅ 23.12 |
| Sand Quake | `wojownik:straznik_klepsydry:56:2:miazdzacy_cios:wrog` | `pustynia_sand_quake` | ✅ 23.12 |
| Sun Beam | `wojownik:straznik_klepsydry:56:3:kula_ognia:wrog` | `pustynia_sun_beam` | ✅ 23.12 |
| Sands of Time | `wojownik:straznik_klepsydry:56:1:kamienna_skora:wrog` | `pustynia_sands_of_time` | ✅ 23.12 |

### Góry (poziom 78)
| Na ekranie | Wpis | Arkusz | Stan |
|---|---|---|---|
| Bell Charge | `wojownik:baran_dzwonnik:78:1:miazdzacy_cios:wrog` | `gory_bell_charge` | ✅ 23.12 |
| Bell Slam | `wojownik:baran_dzwonnik:78:2:ogluszajace_uderzenie:wrog` | `gory_bell_slam` | ✅ 23.12 |
| Pickaxe Flurry | `wojownik:swistak_skalnik:78:1:rozszarpanie:wrog` | `gory_pickaxe_flurry` | ✅ 23.12 |
| Piercing Whistle | `wojownik:swistak_skalnik:78:3:skupienie:wrog` | `gory_piercing_whistle` | ✅ 23.12 |
| Icicle Feathers | `wojownik:orzel_wichroskrzydly:78:1:lodowy_pocisk:wrog` | `gory_icicle_feathers` | ✅ 23.12 |
| Feather Cage | `wojownik:orzel_wichroskrzydly:78:3:uscisk_korzeni:wrog` | `gory_feather_cage` | ✅ 23.12 |
| Frost Breath | `wojownik:yeti_szronobrody:78:1:lodowy_pocisk:wrog` | `gory_frost_breath` | ✅ 23.12 |
| Snow Boulder | `wojownik:yeti_szronobrody:78:1:miazdzacy_cios:wrog` | `gory_snow_boulder` | ✅ 23.12 |
| Bell Toll | `wojownik:kamienny_pasterz:78:1:ogluszajace_uderzenie:wrog` | `gory_bell_toll` | ✅ 23.12 (wersja 2 tego samego dnia) |
| Stone Sheep | `wojownik:kamienny_pasterz:78:4:miazdzacy_cios:wrog` | `gory_stone_sheep` | ✅ 23.12 |
| Summit Wind | `wojownik:kamienny_pasterz:78:4:lodowy_pocisk:wrog` | `gory_summit_wind` | ✅ 23.12 |

### Wojownik (sesja 1)
| Na ekranie | Wpis | Arkusz | Stan |
|---|---|---|---|
| Mighty Slash | `wojownik:lesny_troll:10:1:ciecie` | `gracz_mighty_slash` | ✅ 23.12 |
| Crushing Blow | `wojownik:lesny_troll:10:1:miazdzacy_cios` | `gracz_crushing_blow` | ✅ 23.12 |
| Stone Skin | `wojownik:lesny_troll:10:1:kamienna_skora` | `gracz_stone_skin` | ✅ 23.12 |
| Wild Claws | `wojownik:lesny_troll:10:1:dzikie_pazury` | `gracz_wild_claws` | ✅ 23.12 |
| Shield Bash | `wojownik:lesny_troll:10:1:cios_tarcza` | `gracz_shield_bash` | ✅ 23.12 |
| Sky Blade | `wojownik:lesny_troll:10:6:ostrze_niebios` | `gracz_sky_blade` | ✅ 23.12 |
| Sun Hammer | `wojownik:lesny_troll:10:6:mlot_swiatla` | `gracz_sun_hammer` | ✅ 23.12 |

### Zwiadowca (sesja 2)
| Na ekranie | Wpis | Arkusz | Stan |
|---|---|---|---|
| Overhead Smash | `zwiadowca:lesny_troll:10:3:uderzenie_z_gory` | `gracz_overhead_smash` | ✅ 23.12 |
| Poison Arrow | `zwiadowca:lesny_troll:10:3:zatruta_strzala` | `gracz_poison_arrow` | ✅ 23.12 |
| Focus | `zwiadowca:lesny_troll:10:3:skupienie` | `gracz_focus` | ✅ 23.12 |
| Shadow Step | `zwiadowca:lesny_troll:10:4:krok_cienia` | `gracz_shadow_step` | ✅ 23.12 |
| Snare Trap | `zwiadowca:lesny_troll:10:1:sidla` | `gracz_snare_trap` | ✅ 23.12 |
| Shadow Dance | `zwiadowca:lesny_troll:10:2:taniec_cieni` | `gracz_shadow_dance` | ✅ 23.12 |
| Arrow Storm | `zwiadowca:lesny_troll:10:1:ulewa_strzal` | `gracz_arrow_storm` | ✅ 23.12 |

### Mag (sesja 3)
| Na ekranie | Wpis | Arkusz | Stan |
|---|---|---|---|
| Fireball | `mag:lesny_troll:10:1:kula_ognia` | `gracz_fireball` | ✅ 23.12 |
| Ice Bolt | `mag:lesny_troll:10:1:lodowy_pocisk` | `gracz_ice_bolt` | ✅ 23.12 |
| Barrier | `mag:lesny_troll:10:1:bariera` | `gracz_barrier` | ✅ 23.12 |
| Dark Curse | `mag:lesny_troll:10:1:klatwa` | `gracz_dark_curse` | ✅ 23.12 |
| Chain Lightning | `mag:lesny_troll:10:1:lancuch_blyskawic` | `gracz_chain_lightning` | ✅ 23.12 |
| Black Hole | `mag:lesny_troll:10:6:czarna_dziura` | `gracz_black_hole` | ✅ 23.12 |
| Falling Star | `mag:lesny_troll:10:6:spadajaca_gwiazda` | `gracz_falling_star` | ✅ 23.12 |

## Pliki
| Sesja | Tworzy i zmienia | Nie rusza |
|---|---|---|
| każda | własne `swiat/test_walki2/zrodla/Scenka<Potwór albo Klasa>.luau`, klipy swoich potworów | cudzych `Scenka…`, `ScenkiWalki`, `Efekty3D`, `OdtwarzaczWalki2`, `Choreografie`, `InterfejsWalki2` |
| 1 | wspólne klocki w `ScenkiWalki.luau`, kamera w `OdtwarzaczWalki2.luau`, narzędzia w `swiat/test_walki2/testy` | |

Brakuje klocka albo ujęcia kamery? Napisz funkcję u siebie w `Scenka…` i dopisz ją na dole tej notatki. Sesja 1 przeniesie ją do wspólnych.

## Zasady wspólne
Te same co w [[Podział pracy na cztery sesje 2026-12-22]]: kolejka do Play (`testy/kolejka_play.py --sesja <nazwa>`), wgrywanie tylko w Edit (`wdroz_umiejetnosc.py`), zatwierdzanie tylko swoich plików. **Gry nie publikujemy i grafik nie wgrywamy bez „tak” Pawła.** Na start zgłoś pracę: `praca.py start --id efekty-<kraina>` z obszarami `model:<id>` swoich potworów i własnymi plikami `Scenka…`. Po każdej umiejętności wpisz ✅ z datą w tabeli powyżej.

## Nowe wspólne klocki (23.12, sesja 1)
- **Zbieranie, odłamki, łuk za bronią:** `K.zlatuja`, `K.wachlarz`, `K.zamachBronia`.
- **Stan u wysokiego wroga na piersi:** `K.naGlowieAlboPiersi`. Nad głową chowa się pod znakiem VS.
- **Osłona, która odpowiada na cios:** pole `trafiony` w `K.stan`. Potrzebują jej arkusze z elementem „przyjmuje cios”: Bubble Shield, Ancient Shell, Beetle Shell, Sand Wall, Sands of Time, Barrier.
- **Kamera od przodu** przy umiejętności na siebie: pole `odPrzodu = 50` we wpisie. Z boku pierś zasłania broń.
- **Barwy:** w grze żółte złoto robi się oliwkowe (bierz `#FF9F26`), niebieski jaśnieje, jasny kamień robi się biały.
- **Stan przy plecach kota:** pole `plecy` w `K.stan`. Dobre dla ozdób, które nad głową weszłyby pod pasek życia.
- **Osłona, która ładnie pęka na koniec:** funkcja `koniec` w stanie.
- **Woda, błoto, dym, ogon, język, wąż:** `K.sznur`, łańcuch elips wzdłuż dowolnej krzywej. Z klocków wychodzi drewno.
- **Spirala (ślad, ryt, zwinięty język):** `K.spirala`, punkty w równych odstępach.
- **Bardzo wysoki potwór:** `zamach` i `dojazd` działają też przy pociskach. Wzór: `ScenkaWaz.luau`.
- **Pocisk z własnych przedmiotów:** `K.pocisk`. Wzory: strzała z flakonem i potrzask na linie w `ScenkaZwiadowca.luau`.
- **Jak duży zrobić efekt wokół wroga:** `K.cialo(D)`, promień samego ciała bez maczugi i ogona.
- Opis wszystkich: `swiat/test_walki2/README.md`.

## Do przeniesienia do wspólnych
Tu sesje dopisują brakujące klocki i znalezione błędy.
- **Śnieg zamiast kurzu (Góry, Lodowiec):** `K.kurz` ma na stałe brązowe kłęby. Własne wersje: `sniezek` w `ScenkaOrzel`, bryły śniegu w `ScenkaPasterz`. Propozycja: barwa jako argument `K.kurz`.
- **Kamera:** `dojazd` przy pocisku bez liczby w `zamach` nic nie robi i nie ostrzega. Propozycja: test, który to wykryje.

## Powiązane
- [[Rejestr decyzji]] (D-326), [[Zadania]], [[Podział pracy na cztery sesje 2026-12-22]]
- [[Walka — umiejętności, efekty i przeciwnicy (zestawienie)]]
