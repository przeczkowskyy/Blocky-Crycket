# -*- coding: utf-8 -*-
"""Przebudowane pety jajka Dżungli (Paweł, 29.11.2026: „popraw te pety z jajka dżungli, ulepsz je i potem
zaimplementuj zmienione pety do gry”) — bryły z podglądu w Studio zamiast dotychczasowych klocków.

Skąd bryły: tools/studio/pety_dzungli_podglad.luau buduje pety w Workspace/PetyDzungliPodglad (każda część ma atrybut
Kosc), tools/pety_dzungli_eksport.py zapisuje je do swiat/postacie/przebudowa_dane/<id>.json. Ten moduł robi z nich
zwykłą Postac: te same nazwy kości i te same klipy co dotąd (funkcja _klipy z modułu peta), więc dane_petow.py,
rigi i gra działają bez zmian. Model peta (np. jaguarek.py) woła:

    if przebudowa_pawla.jest(ID):
        return przebudowa_pawla.zbuduj(ID, "Jaguarek", _klipy, PALETA)

Powrót do starych klocków: usunąć plik przebudowa_dane/<id>.json (stara budowa zostaje w module jako zbuduj_klocki).
Układ podglądu = układ modeli (przód +Z, lewa strona peta +X, y = 0 na ziemi); skala liczona z wysokości docelowej.

Od 29.11.2026 wieczorem (Karol: „niechaj wgra wszystkie te pety…”) tą samą drogą idą pety jajka Lasu (podgląd Pawła
tools/studio/pet_lasu_podglad.luau, „wersja 1”) i jajka Bagna (tools/studio/pety_bagna_podglad.luau według arkuszy
assets/refs/pety_bagno/). Ich podglądy nie mają atrybutu Kosc — dane pisze tools/pety_przebudowa_eksport.py (kość
według nazwy i położenia części, bez efektów rzadkości z podglądu, które gra robi przy pecie).
"""
import json
import os

from swiat.postacie.biblioteka.postac import Postac, macierz_obrotu

TU = os.path.dirname(os.path.abspath(__file__))
DANE = os.path.join(TU, "przebudowa_dane")

