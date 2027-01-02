#!/usr/bin/env python3
"""Wspólne części okien Candy Sky (D-249) do gry — te same, z których złożone są makiety w assets/makiety/candy-sky/.

Źródło: kod makiet (assets/makiety/candy-sky/kod/indeks_candy_makieta.py — okno z banerem, X, pigułki, ramki rzadkości),
uruchamiany tutaj tylko do miejsca, w którym kończą się funkcje pomocnicze. Wynik: assets/processed/CandyKit/
  CandyOkno1..4.png     rama okna 1740 × 1000 z banerem tytułu i białym wnętrzem, bez przycisku X, w czterech kaflach
                        (Roblox zmniejsza obrazy powyżej 1024 px)
  CandyX.png            czerwony przycisk X (D-258)
  CandyPill<Kolor>.png  pigułki guzików: Yellow, Blue, Green, Red (końce bez zmian, środek rozciągany)
  CandyFrame<Rz>.png    ramki kafelków w kolorach rzadkości + CandySlotEmpty.png (pusty slot)
  kit.json              wymiary i punkty okna (wnętrze, baner, pas nagłówka, miejsce X) dla builderów okien

Użycie:
  python tools/candy_kit.py            wycina części i zapisuje kit.json (+ _podglad.jpg)
  python tools/candy_kit.py luau       src/shared/IkonyPetow.luau (ikony 2D petów, PetIkona<Id>) i src/shared/CandyKit.luau (ramki, pusty slot, kolory, ikony) z assets/manifest.json
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KOD = ROOT / "assets/makiety/candy-sky/kod"
OUT = ROOT / "assets/processed/CandyKit"
RZADKOSCI = ["common", "uncommon", "rare", "epic", "legendary", "unique"]


def wytnij():
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = ROOT / "build/candy_kit_tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    zrodlo = (KOD / "indeks_candy_makieta.py").read_text(encoding="utf-8")
    zrodlo = zrodlo[:zrodlo.index("# =====")]
    sys.path.insert(0, str(KOD))
    argv, cwd = sys.argv, os.getcwd()
    sys.argv = ["indeks_candy_makieta.py", str(KOD / "wejscie/arkusz_czesci.png"), str(KOD / "wejscie/okno_eq.png"),
                str(KOD / "wejscie/tlo_miasteczko.jpg"), str(ROOT), str(tmp)]
    g = {"__file__": str(KOD / "indeks_candy_makieta.py"), "__name__": "candy_kit"}
    try:
        exec(compile(zrodlo, "indeks_candy_makieta.py", "exec"), g)
    finally:
        sys.argv = argv
        os.chdir(cwd)
    # okno bez przycisku X (X jest osobnym guzikiem w grze)
    okno, guzik_x, xy = g["wyczysc_x"](g["OKNO_PUSTE"].copy())
    w, h = okno.size
    assert (w, h) == (1740, 1000), (w, h)
    for i, (cx, cy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)], 1):
        okno.crop((cx * w // 2, cy * h // 2, (cx + 1) * w // 2, (cy + 1) * h // 2)).save(OUT / f"CandyOkno{i}.png")
    guzik_x.save(OUT / "CandyX.png")
    przebarw = g["przebarw"]
    pigulki = {"Yellow": g["P_ZOLTA"], "Blue": g["P_NIEB"],
               "Green": przebarw(g["P_ZOLTA"], dh=44, ms=0.80, mv=0.84), "Red": przebarw(g["P_ZOLTA"], dh=-33, ms=1.0, mv=0.98)}
    for n, im in pigulki.items():
        im.save(OUT / f"CandyPill{n}.png")
    for rz in RZADKOSCI:
        g["RAMKA"][rz].save(OUT / f"CandyFrame{rz.capitalize()}.png")
    g["PUSTY"].save(OUT / "CandySlotEmpty.png")
    wo = g["wo"]
    kit = {
        "okno": [w, h], "wnetrze": list(g["WN"]), "pas_y": round(float(g["pas_y"]), 1),
        "tytul": [round(float(v), 1) for v in wo(800, 92)], "x": [int(xy[0]), int(xy[1]), guzik_x.width, guzik_x.height],
        "naglowek_lewy_x": round(float(wo(70, 0)[0]), 1), "naglowek_prawy_x": round(float(wo(1392, 0)[0]), 1),
        "pigulki": {n: [im.width, im.height] for n, im in pigulki.items()},
        "ramki": {rz: list(g["RAMKA"][rz].size) for rz in RZADKOSCI}, "pusty": list(g["PUSTY"].size),
        "kolory_rzadkosci": {rz: "%02X%02X%02X" % tuple(g["KOLOR_RZ"][rz]) for rz in RZADKOSCI},
    }
    (OUT / "kit.json").write_text(json.dumps(kit, indent=1) + "\n", encoding="utf-8")
    # arkusz kontrolny
    ark = Image.new("RGB", (1740, 1000 + 330), (40, 50, 90))
    ark.paste(okno, (0, 0), okno)
    ark.paste(guzik_x, (20, 1010), guzik_x)
    x = 160
    for im in pigulki.values():
        m = im.copy()
        m.thumbnail((300, 90))
        ark.paste(m, (x, 1020), m)
        x += 320
    x = 20
    for rz in RZADKOSCI + ["pusty"]:
        m = (g["PUSTY"] if rz == "pusty" else g["RAMKA"][rz]).resize((150, 150))
        ark.paste(m, (x, 1150), m)
        x += 170
    ark.save(OUT / "_podglad.jpg", quality=88)
    print(json.dumps(kit))


def luau():
    man = json.loads((ROOT / "assets/manifest.json").read_text(encoding="utf-8"))["assets"]
    pliki = sorted(p.stem for p in (ROOT / "assets/processed/PetyIkony2D").glob("*.png"))
    linie = ["-- WYGENEROWANE przez tools/candy_kit.py luau z assets/manifest.json — nie edytuj ręcznie.",
             "-- Ikony 2D petów (PetIkona<Id>, D-257) dla okien Candy Sky: okno petów, Index. Klucz = id peta z danych Karola.",
             "return {"]
    for pid in pliki:
        nazwa = "PetIkona" + "".join(c.capitalize() for c in pid.split("_"))
        rid = man.get(nazwa, {}).get("roblox_image")
        if rid:
            linie.append(f'\t{pid} = "rbxassetid://{rid}",')
        else:
            print("brak w Roblox:", nazwa)
    linie.append("}")
    (ROOT / "src/shared/IkonyPetow.luau").write_text("\n".join(linie) + "\n", encoding="utf-8")
    print("ok src/shared/IkonyPetow.luau", len(linie) - 4)
    # części wspólne okien: ramki rzadkości, pusty slot, kolory, ikony okna petów
    kit = json.loads((OUT / "kit.json").read_text(encoding="utf-8"))

    def rid(nazwa):
        i = man.get(nazwa, {}).get("roblox_image")
        if not i:
            print("brak w Roblox:", nazwa)
        return f'"rbxassetid://{i or 0}"'

    linie = ["-- WYGENEROWANE przez tools/candy_kit.py luau z assets/manifest.json — nie edytuj ręcznie.",
             "-- Części wspólne okien Candy Sky (D-249): ramki kafelków według rzadkości, pusty slot, kolory rzadkości, ikony.",
             "return {", "\tRamka = {"]
    linie += [f"\t\t{rz} = {rid('CandyFrame' + rz.capitalize())}," for rz in RZADKOSCI]
    linie += ["\t},", f"\tPusty = {rid('CandySlotEmpty')},", "\tKolor = {"]
    linie += [f'\t\t{rz} = "{kit["kolory_rzadkosci"][rz]}",' for rz in RZADKOSCI]
    linie += ["\t},", "\tIkona = {"]
    linie += [f"\t\t{n} = {rid('PetyOkno' + n)}," for n in ("Klodka", "Plecak", "Ptaszek", "Plus", "Strzalka", "Lapa", "Gwiazda", "Metka")]
    linie += ["\t},"]
    # boczne zakładki plecaka (2.01.2027, tools/eq_zakladki_kolory.py); dwie wersje były już w zestawie makiety 02
    linie += ["\t-- okno ekwipunku, boczne zakładki plecaka: { żółta = wybrana, niebieska = pozostałe }", "\tZakladkiPlecaka = {"]
    linie += [f"\t\tTab{k} = {{ {rid('EqZakladka' + k + z)}, {rid('EqZakladka' + k + n)} }}," for k, z, n in
              (("Weapons", "", "Niebieska"), ("Armor", "Zolta", ""), ("Jewelry", "Zolta", "Niebieska"), ("Others", "Zolta", "Niebieska"))]
    linie += ["\t},"]
    # karta przedmiotu i menu kołowe (makiety 03 i 04): obrazy i wymiary z tools/karta_candy_czesci.py
    kj = ROOT / "assets/processed/CandyKarta/karta.json"
    if kj.exists():
        kd = json.loads(kj.read_text(encoding="utf-8"))
        k, pr = kd["karta"], kd["pierscien"]
        linie += ["\t-- karta przedmiotu (makieta 03): rama rozciągana w pionie (Slice), nagłówek i plakietka oceny barwione kolorem;",
                  "\t-- wymiary w pikselach obrazu ramy (tools/karta_candy_czesci.py)",
                  "\tKarta = {",
                  f"\t\tRama = {rid('CandyKartaRama')},", f"\t\tNaglowek = {rid('CandyKartaNaglowek')},",
                  f"\t\tOcena = {rid('CandyKartaOcena')},",
                  f"\t\tObraz = {{ {k['obraz'][0]}, {k['obraz'][1]} }},",
                  f"\t\tSliceGora = {k['slice_gora']},", f"\t\tSliceDol = {k['slice_dol']},",
                  "\t\tNaglowekRect = { " + ", ".join(str(v) for v in k["naglowek"]) + " },",
                  f"\t\tFiolet = {{ {k['fiolet'][0]}, {k['fiolet'][1]} }},",
                  f"\t\tDolWnetrza = {k['dol_wnetrza_od_dolu']},",
                  "\t},",
                  "\t-- menu kołowe przedmiotu (makieta 04): pierścień z dwiema podziałkami, rybka, znak anulowania;",
                  "\t-- ROtworu = promień otworu z obwódką w ułamku średnicy obrazu",
                  "\tMenu = {",
                  f"\t\tPierscien = {rid('CandyMenuPierscien')},", f"\t\tRybka = {rid('CandyMenuRybka')},",
                  f"\t\tAnuluj = {rid('CandyMenuAnuluj')},", f"\t\tROtworu = {pr['r_pasa_wewn']},",
                  "\t},"]
    # okno drzewka umiejętności (makieta 05): tło w 4 kaflach, heksy w kolorach gałęzi, zakładki, licznik
    dj = ROOT / "assets/processed/CandyDrzewko/drzewko.json"
    if dj.exists():
        dd = json.loads(dj.read_text(encoding="utf-8"))
        hx = dd["heks"]

        def prost(r):
            return "{ " + ", ".join(str(v) for v in r) + " }"
        linie += ["\t-- okno drzewka umiejętności (makieta 05): prostokąty w pikselach ekranu projektu 1920 × 1080",
                  "\t-- (tools/drzewko_candy_czesci.py); Heks.Lico* = lico kafla w ułamkach wysokości obrazu",
                  "\tDrzewko = {",
                  "\t\tOkno = { " + ", ".join(rid(f"DrzOkno{i}") for i in range(1, 5)) + " },",
                  f"\t\tPanel = {prost(dd['panel'])},", f"\t\tBaner = {prost(dd['baner'])},", f"\t\tMapa = {prost(dd['mapa'])},",
                  "\t\t-- Karol 16.12 (D-292, „grafiki w skill tree mają bardzo słabą rozdzielczość”): kafle 512 px zamiast 256 px",
                  "\t\t-- (assets/processed/CandyDrzewko/ostre, rejestr.json tamże); proporcje i lico bez zmian",
                  "\t\tHeks = {"]
        # 2.01.2027: numery ostrych kafli z ich rejestru — wcześniej generator cofał je do wersji 256 px z manifestu
        ostre = json.loads((ROOT / "assets/processed/CandyDrzewko/ostre/rejestr.json").read_text(encoding="utf-8"))["obrazy"]
        linie += [f'\t\t\t{k} = "rbxassetid://{ostre["DrzHeks" + k + "512"]["obraz"]}",'
                  for k in ("Bialy", "Niebieski", "Zielony", "Fioletowy", "Zloty", "Szary")]
        linie += [f"\t\t\tCzerwony = {rid('DrzHeksCzerwony')}, -- Karol 22.12 (ścieżki klas)"]  # od razu ostry, numer z manifestu
        linie += [f"\t\t\tObraz = {{ {2 * hx['obraz'][0]}, {2 * hx['obraz'][1]} }},", f"\t\t\tLicoGora = {hx['lico_gora']},",
                  f"\t\t\tLicoDol = {hx['lico_dol']},", "\t\t},",
                  f"\t\tZakladkaZolta = {rid('DrzZakladkaZolta')},", f"\t\tZakladkaNiebieska = {rid('DrzZakladkaNiebieska')},",
                  f"\t\tLicznik = {rid('DrzLicznik')},",
                  "\t\t-- groty strzałek mapy: 4 pola po 128 px (prawo, dół, lewo, góra), kolor przez ImageColor3 (tools/drzewko_sciezki_czesci.py)",
                  f"\t\tGroty = {rid('DrzGroty')},", "\t},",
                  f"\tX = {rid('CandyX')},"]
    # okna Index (makiety 08–09) i sklepu za Robuxy (11): wspólna płyta okna i części (tools/indeks_sklep_candy_czesci.py)
    oj = ROOT / "assets/processed/CandyOkna/okna.json"
    if oj.exists():
        od = json.loads(oj.read_text(encoding="utf-8"))
        ok_, ob = od["okno"], od["obrazy"]

        def prost(r):
            return "{ " + ", ".join(str(v) for v in r) + " }"

        def czesc(klucz, nazwa):
            w, h = ob[nazwa]
            return f"\t\t\t{klucz} = {{ {rid(nazwa)}, {w}, {h} }},"
        linie += ["\t-- okna Index i sklepu Robux: płyta okna w 4 kaflach i prostokąty w pikselach ekranu projektu 1920 × 1080;",
                  "\t-- części jako { obraz, szerokość, wysokość } w pikselach obrazu (do SliceCenter i proporcji)",
                  "\tOkna = {",
                  "\t\tPlyta = { " + ", ".join(rid(f"OknoPlyta{i}") for i in range(1, 5)) + " },",
                  f"\t\tPanel = {prost(ok_['panel'])},", f"\t\tBaner = {prost(ok_['baner'])},",
                  f"\t\tWnetrze = {prost(ok_['wnetrze'])},",
                  "\t\tIndeks = {"]
        linie += [czesc(k, n) for k, n in (
            ("KrainaLas", "IdxKrainaZielona"), ("KrainaBagno", "IdxKrainaTurkusowa"),
            ("KrainaDzungla", "IdxKrainaPomaranczowa"), ("KrainaPustynia", "IdxKrainaPiaskowa"))]
        linie += ["\t\t\tKrainaGory = { \"rbxassetid://92063289635592\", 602, 120 }, -- 23.12.2026: niebieska pigułka z zestawu, bez nowej grafiki"]
        linie += [czesc(k, n) for k, n in (
            ("KrainaUnique", "IdxKrainaFioletowa"), ("Pasek", "IdxPasek"),
            ("Plakietka", "IdxPlakietka"), ("Panel", "IdxPanel"), ("PanelZloty", "IdxPanelZloty"), ("Slot", "IdxSlot"),
            ("SlotPusty", "IdxSlotPusty"), ("Kafel", "IdxKafel"))]
        linie += ["\t\t\tJajko = { " + ", ".join(f"{k} = {rid('JajkoIkona' + n)}" for k, n in
                                                  (("las", "Lesne"), ("bagno", "Bagienne"), ("dzungla", "Dzungli"), ("pustynia", "Pustyni"), ("gory", "Gor"))) + " },",
                  "\t\t},", "\t\tSklep = {"]
        linie += [czesc(k, n) for k, n in (
            ("SekcjaPomaranczowa", "SklSekcjaPomaranczowa"), ("SekcjaFioletowa", "SklSekcjaFioletowa"),
            ("SekcjaNiebieska", "SklSekcjaNiebieska"), ("Pssst", "SklPssst"), ("Karta", "SklKarta"),
            ("RamkaIkony", "SklRamkaIkony"), ("Kup", "SklKup"), ("Naklejka", "SklNaklejka"), ("Robux", "SklRobux"),
            ("Licznik", "SklLicznik"), ("Diament", "SklDiament"), ("Handlarz", "SklHandlarz"))]
        linie += ["\t\t},", "\t},"]
    # kuźnia, ulepszanie ocen, koło ocen i enchanter (makiety 21–24, 30–35): części z
    # tools/kuznia_enchanter_candy_czesci.py; Kolo = promienie toru w ułamkach boku obrazu koła, BebenOkno = okno taśmy
    # w ułamkach ramy bębna, ScenaDol = kolor dołu sceny maga (przedłużenie tła pod przyciskiem ENCHANT)
    kj = ROOT / "assets/processed/CandyKuznia/kuznia.json"
    if kj.exists():
        kd = json.loads(kj.read_text(encoding="utf-8"))

        def cz(klucz, nazwa):
            w, h = kd[nazwa]
            return f"\t\t{klucz} = {{ {rid(nazwa)}, {w}, {h} }},"
        linie += ["\t-- kuźnia, ulepszanie, koło ocen i enchanter (makiety 21–24, 30–35): części { obraz, szer, wys }",
                  "\tKuznia = {"]
        linie += [cz(k, "Kuz" + k) for k in ("Wskazowka", "Panel", "Wiersz", "WierszZloty", "Tor", "Koniczyna", "Gniazdo",
                                            "Okienko", "Sylwetka", "GuzikNiebieski", "Kafel", "GuzikFioletowy", "Podest")]
        linie += [cz(k, "Enc" + k) for k in ("Scena", "Pigulka", "Karta", "Guzik", "Beben", "Moneta", "Naklejka",
                                            "Promienie")]
        linie += [f"\t\tKolo = {rid('KuzKolo')},",
                  f"\t\tKoloTor = {{ {kd['kolo']['torWew']}, {kd['kolo']['torZew']} }},",
                  "\t\tBebenOkno = { " + ", ".join(str(v) for v in kd["bebenOkno"]) + " },",
                  f"\t\tScenaDol = \"{kd['scenaKolor']['dol']}\",",
                  "\t\tRzadkosc = { " + ", ".join(f"{r.lower()} = {rid('LosRzadkosc' + r)}" for r in
                                                 ("Common", "Rare", "Epic", "Legendary", "Unique")) + " },"]
        # drugi arkusz (tools/kuznia_candy_czesci2.py): pierścienie, paski osi, pigułka podpowiedzi, fioletowa płyta
        # sceny maga, złota ramka wyboru i plakietki ocen F–SSS (referencja Pawła 9.12) zamiast rysowanych kodem
        kj2 = ROOT / "assets/processed/CandyKuznia/kuznia2.json"
        if kj2.exists():
            kd2 = json.loads(kj2.read_text(encoding="utf-8"))
            kd.update(kd2)
            linie += [cz(k, "Kuz" + k) for k in ("Pierscien", "ZlotyPierscien", "PasekZloty", "PasekPusty", "Info",
                                                "Zaznaczenie")]
            linie += [cz("Fiolet", "EncFiolet")]
            # okienka ODDS i SPELLS enchantera (makiety 30 i 31): monety tierów, gwiazdka, pasek wiersza księgi,
            # linia podziału grup, jasna karta informacji
            if "EncTier1" in kd2:
                linie += [cz(k, "Enc" + k) for k in ("Pasek", "Linia", "InfoKarta", "Gwiazdka")]
                linie += ["\t\tTier = {"] + ["\t" + cz(f"[{i}]", f"EncTier{i}") for i in (1, 2, 3)] + ["\t\t},"]
            linie += ["\t\tOcena = {"]
            linie += ["\t" + cz(o, "Ocena" + o) for o in ("F", "D", "C", "B", "A", "S", "SS", "SSS")]
            linie += ["\t\t},"]
        linie += ["\t},"]
    # małe elementy (makiety 12, 26, 27): pigułki we wszystkich kolorach (cztery z zestawu wspólnego, cztery z
    # tools/male_candy_czesci.py), dymek, strzałka, klawisz, okrągłe guziki, pierścień przytrzymania, kostka, powrót
    mj = ROOT / "assets/processed/CandyMale/male.json"
    if mj.exists():
        md = json.loads(mj.read_text(encoding="utf-8"))
        for n, ang in (("Zolta", "Yellow"), ("Niebieska", "Blue"), ("Zielona", "Green"), ("Czerwona", "Red")):
            md["CandyPill" + ang] = kit["pigulki"][ang]

        def cm(klucz, nazwa):
            w, h = md[nazwa]
            return f"\t\t{klucz} = {{ {rid(nazwa)}, {w}, {h} }},"
        linie += ["\t-- małe elementy: podpowiedzi E, mistrz gier, etykiety teleportu (makiety 27, 26, 12): { obraz, szer, wys }",
                  "\tMale = {", "\t\tPigulka = {"]
        linie += ["\t" + cm(n, "CandyPill" + ang) for n, ang in
                  (("Zolta", "Yellow"), ("Niebieska", "Blue"), ("Zielona", "Green"), ("Czerwona", "Red"))]
        linie += ["\t" + cm(n, "MalePigulka" + n) for n in ("Pomaranczowa", "Szara", "Granatowa", "Biala")]
        linie += ["\t\t},"]
        linie += [cm(k, "Male" + k) for k in ("Dymek", "StrzalkaDol", "Klawisz", "GuzikNiebieski", "GuzikZolty",
                                              "Pierscien", "Kostka", "Powrot")]
        linie += ["\t},"]
    # tablica questów (makieta 25, tools/questy_candy_czesci.py) + zakładki z drzewka jako kafle DAILY / GOALS
    qj = ROOT / "assets/processed/CandyQuesty/questy.json"
    if qj.exists():
        qd = json.loads(qj.read_text(encoding="utf-8"))
        qd["DrzZakladkaZolta"] = qd["DrzZakladkaNiebieska"] = [405, 120]

        def cq(klucz, nazwa):
            w, h = qd[nazwa]
            # Roblox zmniejsza wgrany obraz do najwyżej 1024 px na boku — ImageRect i SliceCenter liczą się
            # w pikselach zapisanego obrazu (wiersz 1200 × 217 jest w Roblox 1024 × 185)
            if max(w, h) > 1024:
                s = 1024 / max(w, h)
                w, h = round(w * s), round(h * s)
            return f"\t\t{klucz} = {{ {rid(nazwa)}, {w}, {h} }},"
        linie += ["\t-- tablica questów (makieta 25): { obraz, szer, wys }", "\tQuesty = {"]
        linie += [cq(k, "Quest" + k) for k in ("Wiersz", "Panel", "Medal", "Slonce", "Puchar", "PasekTor",
                                               "PasekZielony", "PasekZolty", "PigulkaSzara", "PigulkaNiebieska")]
        linie += [cq("ZakladkaZolta", "DrzZakladkaZolta"), cq("ZakladkaNiebieska", "DrzZakladkaNiebieska")]
        linie += ["\t},"]
    linie += ["}"]
    (ROOT / "src/shared/CandyKit.luau").write_text("\n".join(linie) + "\n", encoding="utf-8")
    print("ok src/shared/CandyKit.luau")


if __name__ == "__main__":
    luau() if sys.argv[1:2] == ["luau"] else wytnij()
