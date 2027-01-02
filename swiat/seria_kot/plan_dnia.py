#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Układa plan montażu (JSON dla montuj.py) filmu „Day N” z wieloma widzami (moduł UjeciaDzien).

    python -B swiat/seria_kot/plan_dnia.py --dzien 3 --osoby <osoby.json> --folder kot3 \
        --lektor lektor/kot3/dzien3.wav --koniec lektor/kot3/koniec3.wav --wyj <plan.json>

Chwile lądowań i podział na ujęcia są te same co w zrodla/UjeciaDzien.luau (U.lad, U.podzial, U.koniec). Każde
lądowanie gra o stopień wyżej (gama), każdy gag ma swój dźwięk. Plik wynikowy trzymamy poza repo razem z nickami.

Seria „100 miejsc” (od Day 5): `--plac 98 --glosy lektor/kot5 --kod "TEKST"` zamiast `--lektor` i `--koniec`. Film zaczyna się
na schodach pełnych śpiących kotów (scenka 5), potem zamiany (1, 2), na końcu kolega zasypia (3) i pojawia się kod do gry.
Kod to sam napis: lektor go nie mówi, więc zmiana kodu nie wymaga nowego głosu. Prawdziwego kodu nie wpisujemy do repo.
"""
import argparse
import json
import os
import wave

LAD = [1.5, 3.0, 4.5, 5.7, 6.9, 8.1, 9.3, 10.5, 11.7, 12.9]
PODZIAL, KONIEC, GRUPA = 6.3, 14.1, 4.2
LAD_11, KONIEC_11 = LAD + [14.1], 15.3  # jedenaście osób bez poprawki
# pierwsza osoba z polem `poprawka` (reklamacja z komentarza): dłuższy początek, potem kolejka
LAD_POPRAWKA, PODZIAL_POPRAWKA, KONIEC_POPRAWKA = [2.1, 3.9, 5.1, 6.3, 7.5, 8.7, 9.9, 11.1, 12.3, 13.5, 14.7], 8.1, 15.9
GAMA = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17]
E = "efekty/kot1/"
# gag → [(plik, chwila od lądowania, głośność, ton, czas)]
GAGI = {
    "oczy": [("blik", .62, -5, 0, 0), ("blik", .98, -9, 4, 0), ("blik", 1.14, -9, 4, 0)],
    "miecz": [("skrzyp", .40, -7, 2, .4), ("swist", .80, -8, -3, 0), ("chlap", 1.02, 0, -3, 0), ("bonk", 1.02, -7, 0, .4)],
    "kiwa": [("p_mew2", .60, -7, -4, 0)],
    "czapki": [("swist", .44, -9, 3, 0), ("krok", 1.00, -4, 2, 0), ("krok", 1.06, -4, 5, 0), ("krok", 1.12, -4, 8, 0)],
    "gogle": [("glup", .46, -4, 0, 0), ("szsz", .72, -8, 3, .35), ("pop", 1.02, -6, 5, 0)],
    "pies": [("wach1", .46, -3, 0, 0), ("wach2", .68, -3, 0, 0), ("wach3", .90, -3, 0, 0)],
    "krolik": [("hop", .42, -7, 4, .3), ("hop", .72, -7, 6, .3), ("hop", 1.02, -7, 8, .3)],
    "helm": [("swist", .44, -7, 0, 0), ("swist", .66, -8, 4, 0), ("p_mew2", .98, -9, 2, 0)],
    "fryzura": [("szsz", .40, -5, 0, .5), ("pop", .92, -6, 2, 0)],
    "taniec": [("swist", .44, -7, 2, 0), ("p_mew3", .90, -4, 1, 0)],
    "bluza": [("blik", .44, -6, 0, 0), ("p_mew3", .82, -4, 2, 0), ("blik", .84, -5, 7, 0), ("krok", 1.06, -8, 2, 0)],
    "kapelusz": [("swist", .42, -9, 2, 0), ("p_mew2", .62, -6, -5, 0), ("krok", 1.28, -7, 0, 0)],
    "moda": [("blik", .50, -6, 3, 0), ("swist", .86, -9, 5, 0), ("blik", 1.02, -8, 8, 0)],
    "skrzydla": [("swist", .42, -9, -2, 0), ("szsz", .50, -11, 4, .3), ("szsz", .82, -11, 6, .3), ("blik", .74, -8, 9, 0)],
    "myje": [("glup", .50, -8, 5, 0), ("glup", .80, -8, 7, 0), ("p_mew2", 1.04, -7, 3, 0)],
    "ciezka": [("skrzyp", .44, -7, -2, .5), ("glup", .96, -3, -5, 0), ("bonk", 1.0, -10, -3, .3)],
    "larry": [("skrzyp", .42, -8, -6, .5), ("stopa", .98, -3, -7, 0)],
    "drzemka": [("szsz", .40, -10, -4, .3), ("stopa", .66, -4, 0, 0), ("p_chrap", .72, -3, 0, .55)],
    "glodny": [("swist", .30, -8, -3, 0), ("glup", .64, -2, 0, 0), ("krok", .78, -4, -6, 0), ("krok", .90, -4, -4, 0), ("krok", 1.02, -4, -6, 0), ("p_mew3", 1.10, -8, 3, 0)],
}

# seria „100 miejsc”: długości scenek 5 i 3 oraz chwila upadku kolegi (U.czasy, U.Tf)
HAK, KONCOWKA, UPADEK = 3.9, 8.8, 2.95
MUZYKA = "@assets/audio/muzyka/muzyka_17_bazar_psotny.mp3"


def chrapanie(d, u, chwile, db):
    """Cały tłum chrapie razem: trzy wysokości, lekko rozsunięte."""
    for t in chwile:
        for ton, op, o in ((-5, 0, 0), (0, .05, -2), (4, .11, -4)):
            d("p_chrap", round(t + op, 3), db + o, ton, u=u)


def dlugosc(plik):
    with wave.open(os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing", plik)) as w:
        return w.getnframes() / w.getframerate()


def plac_hak(a, d, napisy, dz, tempo):
    """Scenka 5: twarze z bliska, odjazd na wszystkich. Dwie kwestie muszą się zmieścić w `HAK`, w razie czego ciut szybciej."""
    l1, l2 = dlugosc(a.glosy + "/hak1.wav"), dlugosc(a.glosy + "/hak2.wav")
    tempo = round(max(tempo, (l1 + l2) / (HAK - .12)), 3)
    spia = round(.03 + l1 / tempo + .04, 3)  # chwila „But you're all asleep”
    d(a.glosy + "/hak1.wav", 0.03, 0, u=1, grupa="lektor", tempo=tempo)
    d(a.glosy + "/hak2.wav", spia, 0, u=1, grupa="lektor", tempo=tempo)
    chrapanie(d, 1, (0.0, 1.7), -8)
    d("swist", 1.2, -12, -5, u=1)
    d("glup", spia + .05, -9, -4, u=1)
    dz.append({"plik": MUZYKA, "grupa": "muzyka", "u": 1, "t": 0.0, "od": 10.229, "czas": HAK, "wejscie": 0.01, "wyjscie": 0.05,
               "glosnosc_db": -19, "sciszaj_pod": "lektor", "o_db": 4})
    # śpią tylko koty, na które Crycket już skoczył; kto czeka, ma swój karton (Karol 2.01: „Mogą poczuć się pominięci”)
    for od, do, tekst, r, y in ((0, HAK, "%d of you are cats now 🐱" % a.plac, 80, 232), (0, 2.25, "find your name 👀", 70, 352), (2.25, HAK, "📦 = you're next", 70, 352)):
        napisy.append({"u": 1, "od": od, "do": do, "tekst": tekst, "rozmiar": r, "y": y, "tlo": True})


def plac_koniec(a, d, napisy, dz, tempo):
    """Scenka 3: „Me. And my friend.” → kolega pada, muzyka milknie → „Just me.” → kod i nazwa gry na niebie."""
    u = 4
    for plik, t in (("kon1", .08), ("kon2", 1.22), ("kon3", 1.74), ("kon5", 3.42), ("kon6", 4.4)):
        d("%s/%s.wav" % (a.glosy, plik), t, 0, u=u, grupa="lektor", tempo=tempo)
    chrapanie(d, u, (0.0, 1.7, 3.4, 5.1, 6.8), -17)
    d("blik", 1.2, -8, 3, u=u)
    d("blik", 1.74, -8, 7, u=u)
    d("p_mew2", 2.3, -9, -8, u=u)
    d("swist", UPADEK - .22, -7, -4, u=u)
    d("stopa", UPADEK, 0, -3, u=u)
    d("chlap", UPADEK, -3, -4, u=u)
    d("swist", 4.05, -12, -3, u=u)
    d("pop", 5.25, -4, 3, u=u)
    d("blik", 5.3, -6, 5, u=u)
    dz.append({"plik": MUZYKA, "grupa": "muzyka", "u": u, "t": 4.36, "od": 0.629, "czas": round(KONCOWKA - 4.36, 3), "wejscie": 0.01,
               "wyjscie": 0.12, "glosnosc_db": -10, "sciszaj_pod": "lektor", "o_db": 5})
    napisy.append({"u": u, "od": 0.1, "do": UPADEK, "tekst": "2 awake, %d asleep 😴" % a.plac, "rozmiar": 88, "y": 252, "tlo": True})
    napisy.append({"u": u, "od": UPADEK + .08, "do": 5.2, "tekst": "1 awake, %d asleep 😭" % (a.plac + 1), "rozmiar": 88, "y": 252, "tlo": True})
    napisy.append({"u": u, "od": 5.25, "do": KONCOWKA, "tekst": "CODE: " + a.kod, "rozmiar": 124, "y": 262})
    napisy.append({"u": u, "od": 5.25, "do": KONCOWKA, "tekst": "CatCraftia on Roblox 🐱", "rozmiar": 66, "y": 362})


def main():
    global LAD, PODZIAL, KONIEC, GRUPA
    ap = argparse.ArgumentParser()
    ap.add_argument("--dzien", type=int, required=True)
    ap.add_argument("--osoby", required=True)
    ap.add_argument("--folder", required=True)
    ap.add_argument("--lektor")
    ap.add_argument("--koniec")
    ap.add_argument("--plac", type=int, default=0, help="seria „100 miejsc”: ile kotów śpi na schodach (bez kartonów)")
    ap.add_argument("--glosy", help="folder z kwestiami hak1, hak2, dzien1, dzien2, kon1, kon2, kon3, kon5, kon6 (.wav)")
    ap.add_argument("--kod", default="", help="kod z tego filmu (tylko napis)")
    ap.add_argument("--tempo", type=float, default=1.13)
    ap.add_argument("--tempo-konca", type=float, default=1.08)
    ap.add_argument("--start", default="you asked in the comments 💬")
    ap.add_argument("--y", type=int, default=424, help="linia pisma napisów pod tytułem")
    ap.add_argument("--wszyscy", type=int, default=0, help="ile kotów jest na wspólnym zdjęciu, gdy stoją na nim też poprzednie dni")
    ap.add_argument("--wyj", required=True)
    a = ap.parse_args()
    osoby = json.load(open(a.osoby, encoding="utf-8"))
    n = len(osoby)
    poprawka = bool((osoby[0].get("kot") or {}).get("poprawka"))
    if poprawka:
        LAD, PODZIAL, KONIEC = LAD_POPRAWKA, PODZIAL_POPRAWKA, KONIEC_POPRAWKA
    elif n == len(LAD_11):
        LAD, KONIEC = LAD_11, KONIEC_11
    P = 1 if a.plac else 0  # przed zamianami stoi scenka ze schodami
    if a.wszyscy:
        GRUPA = 6.0  # U.czasy[3] przy U.tlum
    ile = n - 1 if poprawka else n  # tylu nowych osób pokazuje licznik

    def chwila(t):
        return (1 + P, round(t, 3)) if t < PODZIAL else (2 + P, round(t - PODZIAL, 3))

    napisy, dz = [], []

    def nap(od, do, tekst, r=62, **pole):
        # napis przez granicę ujęć 1 i 2 = dwa wpisy
        for u, p, k in ((1, 0, PODZIAL), (2, PODZIAL, KONIEC)):
            x, y = max(od, p), min(do, k)
            if y - x > 0.02:
                napisy.append({"u": u + P, "od": round(x - p, 3), "do": round(y - p, 3), "tekst": tekst, "rozmiar": r, **{"y": a.y, **pole}})

    def d(plik, t, db, ton=0, czas=0, u=None, **k):
        if plik == "bonk":
            plik, k["wyrownaj"] = "efekty/s1e3/bonk.mp3", "szczyt"
        elif "/" not in plik:
            plik = E + plik + ".wav"
        uj, tt = (u, t) if u else chwila(t)
        w = {"plik": plik, "u": uj, "t": tt, "glosnosc_db": db, **k}
        if ton:
            w["ton"] = ton
        if czas:
            w["czas"], w["wyjscie"] = czas, min(.15, czas / 3)
        dz.append(w)

    if a.plac:
        d(a.glosy + "/dzien1.wav", 0.04, 0, u=2, grupa="lektor", tempo=a.tempo)
        d(a.glosy + "/dzien2.wav", 0.2, 0, u=3, grupa="lektor", tempo=a.tempo)
        plac_hak(a, d, napisy, dz, a.tempo)
        cz = KONIEC + UPADEK  # muzyka urywa się, gdy kolega pada
    else:
        d(a.lektor, 0.04, 0, u=1, grupa="lektor", tempo=a.tempo)
        d(a.koniec, 0.12, 0, u=3, grupa="lektor", tempo=a.tempo_konca)
        cz = KONIEC + GRUPA
    dz.append({"plik": MUZYKA, "grupa": "muzyka", "u": 1 + P, "t": 0.0, "od": 0.629,
               "czas": cz, "wejscie": 0.01, "wyjscie": 0.12, "glosnosc_db": -10, "sciszaj_pod": "lektor", "o_db": 5})
    nap(0.1, LAD[0] - 0.06, a.start, y=424)
    d("swist", 0.05, -16, 4)
    if poprawka:
        d("p_mew2", 0.98, -7, -7)  # smutne miauknięcie
        d("swist", LAD[0] - 0.55, -7, -5)
    else:
        d("hop", LAD[0] - 0.6, -8, 0, .35)
    krotki = "Day %d of turning you into a cat 🐱" % a.dzien
    nap(LAD[0] - 0.06, KONIEC, krotki, 56, y=236)
    if a.plac:
        nap(0, LAD[0] - 0.06, "Day %d of turning you\ninto a cat 🐱" % a.dzien, 76, y=236)
    else:
        napisy.append({"u": 3, "od": 0, "do": GRUPA, "tekst": krotki, "rozmiar": 56, "y": 236})
    for i, o in enumerate(osoby):
        t, ton = LAD[i], GAMA[i]
        d("oblok", t - 0.1, -7)
        d("boing", t, -7, ton)
        d("pop", t + 0.05, -5, ton)
        d("efekty/s1e3/p_pik.wav", t, -6, ton)
        d("hop", t + 0.12, -13, ton, .3)
        for p, dt, db, to, c in GAGI.get((o.get("kot") or {}).get("gag"), GAGI["kiwa"]):
            d(p, t + dt, db - 2, to, c)
        if poprawka and i == 0:
            nap(t + 0.05, LAD[1] - 0.25, "FIXED ✅", 104, y=410)
            continue
        nr, ost = i + 1 - (n - ile), i + 1 == n
        nap(t, (LAD[i + 1] if not ost else KONIEC) - 0.04, "%d / %d" % (nr, ile) + (" 😼" if ost else ""), 92, x=272 if ost else 190, y=400)
    d("chlap", LAD[n - 1] + 0.72, -8, 3)
    if a.plac:
        plac_koniec(a, d, napisy, dz, a.tempo)
    else:
        # zdjęcie klasowe: skoki na każde uderzenie
        for k in range(round(GRUPA / 0.6)):
            d("stopa", round(0.6 * k + 0.02, 3), -9, 0, .4, u=3)
        d("p_mew2", 0.62, -9, 2, u=3)
        d("p_mew3", 1.22, -8, 4, u=3)
        d("p_mew2", 1.84, -10, -2, u=3)
        d("skrzyp", GRUPA - 1.2, -9, 2, .35, u=3)
        d("swist", GRUPA - 0.9, -8, -4, u=3)
        d("bonk", GRUPA - 0.34, -9, -2, .3, u=3)
        napisy.append({"u": 3, "od": 0.1, "do": GRUPA, "tekst": ("%d cats! comment your username 👇" % a.wszyscy) if a.wszyscy else "comment your username 👇",
                       "rozmiar": 62 if a.wszyscy else 66, "y": 338})
    zamiany = [{"n": 1, "czas": PODZIAL}, {"n": 2, "czas": round(KONIEC - PODZIAL, 3)}]
    if a.plac:
        cz = HAK + KONIEC + KONCOWKA
        plan = {"tytul": [], "folder": a.folder, "tytul_do": 0,
                "ujecia": [{"n": 5, "czas": HAK}, *zamiany, {"n": 3, "czas": KONCOWKA}], "napisy": napisy,
                "okladka": {"n": 3, "t": KONCOWKA - .5, "tekst": ["Day %d: are you next? 📦" % a.dzien], "rozmiar": 92, "y": 378},
                "glosnosc_lufs": -14, "dzwieki": dz}
    else:
        plan = {"tytul": ["Day %d of turning you" % a.dzien, "into a cat 🐱"], "folder": a.folder, "tytul_do": round(LAD[0] - 0.06, 3),
                "ujecia": [*zamiany, {"n": 3, "czas": GRUPA}],
                "napisy": napisy, "okladka": {"n": 4, "t": 1.05, "tekst": ["Day %d" % a.dzien, "%d of you → cats 🐱" % (a.wszyscy or ile)], "rozmiar": 120, "y": 345},
                "glosnosc_lufs": -14, "dzwieki": dz}
    json.dump(plan, open(a.wyj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("plan: %d osób, %d napisów, %d dźwięków, %.1f s" % (n, len(napisy), len(dz), cz))


if __name__ == "__main__":
    main()
