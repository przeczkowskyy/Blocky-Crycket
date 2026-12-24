# Płynny, wielowarstwowy efekt — założenia Pawła i sposób budowy

Założenia: prompt i arkusz Pawła z 24.12.2026. Sposób budowy: szkic „Epicki Atak”, sprawdzony w Play (60 kl./s na komputerze Pawła, bez telefonu).
Wzór kodu: `swiat/atak_cukierkowy/zrodla/Atak/init.luau`. To szkic, nie część gry.

## Jak efekt ma się zachowywać
| Założenie z promptu | Co to znaczy w kodzie |
|---|---|
| Żyje w każdej klatce | Każdy element ma własny tor, tempo i czas startu. Nic nie stoi, także w spoczynku (kilka powolnych pyłków). |
| To animacja, nie pokaz slajdów | Kamera stoi. Rusza się efekt, a nie kadr. |
| Miękkie przyspieszanie i hamowanie | Położenie i prędkość są ciągłe. Nigdy liniowo, nigdy skokiem. |
| Organiczne tory | Łuki, spirale, orbity i opad po paraboli. Bez prostych linii od A do B, chyba że to smuga fali. |
| Różne prędkości i głębie | Małe rzeczy szybkie, duże wolniejsze. Część przed postacią, część za nią. |
| Ślady za ruchem | Miękka, zwężana smuga, tym mocniejsza, im szybciej leci obiekt. |
| Iskry rodzą się i gasną | Rozmiar i krycie zaczynają się i kończą na zerze. Starty rozrzucone w czasie. |
| Elementy reagują na siebie | Łuk porywa gwiazdki, fala wciąga je w punkt trafienia, wybuch je rozrzuca. |
| Fale energii rozchodzą się i znikają | Szybki start, długie hamowanie, zwężanie i zanik. |
| Żywe światło i bloom | Lampka i `BloomEffect` idą za energią efektu: rosną przy ładowaniu, szczyt przy trafieniu, potem gasną. |
| Pętla bez szwu | Koniec wygląda jak początek. Ruch w tle robi całkowitą liczbę okrążeń. |
| Jakość ruchu ponad liczbę cząstek | Najpierw popraw tor i tempo. Cząstki dokładaj na końcu. |

**Czego nie wolno:** drżenia, migotania, teleportowania, nagłych zmian miejsca, ruchu robota, nieruchomych cząstek, identycznych powtórzeń, widocznego początku pętli.

## Kolejność faz (arkusz: 12 klatek, 1,2 s)
Spoczynek → ładowanie (iskry, rosnąca aura, krąg) → skupienie w jednym punkcie → atak (jeden wielki kształt) → szczyt → fala do przodu → trafienie (błysk, promienie, krąg) → obłok → opadanie → spokój.

- Resztki mogą gasnąć dłużej niż sam atak. W szkicu atak trwa 1,2 s, a cała pętla 2,3 s.
- Fazy zachodzą na siebie. Następna rusza, zanim poprzednia zgaśnie, inaczej widać slajdy.
- „Cisza” 0,15 s przed szczytem (`SKILL.md`) to zwolnienie i skupienie, nie zatrzymanie: elementy dalej suną, tylko ciaśniej i ciszej.
- Ten sam obiekt przechodzi przez fazy. Nie znikaj gwiazdki z aury po to, żeby pokazać inną w wybuchu.

## Warstwy (od tyłu do przodu)
1. Tło ruchu: powolne pyłki.
2. Szeroka poświata, krycie 0,3–0,5.
3. **Kształt główny**, jeden na efekt (tu sierp): nasycony kolor, wąski biały rdzeń, zimna krawędź dla kontrastu.
4. Cienkie linie ruchu obok kształtu, każda z innym opóźnieniem.
5. Obiekty 3D ze śladami: cukierek, gwiazdki.
6. Iskry-smugi i miękkie światełka.
7. Kręgi na ziemi, fala uderzeniowa, obłok.
8. Światło i bloom.

Biały rdzeń trzymaj wąski: bloom sam go poszerzy i zje kolor.

## Jak to zbudować
**Efekt jako funkcja czasu.** Jedna funkcja `ustaw(t)` liczy wszystko od zera z `t`. Nie dodawaj przesunięć do poprzedniej klatki. Zyski: zwolnienie, pauza i podgląd dowolnej chwili działają od razu, a wynik nie zależy od FPS.

