#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dane pakietu „Brama Leśna z kłódką i kluczem” (D-170) → zrodla/DaneBramy.luau (wygenerowany, nie edytować ręcznie).

    python -B swiat/brama_klodka/dane.py              # zapisuje zrodla/DaneBramy.luau (gdy się zmienił)
    python -B swiat/brama_klodka/dane.py --sprawdz    # kod 1, gdy plik jest nieaktualny (nic nie zapisuje)
    python -B swiat/brama_klodka/dane.py --wyjscie DIR   # zapis do innego folderu (testy determinizmu)

Tu leżą wszystkie ustawienia: nazwy w Studio, czasy klucza i otwarcia, napisy (po angielsku — pytanie 120), czasy scenki.
Położeń w kodzie nie ma: skrypty biorą je z modelu bramy (Workspace/MiasteczkoBazar/BramaLesna) w czasie gry.
Do danych dopisywane są przypadki wzorcowe logiki (logika_bramy.przypadki) — wynik liczy lustro w Pythonie, a serwer przy
starcie i test offline (luau_mini) sprawdzają, że LogikaBramy.luau daje to samo.
"""
import argparse
import hashlib
import os
import re
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if not sys.path or sys.path[0] != TU:  # własny folder pierwszy (w repo jest kilka zbuduj.py i dane*.py)
    sys.path.insert(0, TU)
import logika_bramy as LB  # noqa: E402

ZRODLA = os.path.join(TU, "zrodla")
PLIK_LUAU = "DaneBramy.luau"

USTAWIENIA = {
    "wersja": 1,
    "kontener": "BramaKlodka",
    "pakiet": "brama_lesna",             # Sygnaly/DanePakietu → profil.pakiety.brama_lesna
    # atrybuty gracza (serwer → klient); widzial (15.12.2026, Karol: POMIŃ scenki króla przy drugim oglądaniu) = gracz
    # już raz dostał klucz od króla — z profilu (klucz albo otwarta brama) albo w tej sesji serwera
    "atrybuty": {"klucz": "BramaKlucz", "otwarta": "BramaOtwarta", "widzial": "BramaKrolWidzial"},
    "stan_gracza": {"kontener": "StanGracza", "sygnal": "DanePakietu", "wczytany": "StanGraczaWczytany",
                    "rasa": "Race", "czekaj_s": 6.0, "maks_s": 90.0},
    "model": {"mapa": "MiasteczkoBazar", "brama": "BramaLesna", "lewe": "WrotaLewe", "prawe": "WrotaPrawa", "skrzydlo": "Wrota"},
    "teleport": {"kontener": "MiasteczkoBazarGra", "folder": "Punkty", "czesc": "E brama_lesna", "podpowiedz": "Podpowiedz"},
    # 1.12.2026 (Karol, sesja 30.11): zaraz po otwarciu bramy — ciąg dalszy tej samej scenki — przelot kamery przez Las
    # (id krainy w pakiecie swiat/cutscenka_biomu; KotScenki.przelot); scenka króla bez zmian
    "przelot": "las",
    # poradnik v3 (Karol 2.01.2027: „tutorial jako filmik prowadzący gracza za rękę”, „żeby nie był za długi bardzo”): gdy
    # gracz jest w poradniku (atrybut gracza „trwa”), scenka króla jest krótka — bez zdania o kotce (historię opowiada film),
    # bez pożegnania i bez przelotu — a król zostaje i prowadzi dalej: jego miejsce (CFrame) idzie do atrybutu kontenera
    # „oddany”, który czyta swiat/poradnik
    "poradnik": {"trwa": "PoradnikTrwa", "oddany": "KrolOddany"},
    # klucz daje król przy bramie (29.11, wariant (a) z raportu dla Karola): klient prosi w chwili złapania klucza,
    # serwer sprawdza odległość od bramy i odstęp (nie po 5 s jak dawniej)
    "klucz": {"zasieg": 34.0, "odstep_s": 2.0},
    # tryb próby w Studio (życzenie Pawła 29.11): scenka króla przy każdym wejściu, stan bramy tylko w pamięci serwera
    # (bez zapisu w profilu); wyłączenie: atrybut kontenera ScenkaZawsze = false; poza Studio zawsze wyłączony
    # 14.12.2026: domyślnie wyłączony także w Studio (zbuduj.py; włączenie flagą --scenka-zawsze) — Karol: król wracał przy każdym wejściu
    # 14.12.2026 (swiat/poradnik): atrybut_gracza = to samo dla jednego gracza (ustawia serwer poradnika, tylko w Studio)
    "tryb_proby": {"atrybut": "ScenkaZawsze", "atrybut_gracza": "BramaOdNowa"},
    # król przy bramie (swiat/postacie/npc_krol.py → zrodla/RigKrola.luau przez dane_krola.py); położenia względem
    # ramki bramy (x w bok, z ku miasteczku), bez liczb świata w kodzie
    "krol": {
        "miejsce": [-10.5, 0.0, 6.0], "patrz": [-2.0, 0.0, 26.0], "skala": 1.12, "zasieg_startu": 11.0,
        "widac_z": 160.0, "rusza_z": 60.0, "imie": "King Acorn", "rola": "Forest Gate",
        "lot_klucza_s": 0.8, "wysokosc_lotu": 4.2,
        # 14.12.2026 (D-274, poradnik v2 Karola): ujęcie ze zdaniem o porwanej kotce przed „TAKE THIS KEY!”
        # 30.12.2026 (Karol: krótszy start): 3,4 → 2,8 s
        "kotka_s": 2.8,
        # 15.12.2026 (Karol, telefon): przy drugim i kolejnym oglądaniu przycisk SKIP (po pomin_od_s od startu scenki);
        # wysokość: ułamek obszaru bezpiecznego, nie mniej niż 44 pkt (cel dotyku), nie więcej niż pomin_maks_pkt
        # 30.12.2026 (Karol): SKIP od pierwszego oglądania (pomin_zawsze); klucz i otwarta brama jak po całej scence
        "pomin_zawsze": True,
        "pomin_od_s": 0.6, "pomin_wys": 0.11, "pomin_maks_pkt": 64.0,
    },
    # modele z Blendera (swiat/postacie/klucze_bram.py → ReplicatedStorage/KluczeBram); bez nich — klocki jak dawniej
    "modele": {"kontener": "KluczeBram", "klucz": "klucz_las", "klodka": "klodka_las", "ogniwo": "ogniwo_las",
               "skala_klucza": 0.82, "skala_klodki": 1.45, "skala_ogniwa": 1.15},
    # dźwięki: biblioteka Robloxa (pyk, huk, blysk, fanfara — te same co w scence jajka Pawła) i arkusz efektów gry
    # (swiat/dzwiek_gra, zasób 93573204965127, odcinki w sekundach); nic nie jest wgrywane
    "dzwieki": {
        "dymek": {"id": 106984966606682, "glosnosc": 0.6},
        "rzut": {"id": 93573204965127, "poczatek": 43.5027, "koniec": 44.8285, "glosnosc": 0.7},
        "zlapanie": {"id": 130378474223829, "glosnosc": 0.6},
        "brzdek": {"id": 93573204965127, "poczatek": 21.3673, "koniec": 22.3, "glosnosc": 0.45, "tempo": 1.25},
        "skok": {"id": 93573204965127, "poczatek": 45.1785, "koniec": 45.8346, "glosnosc": 0.6},
        "wbicie": {"id": 93573204965127, "poczatek": 15.7666, "koniec": 16.0076, "glosnosc": 0.9, "tempo": 0.8},
        "przekrecenie": {"id": 93573204965127, "poczatek": 15.7666, "koniec": 16.0076, "glosnosc": 0.9, "tempo": 0.55},
        "pekniecie": {"id": 94978851787238, "glosnosc": 0.7},
        "metal": {"id": 93573204965127, "poczatek": 2.977, "koniec": 4.2, "glosnosc": 0.5},
        "lancuchy": {"id": 93573204965127, "poczatek": 21.3673, "koniec": 23.047, "glosnosc": 0.55, "tempo": 0.62},
        "wrota": {"id": 93573204965127, "poczatek": 29.676, "koniec": 32.8937, "glosnosc": 0.5, "tempo": 0.8},
        "fanfara": {"id": 9045751375, "glosnosc": 0.5},
        "znika": {"id": 93573204965127, "poczatek": 37.1278, "koniec": 39.7109, "glosnosc": 0.6},
        "blysk": {"id": 130378474223829, "glosnosc": 0.5},
    },
    "otwarcie": {"zasieg": 24.0, "odstep_s": 3.0, "przytrzymanie_s": 1.3, "zasieg_prompta": 10.0, "klawisz": "E"},
    "teksty": {
        "obiekt": "Forest Gate", "akcja": "Unlock",
        "klucz_tytul": "Forest Gate Key", "klucz_opis": "You found a key!", "klucz_podpowiedz": "Hold E at the gate",
        "dymek": "OPEN!", "krol_klucz": "TAKE THIS KEY!", "kot_klucz": "GOT IT!", "krol_pa": "GOOD LUCK!",
        # 14.12.2026 (D-274 — propozycja, część o grze bez podpisu; poradnik v2 Karola): jedno zdanie króla o porwanej
        # kotce, w dolnym pasie kinowym przed „TAKE THIS KEY!”; pusty napis = scenka jak dawniej
        "krol_kotka": "An evil wizard stole my beloved cat! Please, help me.",
        "pomin": "SKIP",   # przycisk pominięcia scenki króla (drugie i kolejne oglądanie)
    },
    "dymek": {"obraz": "rbxassetid://105383434661458", "kolor": "E8452C", "proporcje": 1.3154},   # DymekKomiks (grafika Pawła)
    # scenka (sekundy od naciśnięcia E po przytrzymaniu) — jedna oś czasu, wszystko w ScenkaBramy.luau
    "scena": {
        "dojazd": [0.0, 1.8], "dymek": [1.8, 3.6], "klucz_lot": [2.3, 3.3], "klucz_wsunieciu": [3.3, 3.7],
        "klucz_obrot": [3.7, 4.3], "pekniecie": 4.5, "lancuchy": [4.7, 6.2], "znikanie": [7.6, 8.5], "wrota": [6.4, 8.2],
        "najazd": [6.4, 8.8], "trzymanie_do": 9.2, "powrot": [9.2, 10.7], "koniec": 10.9, "kat_otwarcia": 88.0,
        "kamera": {"odleglosc": 13.5, "w_bok": 5.0, "wysokosc": 2.2, "fov": 58.0, "cel_y": 8.0},   # 28.11: dymek OPEN! cały w kadrze (16:9 i 19.5:9)
        "sprzatanie_po_s": 4.0,
        # dalszy ciąg scenki króla (29.11): klucz już tkwi w kłódce (wbił go kot), więc zegar startuje od przekręcenia,
        # kamera dojeżdża z ujęcia skoku do K1, dymek OPEN! przy przekręceniu; bez powrotu kamery (pożegnanie króla)
        # koniec_krotka: w poradniku (v3, Karol 2.01.2027) scenka kończy się, gdy wrota stoją otworem, a szczątki znikły
        "kontynuacja": {"start": 3.7, "kamera_s": 0.6, "dymek": [3.8, 5.2], "koniec": 9.0, "koniec_krotka": 8.5},
    },
    "scena_test": {"atrybut_pauzy": "ScenaPauza"},     # haczyk próby: zatrzymuje zegar scenki w podanej sekundzie
}


def luau_napis(s):
    return '"' + (s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")) + '"'


def luau_wartosc(v, wc=0):
    tab = "\t" * (wc + 1)
    kon = "\t" * wc
    if v is None:
        return "nil"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return repr(v)
    if isinstance(v, str):
        return luau_napis(v)
    if isinstance(v, (list, tuple)):
        if all(isinstance(x, (int, float, str, bool)) for x in v):
            return "{ " + ", ".join(luau_wartosc(x) for x in v) + " }"
        return "{\n" + "".join(tab + luau_wartosc(x, wc + 1) + ",\n" for x in v) + kon + "}"
    if isinstance(v, dict):
        pozycje = []
        for k, x in v.items():
            klucz = k if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", k) and k not in ("and", "or", "not", "end", "nil", "do", "if", "in", "for", "then", "else", "local", "function", "repeat", "until", "while", "return", "break", "true", "false", "elseif") else "[%s]" % luau_napis(k)
            pozycje.append(tab + "%s = %s,\n" % (klucz, luau_wartosc(x, wc + 1)))
        return "{\n" + "".join(pozycje) + kon + "}"
    raise TypeError(type(v))


def dane_z_przypadkami():
    D = {k: v for k, v in USTAWIENIA.items()}
    D["przypadki"] = LB.przypadki(D)
    return D


def tresc_luau():
    D = dane_z_przypadkami()
    skrot = hashlib.sha256(luau_wartosc(D).encode("utf-8")).hexdigest()[:12]
    D["skrot"] = skrot
    naglowek = ("-- WYGENEROWANY przez swiat/brama_klodka/dane.py — nie edytować ręcznie (skrót %s).\n"
                "-- Ustawienia pakietu Brama Leśna z kłódką i kluczem (D-170) + przypadki wzorcowe logiki.\n" % skrot)
    return D, naglowek + "return " + luau_wartosc(D) + "\n"


def zapisz(folder=ZRODLA):
    _, tekst = tresc_luau()
    os.makedirs(folder, exist_ok=True)
    sciezka = os.path.join(folder, PLIK_LUAU)
    with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
        f.write(tekst)
    return sciezka


def aktualny():
    """(zgodny, D) — czy zrodla/DaneBramy.luau jest zgodny z tym, co dałby generator."""
    D, tekst = tresc_luau()
    sciezka = os.path.join(ZRODLA, PLIK_LUAU)
    try:
        with open(sciezka, encoding="utf-8-sig", newline="") as f:
            istnieje = f.read().replace("\r\n", "\n")
    except OSError:
        istnieje = None
    return istnieje == tekst, D


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sprawdz", action="store_true")
    ap.add_argument("--wyjscie", default=None)
    a = ap.parse_args()
    if a.sprawdz:
        ok, D = aktualny()
        print("DaneBramy.luau %s (skrót %s, przypadków %d)" % ("aktualny" if ok else "NIEAKTUALNY", D["skrot"], len(D["przypadki"])))
        sys.exit(0 if ok else 1)
    sciezka = zapisz(a.wyjscie or ZRODLA)
    print("zapisano", os.path.relpath(sciezka, os.path.dirname(os.path.dirname(TU))).replace("\\", "/"))


if __name__ == "__main__":
    main()
