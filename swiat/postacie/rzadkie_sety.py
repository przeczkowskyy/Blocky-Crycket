#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sety Rare na stałe (D-285, Karol 16.12.2026: „Bierzemy wszystko to co polecasz”, pytanie 229 wariant b w zasadzie
„ilości setów … przez krainy się nie zmieniają”) — po jednym secie Rare na klasę w każdej krainie.

- Las (Lv 10): Wojownik „Giermek” (Squire), Mag „Uczeń” (Apprentice), Zwiadowca „Tropiciel” (Tracker);
- Bagno (Lv 15): najwyższy zwykły set każdej klasy — Komarnik, Łowca Ważek, Świetlikarz;
- Dżungla (Lv 25): Papuzi Pirat, Tęczowa Papuga, Papuzi Wróżbita.

Jedno źródło dla generatorów katalogów (swiat/postacie/zbroje_gladkie_sklep.py, bronie_klas_sklep.py,
pula_wojownika_stroje.py, zestawy_sklep.py): przedmioty tych setów dostają w katalogu rzadkosc = "rzadki". Kuźnia
(swiat/kuznia/dane.py) robi z tego stopień „rzadki” — przedmiot setu Rare wypada przy rzucie Rare (grupy
szanse.stopnie_wg_rzadkosci w swiat/kuznia/ustawienia.json), ramki kuźni, Index i kowala pokazują Rare.
"""

RZADKOSC = "rzadki"

# zestawy zbroi (pole „zestaw” w katalogach zbroi) z rzadkością Rare
ZESTAWY_ZBROI = {
    "giermek", "uczen", "tropiciel",                                   # Las, Lv 10
    "bagno_komarnik", "bagno_lowca_wazek", "bagno_swietlikarz",        # Bagno, Lv 15
    "dzungla_pirat", "dzungla_papuga", "dzungla_wrozbita",             # Dżungla, Lv 25
}

# bronie i tarcze tych setów (id w bronie_klas_sklep.json)
BRONIE = {
    "kot_rycerz_giermek_miecz", "tarcza_giermka", "mag_kostur_ucznia", "zwiad_luk_tropiciela",
    "bagno_komarza_szpada", "tarcza_packa_na_muchy", "bagno_luk_wazki", "bagno_kostur_swietlikow",
    "dzungla_pierzasta_szabla", "tarcza_kolo_sterowe", "dzungla_teczowy_luk", "dzungla_papuzi_kostur",
}


def rzadka_bron(pid):
    return pid in BRONIE


def rzadki_zestaw(zestaw):
    return zestaw in ZESTAWY_ZBROI
