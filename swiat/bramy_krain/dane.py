#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dane pakietu „Bramy krain” (29.11.2026, polecenie Pawła: animacje otwierania pozostałych bram w duchu Bramy Leśnej)
→ zrodla/DaneBramKrain.luau (wygenerowany, nie edytować ręcznie). Status: propozycja (wariant odwracalny).

    python -B swiat/bramy_krain/dane.py              # zapisuje zrodla/DaneBramKrain.luau (gdy się zmienił)
    python -B swiat/bramy_krain/dane.py --sprawdz    # kod 1, gdy plik jest nieaktualny

Bramy na końcu krain (las → Bagno, Bagno → Dżungla, Dżungla → Pustynia) stoją w mapach pasów (swiat/*_pas, grupa
<Brama…>/Wrota) i otwierają się u gracza, który pokonał strażnika krainy (atrybut gracza ustawia serwer pasa, pakiety
*_pas_gra). Ten pakiet niczego w nich nie zmienia — rysuje u klienta kłódkę i łańcuch krainy z Blendera
(swiat/postacie/klucze_bram.py) zamiast żółtego klocka, a po wygranej ze strażnikiem gra jedną scenkę na wzór sceny
z królem przy Bramie Leśnej (od 3.12.2026, rozmowa z przewodnikiem 2.12): z pokonanego strażnika wypada klucz krainy,
kot gracza podchodzi i go podnosi, idzie do bramy, wbija klucz w kłódkę i przekręca, kłódka pęka z akcentem krainy,
łańcuch spada, wrota (kopie lokalne) otwierają się na zawiasach, a zaraz potem leci przelot kamery przez krainę za bramą
(„przelot” = id krainy w pakiecie swiat/cutscenka_biomu; od 18.12.2026 jest tam także Pustynia).
Klucz jest tylko w scenie (sesja 30.11: „klucz nie trafia do gracza”) — do ekwipunku nic nie przybywa.
Położeń nie ma w kodzie: brama z mapy w Workspace, przedbramie, zapora i prostokąt krainy z modułu DanePasa kontenera
gry krainy. Bramę otwiera strażnik POPRZEDNIEJ krainy: Strażnik Gaju → brama Bagna (kłódka-żaba), Strażnik Topieli →
brama Dżungli (kłódka z wężem), Wąż Stu Lian → brama Pustyni i Strażnik Klepsydry → brama Gór (kłódki z klocków).
"""
import argparse
import hashlib
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
ZRODLA = os.path.join(TU, "zrodla")
PLIK = "DaneBramKrain.luau"

USTAWIENIA = {
    "wersja": 1,
    "kontener": "BramyKrain",
    "bramy": [
        {"id": "bagno", "gra": "LasPasGra", "atrybut": "PokonalStraznikaLasu", "nazwa": "Swamp Gate",
         "przelot": "bagno", "klucz_tekst": "SWAMP KEY!", "akcent": "RIBBIT!", "kolor_akcentu": "47F0D8",
         "czastki": "6CC04A",
         "modele": {"kontener": "KluczeBram", "klucz": "klucz_bagno", "klodka": "klodka_bagno", "ogniwo": "ogniwo_bagno",
                    "skala_klucza": 0.8, "skala_klodki": 1.25, "skala_ogniwa": 1.15}},
        {"id": "dzungla", "gra": "BagnoPasGra", "atrybut": "PokonalStraznikaBagna", "nazwa": "Jungle Gate",
         "przelot": "dzungla", "klucz_tekst": "JUNGLE KEY!", "akcent": "HISSS!", "kolor_akcentu": "F2C230",
         "czastki": "FFE27A",
         "modele": {"kontener": "KluczeBram", "klucz": "klucz_dzungla", "klodka": "klodka_dzungla",
                    "ogniwo": "ogniwo_dzungla", "skala_klucza": 0.8, "skala_klodki": 1.2, "skala_ogniwa": 1.15}},
        {"id": "pustynia", "gra": "DzunglaPasGra", "atrybut": "PokonalStraznikaDzungli", "nazwa": "Desert Gate",
         "przelot": "pustynia", "klucz_tekst": "DESERT KEY!", "akcent": "WHOOSH!", "kolor_akcentu": "F0C070",
         "czastki": "E8C890",
         # arkusza Pustyni nie ma; klucz ma model (klucz_pustynia, 17.12: słońce z klepsydrą), kłódka i łańcuch jeszcze z klocków
         "modele": {"kontener": "KluczeBram", "klucz": "klucz_pustynia", "klodka": "klodka_pustynia",
                    "ogniwo": "ogniwo_pustynia", "skala_klucza": 0.8, "skala_klodki": 1.2, "skala_ogniwa": 1.15}},
        # 23.12.2026 (Góry w grze): brama na końcu Pustyni. Modeli (klucz-dzwonek, kłódka) jeszcze nie ma —
        # scenka rysuje je z klocków, jak kłódkę Pustyni; po dodaniu do KluczeBram podmienią się same
        {"id": "gory", "gra": "PustyniaPasGra", "atrybut": "PokonalStraznikaPustyni", "nazwa": "Peaks Gate",
         "przelot": "gory", "klucz_tekst": "PEAK KEY!", "akcent": "DING-DONG!", "kolor_akcentu": "9FD4FF",
         "czastki": "F2F8FF",
         "modele": {"kontener": "KluczeBram", "klucz": "klucz_gory", "klodka": "klodka_gory",
                    "ogniwo": "ogniwo_gory", "skala_klucza": 0.8, "skala_klodki": 1.2, "skala_ogniwa": 1.15}},
    ],
    "teksty": {"klucz": "A KEY!", "otwarte": "OPEN!"},
    "dymek": {"obraz": "rbxassetid://105383434661458", "kolor": "E8452C", "proporcje": 1.3154},
    "scena": {
        # 3.12.2026 (rozmowa z przewodnikiem 2.12, „Do poprawy w grze” p. 4): jedna scenka na wzór sceny z królem —
        # klucz wypada ze strażnika, kot go podnosi, otwiera nim bramę, zaraz potem przelot krainy za bramą
        "spokoj_s": 2.5,             # tyle sekund spokoju (kamera za graczem, bez walki i scenek) przed scenką
        "upadek_straznika_s": 1.6,   # pokonany strażnik pada (klip „upadek” albo przewrócenie bryły) i leży do końca ujęcia
        "klucz_max": 30.0,           # klucz wylatuje z miejsca strażnika, najwyżej tyle studów od kota
        "upadek_przed": 6.5,         # klucz ląduje najwyżej tyle studów przed kotem (kot do niego podchodzi)
        "lot_klucza_s": 1.1, "wysokosc_lotu": 7.0,
        "marsz_max_s": 2.8,          # kot idzie do bramy najwyżej tyle — dalej cięcie na bramę (jak w scenie króla)
        "marsz_predkosc": 22.0,      # kot idzie do bramy szybciej niż zwykle (WalkSpeed na czas marszu)
        "marsz_zaslony_s": 1.0,      # droga do bramy zastawiona (strażnik, filar areny): tyle marszu, potem cięcie
        "przed_klodka": 2.3,         # kot staje tyle przed dziurką
        "obrot_s": 0.55,             # przekręcenie klucza
        "kat_otwarcia": 86.0, "otwarcie_s": 1.6,
    },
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
        "akcent_bagno": {"id": 93573204965127, "poczatek": 15.042, "koniec": 15.4167, "glosnosc": 0.8, "tempo": 0.7},
        "akcent_dzungla": {"id": 93573204965127, "poczatek": 48.6075, "koniec": 49.7927, "glosnosc": 0.7, "tempo": 1.3},
        "akcent_gory": {"id": 93573204965127, "poczatek": 21.3673, "koniec": 23.047, "glosnosc": 0.7, "tempo": 0.8},
        "akcent_pustynia": {"id": 93573204965127, "poczatek": 29.676, "koniec": 31.2, "glosnosc": 0.6, "tempo": 1.2},
    },
}

SLOWA = {"and", "break", "do", "else", "elseif", "end", "false", "for", "function", "if", "in", "local", "nil", "not",
         "or", "repeat", "return", "then", "true", "until", "while"}


def luau(v, wc=0):
    tab, kon = "\t" * (wc + 1), "\t" * wc
    if v is None:
        return "nil"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, (list, tuple)):
        if all(isinstance(x, (int, float, str, bool)) for x in v):
            return "{ " + ", ".join(luau(x) for x in v) + " }"
        return "{\n" + "".join(tab + luau(x, wc + 1) + ",\n" for x in v) + kon + "}"
    if isinstance(v, dict):
        poz = []
        for k, x in v.items():
            klucz = k if (k.isidentifier() and k not in SLOWA) else "[%s]" % luau(k)
            poz.append(tab + "%s = %s,\n" % (klucz, luau(x, wc + 1)))
        return "{\n" + "".join(poz) + kon + "}"
    raise TypeError(type(v))


def tresc():
    D = dict(USTAWIENIA)
    skrot = hashlib.sha256(luau(D).encode("utf-8")).hexdigest()[:12]
    D["skrot"] = skrot
    return ("-- WYGENEROWANY przez swiat/bramy_krain/dane.py — nie edytować ręcznie (skrót %s).\n"
            "-- Bramy krain: kłódki i łańcuchy z Blendera, scenka klucza od strażnika z przelotem krainy (propozycja, 3.12.2026).\n"
            % skrot) + "return " + luau(D) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sprawdz", action="store_true")
    a = ap.parse_args()
    t = tresc()
    p = os.path.join(ZRODLA, PLIK)
    try:
        with open(p, encoding="utf-8") as f:
            jest = f.read()
    except OSError:
        jest = None
    if a.sprawdz:
        print(PLIK, "aktualny" if jest == t else "NIEAKTUALNY")
        sys.exit(0 if jest == t else 1)
    if jest != t:
        os.makedirs(ZRODLA, exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print("zapisano" if jest != t else "bez zmian", "swiat/bramy_krain/zrodla/" + PLIK)


if __name__ == "__main__":
    main()
