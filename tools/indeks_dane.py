#!/usr/bin/env python3
"""Dane okna Index (Paweł 26.11) i ikony przedmiotów Karola.

1. src/shared/IndeksPrzedmioty.luau — 80 przedmiotów z katalogu Karola (swiat/postacie/sklep_przedmioty.json):
   id, nazwa, klasa (wojownik / zwiadowca / mag), slot, stopień (start / las / bagno / dżungla), poziom, cena.
   Okno Index pokazuje graczowi tylko przedmioty jego klasy, pogrupowane według krain (stopni).
2. assets/processed/IkonyPrzedmiotow/<id>.png — ikony z Blendera (pole `ikona` w katalogu) przycięte i zmniejszone
   do 256 px, gotowe do wgrania (po „tak”), plus podglad.jpg — wszystkie na jednym arkuszu do akceptacji.

Plików Karola nie zmienia — tylko czyta. Użycie: python tools/indeks_dane.py
"""
import json
import sys
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
KATALOG = ROOT / "swiat/postacie/sklep_przedmioty.json"
LUAU = ROOT / "src/shared/IndeksPrzedmioty.luau"
IKONY = ROOT / "assets/processed/IkonyPrzedmiotow"
KLASA_GRY = {"wojownik": "Warrior", "zwiadowca": "Scout", "mag": "Mage"}


NAZWY_STAT = {"bron": "Damage", "pancerz": "Armor", "tarcza": "Block", "Strength": "Strength", "Constitution": "Constitution",
              "Intelligence": "Intelligence", "Dexterity": "Dexterity", "Luck": "Luck"}


def lua_tab(d):
    return "{ " + ", ".join(f"{k} = {v}" for k, v in d.items()) + " }"


# Karol 18.12 (zadanie: statystyki ×10, D-280): katalogi są w DAWNYCH punktach — Index pokazuje to samo co gra, więc
# baza i krok × skala statystyk silnika (tools/walka/dane_walki.json, stale.skala_statystyk); tarcza (ułamek) bez zmian
SKALA = json.loads((ROOT / "tools/walka/dane_walki.json").read_text(encoding="utf-8"))["stale"]["skala_statystyk"]


def lua_staty(d):
    return lua_tab({k: (v if k == "tarcza" else v * SKALA) for k, v in d.items()})


def obraz(nazwa):
    m = json.loads((ROOT / "assets/manifest.json").read_text(encoding="utf-8"))["assets"]
    i = m.get(nazwa, {}).get("roblox_image")
    return f"rbxassetid://{i}" if i else ""


