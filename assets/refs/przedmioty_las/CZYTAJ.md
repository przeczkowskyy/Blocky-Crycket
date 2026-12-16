# Arkusze ikon: sety epickie i legendarne Lasu oraz epickie zbroje Dżungli (D-285, 16.12.2026)

Status: **propozycja** (notatka w sejfie: `B&C/Gra/Sety epickie i legendarne Lasu oraz epickie Dżungli (propozycja).md`).
Polecenie: Karol 16.12.2026 — „w lesie też jest jeden set legendarny, epicki itd. Ilości setów legendarnych, epickich
przez krainy się nie zmieniają. Możesz mieć legendarny przedmiot z lasu, ale nie będzie tak mocny jak legendarny z
następnej krainy” (D-285).

Generator: Higgsfield, model `nano_banana_2_1`, 2K, proporcje 3:2, po 2 kredyty za arkusz — razem **8 kredytów**.
Prompt = stały początek i koniec stylu Glossy Ink (`.claude/skills/asset/references/prompt-templates.md`) + wspólny
środek „ikony pod model kota” (twarz odsłonięta, miejsce na uszy, rękawice tylko na łapę, buty do kolana) + opis
rzędów. Referencje: `assets/refs/KeyArt_ref.jpg` i arkusz legend Bagna albo Dżungli z `paczka_karol_sety_2026-12-02/`.

| Plik | Seed | Ref. 2 | Zawartość (rzędy × kolumny: hełm, klata, rękawice, pas, buty, broń) |
|---|---|---|---|
| `las_legendy_a.jpg` | 4101 | `bagno_4_legendy.jpg` | 3 × 6, legendy Lasu: Wojownik „Grove Guardian Plate”, Zwiadowca „Spirit Stag Garb”, Mag „Golden Acorn Regalia” — **rzędy 1 i 2 do użycia**; hełm Maga wyszedł jako przyłbica rycerza (odrzucony) |
| `las_legendy_b.jpg` | 4102 | `bagno_4_legendy.jpg` | drugi wariant tego samego promptu — **rząd 3 (Mag, kapelusz-żołądź) do użycia** |
| `las_epickie.jpg` | 4201 | `bagno_4_legendy.jpg` | 3 × 6, epickie Lasu (fioletowe akcenty): Wojownik „Forest Troll Armor”, Zwiadowca „Thorn Wolf Garb”, Mag „Slime Sorcerer Robes” |
| `dzungla_epickie_wz.jpg` | 4301 | `dzungla_3_mag.jpg` | 2 × 5 (bez broni — bronie są): Wojownik „Sun Guardian”, Zwiadowca „Golden Jaguar”; w rzędzie 2 obok rękawic leżą zbędne rękawice — wycinać tylko dolną parę (ok. x 1229–1641, y 1140–1425) |

Pola ikon (x0, y0, x1, y1 w px arkusza) dla modeli 3D są w modułach:
`swiat/postacie/zbroje_gladkie_las_legendy.py` i `swiat/postacie/bronie_gladkie_las_legendy.py`.
Modele czytają arkusze ścieżką względną `../przedmioty_las/<plik>` od `paczka_karol_sety_2026-12-02/`.
