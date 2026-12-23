# Arkusze VFX umiejętności

Wzory do budowania efektów walki. Paweł, 22.12.2026 (D-326): arkusz jak u Slime'a dla każdej umiejętności przeciwników i gracza, potem przebudowa efektów według niego.

| Plik | Postać i umiejętność | Skąd | Stan |
|---|---|---|---|
| `slime_acid_splash.jpg` | Forest Slime, Acid Splash | Gemini, Paweł 22.12 | wzór stylu; efekt: `swiat/test_walki2/zrodla/ScenkaSlime.luau` |
| `wilk_thorn_maul.jpg` | Thorn Wolf, Thorn Maul | Gemini, Paweł 22.12 | wzór stylu; efekt: `swiat/test_walki2/zrodla/ScenkaWilk.luau` |
| `muchomor_spore_cloud.jpg` | Shroomling, Spore Cloud | Higgsfield, 4 kredyty | przyjęty przez Pawła 22.12; efekt: `swiat/test_walki2/zrodla/ScenkaMuchomor.luau` |

## Co znaczą elementy (rzędami, od lewej) na przykładzie Spore Cloud
1. i 2. Kształt, który gracz ma zapamiętać: kapelusz z kłębów nad celem, z boku i od dołu.
3. Pocisk: kula zarodników z ogonem.
4. Wypuszczenie: fala kłębów z małymi grzybkami.
5. Trafienie: kula pęka jak kwiat.
6. Drobiazgi.
7. Status (Poison): krzywy grzybek, z którego kapie trucizna.
8. Ślad na ziemi: czarcie koło.

## Jak zrobić następny arkusz
Higgsfield, `nano_banana_2_1`, 16:9, `2k`, `thinking_level` high, `seed` 2212, jeden wariant (2 kredyty).
- Obraz 1: `slime_acid_splash.jpg` (tylko styl i układ).
- Obraz 2: potwór bez czarnego obrysu, np. dolny rząd z `swiat/postacie/wynik/<id>/<id>_plansza.jpg`. Najpierw sprawdź, który model stoi w grze (potwory Lasu to modele z brył, nie wersja Candy).

```
Make a new VFX reference sheet for a Roblox game. It must look like the next page of the same set as Image 1.
IMAGE 1 is the finished sheet for another monster, a slime. Copy only its art style and its layout. Style: chunky stylized low-poly 3D objects with large, clearly visible flat facets, soft painted colour shifts from facet to facet, bright highlight on the upper left, purple shadow on the lower right, a thin clean outline in a darker tone of the object's own colour, solid opaque saturated colours. Layout: plain flat light grey background (#D9D9D9), exactly 8 separate objects in a grid of 4 columns and 2 rows, one object centred in each cell, filling about 75% of the cell width, wide empty space between the objects, no ground shadows. Do not copy any object from Image 1.
IMAGE 2 shows the monster this new sheet is for. Take from it only <cecha budowy>. Do not draw the monster itself.
The attack is called <NAZWA>: <jedno zdanie>.
The 8 objects in reading order: <osiem opisów po jednym zdaniu>.
Colours: <światło, kolor główny, akcent, cień>.
No characters, no faces, no text, no numbers, no arrows, no frames, no grid lines, no realistic smoke, no blurry glow, no spiky star shapes.
```

Poprawki rób edycją gotowego arkusza (`use_case` edit, poprzedni wynik jako obraz 1): wypisz, które elementy zostają, i opisz tylko te do zmiany.

## Zasady
- **Kot musi być widoczny.** Nic grubego w środku na jego wysokości. Pierwsza wersja muchomorka miała trzon chmury dokładnie tam, gdzie stoi kot, i wyglądała jak wybuch atomowy.
- **Nic się nie powtarza.** Zajęte kształty: glut, korona żelu i kałuża (Slime); pazury z pnączy i wieniec cierni (Wilk); kapelusz-chmura, kula-kwiat i czarcie koło (muchomorek); czaszka w bańce (Poison Arrow gracza).
- **Kolor inny niż tło krainy.** W Lesie są zielenie i czerwone grzyby, dlatego Spore Cloud jest fioletowa.
