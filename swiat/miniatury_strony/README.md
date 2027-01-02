# swiat/miniatury_strony — miniatury strony gry CatCraftia

Sześć obrazków 1920 × 1080, jedna czynność gracza na obrazek. Modele, areny i ikony z gry, bez generatorów. Status: **propozycja**. Wynik: `assets/makiety/miniatura/strona_v2/`.

1. Koty: `python -B swiat/miniatury_strony/koty.py <części> goly_mlot13 goly_mlot4 goly_wiwat goly_stoi smok_atak13 smok_wiwat20`
2. Slime: `python -B swiat/miniatury_strony/potwory.py <części> "lesny_slime:trafienie:5:-0.9,0.12,0.8"`
3. Boss, jajko, pety, miecz: `modele_blender.py` (wywołanie w nagłówku pliku; `boss` = straznik_topieli, `jajko` = jajko_candy_las, `pet1` = lisciolis, `pet2` = jelonek_gaju, `miecz` = unique_smok).
4. Tła i kowadło: `tla_blender.py` (las, bagno, kuznia, kowadlo).
5. Składanie, ok. 3 s: `python -B swiat/miniatury_strony/zloz.py <części> assets/makiety/miniatura/strona_v2 [numer]`. Napisy i układ zmienia się tylko tutaj.

Modele GLB są poza repozytorium (`.gitignore`), więc kroki 1–4 działają na komputerze, na którym są zbudowane.