# id → wysokość w grze (studs, bez skali z ustawień petów), kość zaczepu głowy, kości: (nazwa, rodzic, staw w układzie
# podglądu). Nazwy i kolejność kości jak w dotychczasowych modelach — klipy odwołują się do nich po nazwie.
PETY = {
    "ananasik": {"wysokosc": 2.55, "glowa": "Korona", "kosci": [
        ("Tulow", "Root", (0, 1.5, 0)), ("Korona", "Tulow", (0, 6.7, 0)),
        ("RekaL", "Tulow", (2.2, 4.3, 0.5)), ("NogaL", "Tulow", (0.9, 1.6, 0)),
        ("RekaP", "Tulow", (-2.2, 4.5, 0.2)), ("NogaP", "Tulow", (-0.9, 1.6, 0))]},
    "leniwczyk": {"wysokosc": 2.35, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 1.5, 0)), ("Glowa", "Tulow", (0, 4.6, 0.5)), ("Kwiat", "Glowa", (2.2, 6.7, 1.3)),
        ("RekaL", "Tulow", (2.1, 4.2, 0.4)), ("NogaL", "Tulow", (1.0, 1.5, 0)),
        ("RekaP", "Tulow", (-2.3, 4.5, 0.3)), ("NogaP", "Tulow", (-1.0, 1.5, 0))]},
    "tukanik": {"wysokosc": 2.35, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 1.7, 0)), ("Glowa", "Tulow", (0, 5.5, 0.2)), ("Dziob", "Glowa", (0, 6.3, 1.4)),
        ("Ogon", "Tulow", (0, 2.9, -1.6)),
        ("SkrzydloL", "Tulow", (1.9, 4.6, -0.1)), ("NogaL", "Tulow", (0.85, 1.8, 0)),
        ("SkrzydloP", "Tulow", (-1.9, 4.6, -0.1)), ("NogaP", "Tulow", (-0.85, 1.8, 0))]},
    "posazek": {"wysokosc": 2.9, "glowa": "Pioropusz", "kosci": [
        ("Tulow", "Root", (0, 1.4, 0)), ("Glowa", "Tulow", (0, 4.9, 0)), ("Pioropusz", "Glowa", (0, 8.8, -0.3)),
        ("RekaL", "Tulow", (2.1, 4.2, 0)), ("NogaL", "Tulow", (0.8, 1.4, 0)),
        ("RekaP", "Tulow", (-2.1, 4.2, 0)), ("NogaP", "Tulow", (-0.8, 1.4, 0))]},
    "jaguarek": {"wysokosc": 2.25, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 3.5, 0)), ("Glowa", "Tulow", (0, 5.4, 1.4)),
        ("LapaPrzodL", "Tulow", (1.0, 2.5, 1.5)), ("LapaTylL", "Tulow", (1.0, 2.5, -1.7)),
        ("LapaPrzodP", "Tulow", (-1.0, 2.5, 1.5)), ("LapaTylP", "Tulow", (-1.0, 2.5, -1.7)),
        ("Ogon", "Tulow", (0, 4.0, -2.5)), ("OgonKoniec", "Ogon", (0.3, 6.8, -4.1))]},
    # --- jajko Lasu (29.11.2026, Karol: „niechaj wgra wszystkie te pety…”; podgląd Pawła tools/studio/pet_lasu_podglad.luau,
    # „wersja 1”; dane: tools/pety_przebudowa_eksport.py las). Kości i klipy jak w dotychczasowych modelach.
    "zoledziak": {"wysokosc": 2.4, "glowa": "Czapka", "kosci": [
        ("Tulow", "Root", (0, 1.3, 0)), ("Czapka", "Tulow", (0, 4.9, 0)), ("Ogonek", "Czapka", (0.25, 6.7, 0)),
        ("RekaL", "Tulow", (1.85, 3.75, 0.25)), ("NogaL", "Tulow", (0.8, 1.35, 0)),
        ("RekaP", "Tulow", (-1.85, 3.65, 0.4)), ("NogaP", "Tulow", (-0.8, 1.35, 0))]},
    "mchowy_slimak": {"wysokosc": 2.6, "glowa": "Muszla", "kosci": [
        ("Cialo", "Root", (0, 0.6, 0)), ("Glowa", "Cialo", (0, 2.6, 2.1)),
        ("CzulekL", "Glowa", (0.95, 5.2, 2.2)), ("CzulekP", "Glowa", (-0.95, 5.2, 2.2)),
        ("Muszla", "Cialo", (0, 1.3, -0.9)), ("Grzybek", "Muszla", (0.4, 5.3, -1.5))]},
    "lisciolis": {"wysokosc": 2.55, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 2.2, 0)), ("Glowa", "Tulow", (0, 3.7, 1.4)),
        ("UchoL", "Glowa", (1.25, 6.4, 1.5)), ("LapaPrzodL", "Tulow", (0.95, 1.9, 1.25)),
        ("LapaTylL", "Tulow", (0.95, 1.9, -1.25)), ("UchoP", "Glowa", (-1.25, 6.4, 1.5)),
        ("LapaPrzodP", "Tulow", (-0.95, 1.9, 1.25)), ("LapaTylP", "Tulow", (-0.95, 1.9, -1.25)),
        ("Ogon", "Tulow", (0, 2.9, -1.9)), ("OgonLisc", "Ogon", (0, 5.0, -4.1))]},
    "swietlikowka": {"wysokosc": 3.3, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 1.2, 0)), ("Glowa", "Tulow", (0, 3.8, 0)),
        ("PiorkoL", "Glowa", (1.65, 6.6, 0)), ("SkrzydloL", "Tulow", (1.5, 3.3, -0.4)),
        ("PiorkoP", "Glowa", (-1.65, 6.6, 0)), ("SkrzydloP", "Tulow", (-1.5, 3.3, -0.4)),
        ("Swietlik1", "Tulow", (0, 4.0, 0.3)), ("Swietlik2", "Tulow", (0, 4.0, 0.3)),
        ("Swietlik3", "Tulow", (0, 4.0, 0.3))]},
    "jelonek_gaju": {"wysokosc": 3.25, "glowa": "Poroze", "kosci": [
        ("Tulow", "Root", (0, 3.6, 0)), ("Szyja", "Tulow", (0, 4.8, 1.3)), ("Glowa", "Szyja", (0, 6.3, 2.1)),
        ("UchoL", "Glowa", (1.7, 7.95, 2.1)), ("NogaPrzodL", "Tulow", (0.8, 3.3, 1.35)),
        ("NogaTylL", "Tulow", (0.8, 3.3, -1.35)), ("UchoP", "Glowa", (-1.7, 7.95, 2.1)),
        ("NogaPrzodP", "Tulow", (-0.8, 3.3, 1.35)), ("NogaTylP", "Tulow", (-0.8, 3.3, -1.35)),
        ("Poroze", "Glowa", (0, 8.8, 2.2)), ("Ogonek", "Tulow", (0, 4.5, -2.0))]},
    # --- jajko Bagna (29.11.2026; podgląd Pawła według arkuszy assets/refs/pety_bagno/, tools/studio/pety_bagna_podglad.luau;
    # dane: tools/pety_przebudowa_eksport.py bagno). Ręce pałkusia na tułowiu (w arkuszu wyrastają z zielonego ciała),
    # liść lilii żółwika na głowie (Kwiat → Glowa) — reszta kości i rodziców jak dotąd.
    "palkus": {"wysokosc": 2.7, "glowa": "Szpic", "kosci": [
        ("Tulow", "Root", (0, 1.5, 0)), ("Kolba", "Tulow", (0, 3.1, 0)), ("Szpic", "Kolba", (0, 7.6, 0)),
        ("RekaL", "Tulow", (0.6, 2.75, 0)), ("NogaL", "Tulow", (0.45, 1.5, 0)),
        ("RekaP", "Tulow", (-0.6, 2.75, 0)), ("NogaP", "Tulow", (-0.45, 1.5, 0))]},
    "nenufarek": {"wysokosc": 2.2, "glowa": "Kwiat", "kosci": [
        ("Tulow", "Root", (0, 1.0, 0)), ("Glowa", "Tulow", (0, 2.8, 0.1)), ("Kwiat", "Glowa", (0.15, 6.2, 0.2)),
        ("Ogonek", "Tulow", (0, 0.9, -1.0)),
        ("NogaPrzodL", "Tulow", (1.2, 2.6, 0.3)), ("NogaTylL", "Tulow", (0.75, 1.1, 0.1)),
        ("NogaPrzodP", "Tulow", (-1.2, 2.6, 0.3)), ("NogaTylP", "Tulow", (-0.75, 1.1, 0.1))]},
    "wazeczka": {"wysokosc": 2.5, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 4.2, 0)), ("Glowa", "Tulow", (0, 6.1, 0)), ("Odwlok", "Tulow", (0, 3.5, -0.1)),
        ("Ogon", "Odwlok", (-0.35, 1.2, -0.1)),
        ("SkrzydloPrzodL", "Tulow", (1.0, 5.6, -0.6)), ("SkrzydloPrzodP", "Tulow", (-1.0, 5.6, -0.6)),
        ("SkrzydloTylL", "Tulow", (0.9, 4.7, -0.6)), ("SkrzydloTylP", "Tulow", (-0.9, 4.7, -0.6))]},
    "ognik": {"wysokosc": 2.7, "glowa": "Plomyk", "uziemij": True, "kosci": [
        ("Tulow", "Root", (0, 5.4, 0)), ("Plomien", "Tulow", (0, 6.6, 0)), ("Plomyk", "Plomien", (0.15, 8.1, 0)),
        ("RaczkaL", "Tulow", (2.2, 4.8, 0.4)), ("RaczkaP", "Tulow", (-2.2, 4.8, 0.4)),
        ("Smuga", "Tulow", (0, 3.0, 0)), ("Smuga2", "Smuga", (-0.3, 0.8, 0)),
        ("Iskra1", "Tulow", (0, 5.4, 0.2)), ("Iskra2", "Tulow", (0, 5.4, 0.2))]},
    "perlowa_wydra": {"wysokosc": 2.65, "glowa": "Glowa", "kosci": [
        ("Tulow", "Root", (0, 1.4, 0)), ("Glowa", "Tulow", (0, 4.5, 0.1)),
        ("LapaL", "Tulow", (1.8, 4.4, 0.4)), ("NogaL", "Tulow", (0.85, 1.3, 0.05)),
        ("LapaP", "Tulow", (-1.8, 4.4, 0.4)), ("NogaP", "Tulow", (-0.85, 1.3, 0.05)),
        ("Ogon", "Tulow", (-0.7, 1.0, -0.9)), ("Ogon2", "Ogon", (-3.3, 1.7, -0.5)), ("Perla", "Tulow", (0, 3.3, 2.15))]},
}