- **Losowość z numeru:** `los(i, k)` z sinusa zamiast `math.random`. Element zachowuje się tak samo w każdej klatce, ale inaczej niż sąsiad.
- **Krzywe:** `x³(x(6x−15)+10)` do wejść i wyjść, `1−(1−x)⁴` do rozszerzania, `1−exp(−k·x)` do hamowania iskier, przestrzelenie do wyrastania.
- **Ruch przez kilka kluczy:** krzywa Hermite'a ze średnią harmoniczną nachyleń. Prędkość jest ciągła i nic nie przestrzeliwuje.
- **Przejście między fazami:** policz oba tory i mieszaj je gładką wagą: `orbita:Lerp(łuk, w1):Lerp(rozrzut, w2)`. Start `w1` rozrzuć między elementami o kilka setnych sekundy.
- **Ślad:** `Beam` od położenia teraz do położenia 0,07 s temu, wygięty prędkościami na końcach. Iskra tak samo, z 0,03 s. Daje to naturalne rozmycie ruchu i działa w zwolnieniu, a `Trail` liczy czas rzeczywisty.
- **Wstęga po dowolnej krzywej:** łańcuch 6–12 `Beam` ze wspólnymi zaczepami. `CurveSize = długość pochodnej / (3·liczba odcinków)`.
- **Wielki sierp:** `EditableMesh` z kolorem i kryciem na wierzchołkach, materiał Neon. Pasma o różnych początkach dają włókna na ogonie. Do gry upiecz go do zwykłej siatki albo sprawdź uprawnienia `EditableMesh`.
- **Odbicia okruchów:** licz wzorem na kolejne loty po paraboli, bez fizyki.
- **`ParticleEmitter`** tylko do drobnego pyłu i mgiełki. `TimeScale` ustaw na tempo podglądu.

## Pułapki zmierzone w szkicu
- **`Beam` znika w Play, choć w Edit go widać.** `SetTextureOffset` ginie po wyłączeniu i ponownym włączeniu `Enabled`. Ustawiaj go przy każdym włączeniu.
- **Miękka wstęga bez wgrywania grafiki:** `explosion01_implosion_main.dds`, `TextureMode = Wrap`, `TextureLength = 1000`, `TextureSpeed = 0`, przesunięcie 0,5. Miękki krążek: ta sama grafika, `Stretch`, długość 1.
- **Kliny na łączeniach wstęgi:** daje je `FaceCamera = true`. Ustaw `false` i licz oś Y zaczepu jako `(kamera − punkt) × styczna`.
- **Krycie wierzchołków działa** dopiero przy `Transparency` części większej od zera (0,02).
- **Podłoga ucina błysk** równą kreską. Przesuń krążek ku kamerze po promieniu wzroku i zmniejsz go w tej samej proporcji.
- **Bloom w Play jest mocniejszy niż w Edit.** Dobre wartości na ciemnym tle: `Intensity` 0,22–0,52, `Size` 24–36, `Threshold` 1,5. W dziennym świetle gry dobierz od nowa.
- **Bryły płaskie w Play:** przy słabszej jakości lampki nie cieniują. Obłok cieniuj kolorem kul (ciemny dół, jasna góra) i światłem kierunkowym od strony kamery.
- **Wolne liczenie:** te same klucze liczone setki razy na klatkę. Zapamiętaj stan kształtu dla danego `t` (10,8 → ok. 3,5 ms w Edit).

## Szkic poza grą
Gdy człowiek chce „tylko zobaczyć”, zrób osobny plik zamiast wkładać cokolwiek do wspólnego miejsca:
```
rojo build swiat/atak_cukierkowy/default.project.json -o swiat/atak_cukierkowy/EpickiAtak_szkic.rbxl
python -B swiat/atak_cukierkowy/podglad.py <folder poza repo> 0.2 0.4 0.6 0.8 1.0          # Edit: wgrywa kod i robi arkusz klatek
python -B swiat/atak_cukierkowy/podglad.py --play <folder poza repo> 0.2 0.4 0.6 0.8 1.0   # uruchomione Play: wierny obraz
```
- Otwórz plik w drugim oknie Studio i zawsze podawaj `studio_id` szkicu. Skrypt sam pomija miejsca zapisane w chmurze.
- **Płynny film:** nagraj Play w tempie 0,1 i przyspiesz 10× (`setpts=PTS/10,fps=300,tmix=frames=3,fps=60`). Nagrywaj drugi obieg, bo w pierwszym wisi pył po zmianie tempa.
- **Szew i skoki sprawdź liczbą:** średnia różnica sąsiednich klatek. Na szwie ma być jak w spokojnej części (w szkicu 0,2, a w szczycie ataku ok. 10).

## Zanim efekt trafi do gry
- Szkic ma w szczycie ok. 170 włączonych `Beam`. To za dużo na telefon: zetnij do budżetu ze `SKILL.md`, zaczynając od iskier i podwójnych warstw.
- Sprawdź kolory na jasnej krainie. Ciemne tło szkicu schlebia każdemu efektowi.
- Dobierz efekt do drabiny rzadkości. Pełny zestaw warstw to poziom legendarny.

## Lista kontrolna
- [ ] Każdy element rusza się po swojemu, także w spoczynku.
- [ ] Fazy zachodzą na siebie, a obiekty przechodzą między nimi bez znikania.
- [ ] Wszystko rodzi się i gaśnie od zera i do zera.
- [ ] Jest jeden kształt, który pamięta się po obejrzeniu.
- [ ] Światło i bloom mają szczyt w tej samej chwili co trafienie.
- [ ] Obejrzane w Play klatka po klatce i w normalnym tempie.
- [ ] Szew pętli zmierzony.