def lua_str(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    d = json.loads(KATALOG.read_text(encoding="utf-8"))
    it = d["przedmioty"]
    it = list(it.values()) if isinstance(it, dict) else it
    stopnie = {s["id"]: s for s in d["stopnie"]}
    linie = [
        "-- WYGENEROWANE przez tools/indeks_dane.py z katalogu Karola swiat/postacie/sklep_przedmioty.json — nie edytuj ręcznie.",
        "-- Okno Index (src/client/OknoIndeksuClient) pokazuje graczowi przedmioty jego klasy według krain (stopni).",
        "return {",
        "\tstopnie = {",
    ]
    for s in sorted(d["stopnie"], key=lambda s: s["nr"]):
        linie.append(f"\t\t{{ id = {lua_str(s['id'])}, nazwa = {lua_str(s['nazwa'])}, kraina = {lua_str(s.get('kraina') or '')}, "
                     f"poziom = {s['poziom']}, poziomDo = {s['poziom_do']} }},")
    linie += ["\t},", "\t-- kolejność i nazwy statystyk w podpowiedzi (wartość = baza + poziom ulepszenia × krok, jak u kowala Karola)",
              "\tstatystyki = {"]
    for k, _ in d["statystyki"]:
        linie.append(f"\t\t{{ id = {lua_str(k)}, nazwa = {lua_str(NAZWY_STAT.get(k, k))} }},")
    linie += ["\t},", f"\tobrazy = {{ podpowiedz = {lua_str(obraz('PodpowiedzPeta'))}, rybka = {lua_str(obraz('CandyMenuRybka'))} }},",
              "\tprzedmioty = {"]
    # Karol 18.12 (zadanie: stare bronie zestawów): 20 dawnych broni zestawów jest w grze pod nowymi id klasyk_<stare id>
    # (katalog bronie_stare_zestawy_sklep.json niżej, w pętli puli) — stare wpisy znikają z Index (nic ich już nie daje:
    # kowal i kuźnia zamieniają je w zapisach graczy), żeby nie było starego obok nowego
    zastapione = set()
    sciezka_klasykow = ROOT / "swiat/postacie/bronie_stare_zestawy_sklep.json"
    if sciezka_klasykow.exists():
        zastapione = {x["stare_id"] for x in json.loads(sciezka_klasykow.read_text(encoding="utf-8"))["przedmioty"]}
    for x in it:
        if x["id"] in zastapione:
            continue
        klasy = x.get("klasy") or [x["klasa"]]
        linie.append(
            f"\t\t{{ id = {lua_str(x['id'])}, nazwa = {lua_str(x['nazwa'])}, "
            f"klasy = {{ {', '.join(lua_str(KLASA_GRY.get(k, k)) for k in klasy)} }}, slot = {lua_str(x['slot'])}, "
            f"stopien = {lua_str(x['stopien'])}, poziom = {x.get('poziom', 1)}, cena = {x.get('cena', 0)}, "
            f"sprzedawany = {'true' if x.get('sprzedawany') else 'false'}, "
            # D-285 (Karol 16.12.2026, pytanie 228 a): od 14.12 start bez przedmiotów — przedmiotów stopnia startowego
            # nie ma skąd wziąć, więc Index pokazuje je tylko temu, kto już je ma (znacznik jak broń D-240)
            + ("tylkoStart = true, " if x["stopien"] == "start" else "")
            + f"baza = {lua_staty(x.get('baza') or {})}, krok = {lua_staty(x.get('krok') or {})} }},")
    # 29.11.2026 (Paweł, D-182): przedmioty puli Lv 1–10 — bronie Maga i Zwiadowcy (bronie_klas_sklep.json) i zbroje
    # zestawów Lasu (zestawy_sklep.json) — żeby podpowiedź w sklepie i ekwipunku znała ich statystyki. Zbroje mają
    # w grze nazwy angielskie z src/shared/StrojeKota.luau (tabela OPISY). Ikon tu nie ma: są 2D w Shared.Items.
    # 8.12.2026 (Karol): bronie też po angielsku — pole nazwa_en katalogów (swiat/postacie/nazwy_en.py).
    en = dict(re.findall(r'^\t(\w+) = \{ "([^"]+)", "[^"]+", "rbxassetid://\d+", "\w+" \},$',
                         (ROOT / "src/shared/StrojeKota.luau").read_text(encoding="utf-8"), re.M))
    pula = []
    for plik in ("bronie_klas_sklep.json", "zestawy_sklep.json"):
        sciezka = ROOT / "swiat/postacie" / plik
        if sciezka.exists():
            pula += json.loads(sciezka.read_text(encoding="utf-8"))["przedmioty"]
    # 6.12.2026 (Paweł: „dołożyć też ikony broni do danego setu”): broń i tarcza setu dostają pole zestaw = id zestawu
    # zbroi (nazwa setu z katalogu broni → id zestawu z katalogów zbroi gładkich) — okno Index rysuje je w kafelkach
    # tego zestawu. Bronie i tarcze Unique (bronie_unique_sklep.json) dochodzą z zestawem swojego stroju.
    zestaw_setu = {}
    # 16.12.2026 (D-285, agent Karola): sety epickie i legendarne Lasu — osobne katalogi swiat/postacie/sety_las_sklep.py
    for plik in ("zbroje_gladkie_krainy_sklep.json", "zbroje_gladkie_sklep.json", "zbroje_gladkie_unique_sklep.json",
                 "zbroje_gladkie_las_sklep.json",
                 "zbroje_gladkie_pustynia_sklep.json",   # Karol 17.12 (zadanie: kuźnia Pustyni): sety Pustyni
                 "zbroje_gladkie_gory_sklep.json"):   # Karol 21.12 (zadanie: Góry — D-319): sety_gory_sklep.py
        sciezka = ROOT / "swiat/postacie" / plik
        if sciezka.exists():
            for z in json.loads(sciezka.read_text(encoding="utf-8"))["przedmioty"]:
                if z.get("set") and z.get("zestaw"):
                    zestaw_setu[(z["klasa"], z["set"])] = z["zestaw"]
    for plik in ("bronie_unique_sklep.json", "bronie_las_legendy_sklep.json",   # + bronie setów Lasu (D-285, 16.12)
                 "bronie_pustynia_sklep.json",   # Karol 17.12 (zadanie: kuźnia Pustyni): bronie i tarcze Pustyni
                 "bronie_gory_sklep.json",   # Karol 21.12 (zadanie: Góry — D-319): sety_gory_sklep.py
                 "bronie_stare_zestawy_sklep.json"):   # Karol 18.12 (zadanie: stare bronie zestawów): klasyk_*
        sciezka = ROOT / "swiat/postacie" / plik
        if sciezka.exists():
            znane = {x["id"] for x in pula}
            pula += [dict(x, stopien=x.get("stopien") or "") for x in
                     json.loads(sciezka.read_text(encoding="utf-8"))["przedmioty"] if x["id"] not in znane]
    for x in pula:
        klasy = x.get("klasy") or [x["klasa"]]
        zestaw = zestaw_setu.get((x["klasa"], x.get("set"))) if x["slot"] in ("Weapon", "OffHand") else None
        linie.append(
            f"\t\t{{ id = {lua_str(x['id'])}, nazwa = {lua_str(en.get(x['id']) or x.get('nazwa_en') or x['nazwa'])}, "
            f"klasy = {{ {', '.join(lua_str(KLASA_GRY.get(k, k)) for k in klasy)} }}, slot = {lua_str(x['slot'])}, "
            f"stopien = {lua_str(x['stopien'])}, poziom = {x.get('poziom', 1)}, cena = {x.get('cena', 0)}, "
            f"sprzedawany = true, pula = true, "
            + (f"zestaw = {lua_str(zestaw)}, " if zestaw else "")
            + (f"ikona = {lua_str(x['ikona_roblox'])}, " if x.get("ikona_roblox") else "")
            + ("tylkoStart = true, " if x.get("tylko_start") else "")   # D-240: broń tylko z zestawu podstawowego
            + f"baza = {lua_staty(x.get('baza') or {})}, krok = {lua_staty(x.get('krok') or {})} }},")
    # 4.12.2026 (Paweł: „każda kraina po kolei dodawaj też do indeksu”): zbroje gładkie — zwykłe i epickie krain,
    # legendy i Unique (katalogi swiat/postacie/zbroje_gladkie_sklep.py). Znacznik gladka = true: okno Index rysuje
    # je zestawami z Shared.ZbrojeGladkieIndeks, a w starej liście według stopni je pomija; tu są dla podpowiedzi.
    gladkie = []
    for plik in ("zbroje_gladkie_krainy_sklep.json", "zbroje_gladkie_sklep.json", "zbroje_gladkie_unique_sklep.json",
                 "zbroje_gladkie_las_sklep.json",
                 "zbroje_gladkie_pustynia_sklep.json",   # Karol 17.12 (zadanie: kuźnia Pustyni): sety Pustyni
                 "zbroje_gladkie_gory_sklep.json"):   # Karol 21.12 (zadanie: Góry — D-319): sety_gory_sklep.py
        sciezka = ROOT / "swiat/postacie" / plik
        if sciezka.exists():
            gladkie += json.loads(sciezka.read_text(encoding="utf-8"))["przedmioty"]
    for x in gladkie:
        klasy = x.get("klasy") or [x["klasa"]]
        linie.append(
            f"\t\t{{ id = {lua_str(x['id'])}, nazwa = {lua_str(x.get('nazwa_en') or x['nazwa'])}, "
            f"klasy = {{ {', '.join(lua_str(KLASA_GRY.get(k, k)) for k in klasy)} }}, slot = {lua_str(x['slot'])}, "
            f"stopien = {lua_str(x.get('stopien') or '')}, poziom = {x.get('poziom', 1)}, cena = {x.get('cena', 0)}, "
            f"sprzedawany = {'true' if x.get('sprzedawany') else 'false'}, pula = true, gladka = true, "
            f"baza = {lua_staty(x.get('baza') or {})}, krok = {lua_staty(x.get('krok') or {})} }},")
    # D-333 (Paweł 24.12.2026): legendarne sety klas za Robuxy (swiat/postacie/sety_premium_sklep.py). Pole sklep = true:
    # okno Index pokazuje je dopiero po zdobyciu, atrapa kuźni ich nie wykuwa. `baza` to od razu liczby gotowej części
    # (Legendary, ocena startowa F: dawne punkty × skala × 2), bo przedmiot ma zawsze te same statystyki — z nich okno
    # sklepu pokazuje kartę części, której gracz jeszcze nie ma.
    sklep = []
    for plik in ("bronie_premium_sklep.json", "zbroje_gladkie_premium_sklep.json"):
        sciezka = ROOT / "swiat/postacie" / plik
        if sciezka.exists():
            sklep += json.loads(sciezka.read_text(encoding="utf-8"))["przedmioty"]
    mnoznik = json.loads((ROOT / "swiat/kuznia/ustawienia.json").read_text(encoding="utf-8"))["rzadkosci"]["legendary"]["mnoznik"]
    for x in sklep:
        gotowe_staty = {k: (round(v * mnoznik, 2) if k == "tarcza" else int(v * SKALA * mnoznik + 0.5)) for k, v in x["baza"].items()}
        bron = x["slot"] in ("Weapon", "OffHand")
        linie.append(
            f"\t\t{{ id = {lua_str(x['id'])}, nazwa = {lua_str(x['nazwa_en'])}, klasy = {{ {lua_str(KLASA_GRY[x['klasa']])} }}, "
            f"slot = {lua_str(x['slot'])}, stopien = {lua_str(x['stopien'])}, poziom = {x['poziom']}, cena = 0, "
            f"sprzedawany = false, pula = true, sklep = true, "
            + (f"zestaw = {lua_str(x['sklep'])}, ikona = {lua_str(x['ikona_roblox'])}, " if bron else "gladka = true, ")
            + f"baza = {lua_tab(gotowe_staty)}, krok = {{  }} }},")
    linie += ["\t},", "}", ""]
    LUAU.write_text("\n".join(linie), encoding="utf-8")
    print("ok", LUAU.relative_to(ROOT), len(it) - len(zastapione), "przedmiotów katalogu +", len(pula), "z puli +", len(gladkie), "zbroi gładkich +", len(sklep), "z setów za Robuxy")
    if "--bez-ikon" in sys.argv:   # same dane (bez ponownego przycinania ikon z renderów Blendera)
        return

    IKONY.mkdir(parents=True, exist_ok=True)
    gotowe = []
    for x in it:
        src = ROOT / "swiat/postacie" / x["ikona"]
        im = Image.open(src).convert("RGBA")
        bb = im.getbbox()
        if bb:
            im = im.crop(bb)
        bok = max(im.size)
        kw = Image.new("RGBA", (bok, bok), (0, 0, 0, 0))
        kw.paste(im, ((bok - im.width) // 2, (bok - im.height) // 2))
        kw = kw.resize((256, 256), Image.LANCZOS)
        kw.save(IKONY / f"{x['id']}.png", optimize=True)
        gotowe.append((x, kw))
    # arkusz do akceptacji: wiersze = klasa × kraina
    kol, k = 10, 112
    try:
        f = ImageFont.truetype("arial.ttf", 11)
    except OSError:
        f = ImageFont.load_default()
    rzedy = (len(gotowe) + kol - 1) // kol
    ark = Image.new("RGB", (kol * k, rzedy * (k + 16)), (222, 196, 150))
    gotowe.sort(key=lambda g: (g[0]["klasa"], stopnie[g[0]["stopien"]]["nr"], g[0]["slot"]))
    dr = ImageDraw.Draw(ark)
    for i, (x, ikona) in enumerate(gotowe):
        cx, cy = (i % kol) * k, (i // kol) * (k + 16)
        ark.paste(ikona.resize((k - 8, k - 8), Image.LANCZOS), (cx + 4, cy + 2), ikona.resize((k - 8, k - 8), Image.LANCZOS))
        dr.text((cx + 4, cy + k - 4), x["id"][:18], fill=(50, 30, 15), font=f)
    ark.save(IKONY / "podglad.jpg", quality=88)
    print("ok ikony", len(gotowe), "arkusz", ark.size)


if __name__ == "__main__":
    main()