def plik(pet_id):
    return os.path.join(DANE, pet_id + ".json")


def jest(pet_id):
    """Czy dla peta są dane przebudowy (bez pliku model buduje się ze starych klocków)."""
    return pet_id in PETY and os.path.isfile(plik(pet_id))


def _pudelko(czesci):
    """Skrzynka osiowa listy części (środek p, obrót r w stopniach, rozmiar s)."""
    mn, mx = [1e9] * 3, [-1e9] * 3
    for c in czesci:
        R = macierz_obrotu(*c["r"])
        for i in range(3):
            pol = sum(abs(R[i][j]) * c["s"][j] for j in range(3)) / 2.0
            mn[i] = min(mn[i], c["p"][i] - pol)
            mx[i] = max(mx[i], c["p"][i] + pol)
    return mn, mx


def zbuduj(pet_id, nazwa, klipy, paleta=None):
    """Postac z danych przebudowy: bryły z podglądu przeskalowane do wysokości z PETY, kości i klipy jak dotąd."""
    opis = PETY[pet_id]
    with open(plik(pet_id), encoding="utf-8") as f:
        czesci = json.load(f)["czesci"]
    znane = {k[0] for k in opis["kosci"]}
    obce = sorted({c["kosc"] for c in czesci} - znane)
    if obce:
        raise ValueError("%s: części na nieznanych kościach %s (są: %s)" % (pet_id, obce, sorted(znane)))
    mn, mx = _pudelko(czesci)
    # 29.11.2026: „uziemij” — część poniżej ziemi (ogon ognika w podglądzie wchodzi w postument) → pet i stawy w górę
    dy = -mn[1] if opis.get("uziemij") and mn[1] < 0 else 0.0
    if dy:
        czesci = [dict(c, p=[c["p"][0], c["p"][1] + dy, c["p"][2]]) for c in czesci]
        mn, mx = _pudelko(czesci)
    sk = opis["wysokosc"] / mx[1]

    p = Postac(pet_id, nazwa, typ="stwor", skala=1.0, faza=0.03, paleta=paleta or {})
    stawy = {}
    for kosc, rodzic, staw in opis["kosci"]:
        swoje = [c for c in czesci if c["kosc"] == kosc]
        st = tuple(v * sk for v in (staw[0], staw[1] + dy, staw[2]))
        stawy[kosc] = st
        if swoje:
            a, b = _pudelko(swoje)
            rozmiar = tuple(max(0.05, (b[i] - a[i]) * sk) for i in range(3))
            srodek = tuple((a[i] + b[i]) / 2.0 * sk - st[i] for i in range(3))
        else:
            rozmiar, srodek = (0.2, 0.2, 0.2), (0.0, 0.0, 0.0)
        p.kosc(kosc, rodzic, staw=st, czesc=rozmiar, srodek=srodek)
    for c in czesci:
        st = stawy[c["kosc"]]
        pos = tuple(c["p"][i] * sk - st[i] for i in range(3))
        rozmiar = tuple(max(0.021, v * sk) for v in c["s"])
        with p.na(c["kosc"], od="staw"):
            if c["k"] == "kula":
                p.kula(c["n"], pos, rozmiar, c["c"], c["m"], rot=c["r"], segm=12)
            elif c["k"] == "walec":
                p.walec(c["n"], pos, rozmiar, c["c"], c["m"], rot=c["r"], faza=0.0, segm=12)
            elif c["k"] == "klin":
                p.klin(c["n"], pos, rozmiar, c["c"], c["m"], rot=c["r"], faza=0.0)
            else:
                p.blok(c["n"], pos, rozmiar, c["c"], c["m"], rot=c["r"], faza=min(0.03, min(rozmiar) / 4.0))
    tulow = opis["kosci"][0][0]
    p.zaczep("RootAttachment", tulow, (0, -stawy[tulow][1], 0))
    p.zaczep("GlowaAttachment", opis["glowa"], (0, opis["wysokosc"] + 0.25 - stawy[opis["glowa"]][1], 0))
    klipy(p)
    p.ustaw_poze_renderu("spoczynek", 12)
    return p
