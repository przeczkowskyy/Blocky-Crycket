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
    "atrybuty": {"klucz": "BramaKlucz", "otwarta": "BramaOtwarta"},   # atrybuty gracza (serwer → klient)
    "stan_gracza": {"kontener": "StanGracza", "sygnal": "DanePakietu", "wczytany": "StanGraczaWczytany",
                    "rasa": "Race", "czekaj_s": 6.0, "maks_s": 90.0},
    "model": {"mapa": "MiasteczkoBazar", "brama": "BramaLesna", "lewe": "WrotaLewe", "prawe": "WrotaPrawa", "skrzydlo": "Wrota"},
    "teleport": {"kontener": "MiasteczkoBazarGra", "folder": "Punkty", "czesc": "E brama_lesna", "podpowiedz": "Podpowiedz"},
    "klucz": {"opoznienie_s": 5.0, "awaryjnie_s": 40.0, "promien_miasteczka": 150.0, "krok_s": 0.5},
    "otwarcie": {"zasieg": 24.0, "odstep_s": 3.0, "przytrzymanie_s": 1.3, "zasieg_prompta": 10.0, "klawisz": "E"},
    "teksty": {
        "obiekt": "Forest Gate", "akcja": "Unlock",
        "klucz_tytul": "Forest Gate Key", "klucz_opis": "You found a key!", "klucz_podpowiedz": "Hold E at the gate",
        "dymek": "OPEN!",
    },
    "dymek": {"obraz": "rbxassetid://105383434661458", "kolor": "E8452C", "proporcje": 1.3154},   # DymekKomiks (grafika Pawła)
    # scenka (sekundy od naciśnięcia E po przytrzymaniu) — jedna oś czasu, wszystko w ScenkaBramy.luau
    "scena": {
        "dojazd": [0.0, 1.8], "dymek": [1.8, 3.6], "klucz_lot": [2.3, 3.3], "klucz_wsunieciu": [3.3, 3.7],
        "klucz_obrot": [3.7, 4.3], "pekniecie": 4.5, "lancuchy": [4.7, 6.2], "wrota": [6.4, 8.2],
        "najazd": [6.4, 8.8], "trzymanie_do": 9.2, "powrot": [9.2, 10.7], "koniec": 10.9, "kat_otwarcia": 88.0,
        "kamera": {"odleglosc": 13.5, "w_bok": 5.0, "wysokosc": 2.2, "fov": 58.0, "cel_y": 8.0},   # 28.11: dymek OPEN! cały w kadrze (16:9 i 19.5:9)
        "sprzatanie_po_s": 4.0,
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
            klucz = k if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", k) and k not in ("and", "or", "not", "end", "nil") else "[%s]" % luau_napis(k)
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
