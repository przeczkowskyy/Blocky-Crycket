"""Chwile wszystkich zdarzeń, które potrzebują dźwięku: czyta oś czasu z zrodla/Atak/Czas.luau i pisze zdarzenia.json.

python -B swiat/pojedynek_bramkarz/zdarzenia.py      (po każdej zmianie Czas.luau albo Starcie.ZRYWY)
"""
import json
import os
import re

TU = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(TU, "zrodla", "Atak", "Czas.luau"), encoding="utf-8").read()
C = {}
for n, w in re.findall(r"\b([A-Z][A-Z0-9]*) = ([0-9.]+)", t):
    C[n] = float(w)
for lewa, prawa in re.findall(r"((?:Z\.\w+, )+Z\.\w+) = ([0-9., ]+)", t):
    C.update(zip(re.findall(r"Z\.(\w+)", lewa), map(float, prawa.split(","))))
Z = [C["BOJ"] + x for x in (0.55, 1.52, 2.45)]  # Starcie.ZRYWY


def wspolne(gol):
    k = lambda n, i: C[n] + i
    return [
        ("kropla", 1.00, 0, "kropla tuszu spada na piłkę"),
        ("nazwa_strzelca_start", k("NS", 0.25), C["NSK"] - C["NS"] - 0.25,
         "pas INKBORN DRAGON czytelny (wjeżdża od %.2f, zjeżdża od %.2f, znika przy %.2f)" % (C["NS"], C["NSK"], C["NSK"] + 0.26)),
        ("nazwa_bramkarza_start", k("NB", 0.25), C["NBK"] - C["NB"] - 0.25,
         "pas LUCKY FORTRESS czytelny (wjeżdża od %.2f, zjeżdża od %.2f, znika przy %.2f)" % (C["NB"], C["NBK"], C["NBK"] + 0.26)),
        ("papier", 1.08, 1.5, "świat zamienia się w papier, tusz rozlewa się po posadzce"),
        ("tusz_zbiera", 1.32, 1.7, "wstęgi tuszu owijają nogę i wpadają w piłkę"),
        ("klasniecie", C["KL"], 0, "bramkarz klaszcze wielkimi rękawicami: złoty krąg i monety"),
        ("monety_kraza", C["KL"], 1.9, "monety i złote wstęgi krążą wokół bramkarza"),
        ("posag", C["POSAG"], 1.25, "za bramką wyrasta olbrzymi posąg kota szczęścia"),
        ("kopniecie", C["U1"], 0, "strzał: piłka rusza jak pociągnięcie pędzla"),
        ("smok_ozywa", k("U1", 0.45), 0.9, "pociągnięcie pędzla zamienia się w smoka, ryk"),
        ("kiwanie", 3.15, 1.2, "posąg macha łapą (dwa razy co 0,6 s), lekki dzwonek"),
        ("lapa_wyrasta", C["WSTAJE"], 0.36, "z posadzki wyskakuje złota łapa-ściana"),
        ("uderzenie_w_lape", C["KON"], 0, "smok wbija piłkę w łapę: tusz i złote iskry"),
        ("napor", C["KON"], C["ZD"] - C["KON"], "smok i łapa się siłują"),
        ("plansza_strzelca", C["S1"], 0.32, "z lewej wjeżdża czarna plansza strzelca"),
        ("znaki_strzelca", k("S1", 0.50), 0.4, "cztery znaki wbijają się co 0,1 s"),
        ("nazwa_strzelca", k("S1", 0.92), 0.26, "wjeżdża nazwa INKBORN DRAGON"),
        ("plansza_bramkarza", C["S2"], C["ZD"] - C["S2"], "z prawej wjeżdża zielona plansza bramkarza"),
        ("zderzenie_plansz", C["ZD"], 0, "plansze zderzają się na środku"),
        ("znaki_bramkarza", k("S2", 0.52), 0.4, "cztery znaki wbijają się co 0,1 s"),
        ("nazwa_bramkarza", k("S2", 0.90), 0.26, "wjeżdża nazwa LUCKY FORTRESS"),
        ("smok_kontra_lapa", C["WALKA"], 0, "głowa smoka i złota łapa zderzają się na krawędzi"),
        ("liczba_ataku", C["LICZ"], 0, "wbija się 98.4K"),
        ("liczba_obrony", k("LICZ", 0.15), 0, "wbija się 96.1K"),
        ("liczby_maleja", C["BOJ"], 2.62, "obie liczby spadają, krawędź jeździ w obie strony, iskry"),
        ("zryw_1", Z[0], 0, "mocne pchnięcie: spada siła %s" % ("ataku" if gol else "obrony")),
        ("zryw_2", Z[1], 0, "odpowiedź: spada siła %s" % ("obrony" if gol else "ataku")),
        ("zryw_3", Z[2], 0, "ostatni zryw: siła %s leci do zera" % ("obrony" if gol else "ataku")),
        ("zero", k("BOJ", 2.62), 0.38, "0 po stronie %s mruga, narasta światło" % ("bramkarza" if gol else "strzelca")),
        ("plansza_peka", C["PEK"], 0, "plansza %s rozpada się na kawałki razem z zerem" % ("bramkarza" if gol else "strzelca")),
        ("plansza_wraca", k("PEK", 0.10), 0.46, "plansza %s zsuwa się na swoją stronę" % ("strzelca" if gol else "bramkarza")),
    ]


def wynik(gol):
    if gol:
        return [
            ("pekniecia", C["PEK"], C["KR"] - C["PEK"], "czarne pęknięcia biegną po złotej łapie"),
            ("lapa_peka", C["KR"], 0, "łapa rozpada się na złote odłamki, monety lecą na boki"),
            ("bramkarz_leci", C["KR"], 0.6, "bramkarz odrzucony, siada na posadzce przy 11.55"),
            ("odlamki_spadaja", C["KR"] + 0.7, 1.2, "odłamki i monety stukają o posadzkę"),
            ("gol", C["U2"], 0, "smok i piłka wpadają w siatkę: wielki rozbryzg tuszu"),
            ("napis", C["NAPIS"], 0, "wbija się GOAL!"),
            ("kolory", C["U2"] + 0.12, 1.6, "wracają kolory świata"),
            ("pieczec", C["PIEC"], 0, "czerwona pieczęć przybija gola"),
            ("posag_znika", 11.80, 1.05, "zaskoczony posąg opada za dach"),
            ("strzepniecie", C["STRZ"], 0, "strzelec strzepuje tusz z łapy"),
            ("rekawica", 13.58, 0, "bramkarz wali rękawicą w posadzkę ze złości"),
            ("pieczec_schnie", C["ZNIKA"], 0.62, "pieczęć schnie i znika"),
            ("pilka_tonie", 14.07, 0.6, "piłka tonie w kałuży tuszu"),
            ("pilka_wraca", 15.00, 0.6, "piłka wyskakuje z kałuży przy strzelcu"),
        ]
    return [
        ("zgniecenie", C["SM"], 0, "łapa zgniata smoka: rozbryzg tuszu"),
        ("kolory", C["SM"], 1.8, "wracają kolory świata"),
        ("deszcz_monet", C["SM"] + 0.05, 2.6, "monety padają nad bramką i odbijają się od posadzki (pierwsze przy 12.0)"),
        ("wybicie", 11.30, 0, "bramkarz wybija się do parady"),
        ("lapa_znika", C["SM"] + 0.24, 0.38, "łapa chowa się w posadzce"),
        ("zlapana", C["LAP"], 0, "piłka w rękawicach: złoty błysk"),
        ("napis", C["NAPIS"], 0, "wbija się SAVED!"),
        ("ladowanie", 12.12, 0, "bramkarz ląduje na boku"),
        ("radosc", 13.02, 0.44, "bramkarz skacze z piłką nad głową"),
        ("posag_znika", 13.75, 1.35, "zadowolony posąg opada za dach"),
        ("wyrzut", C["RZUT"], 0, "bramkarz odrzuca piłkę strzelcowi"),
        ("pilka_wraca", C["WRACA"], 0.6, "piłka odbija się przy strzelcu"),
    ]


def main():
    w = {"opis": "Pojedynek: sekundy od początku pętli; trwa = 0 to pojedyncze uderzenie. Plik powstaje z zdarzenia.py.", "dlugosc": C["D"]}
    for nazwa, gol in (("OBRONA", False), ("GOL", True)):
        z = sorted(wspolne(gol) + wynik(gol), key=lambda x: x[1])
        w[nazwa] = [dict(id=a, t=round(b, 2), trwa=round(c, 2), opis=d) for a, b, c, d in z]
    with open(os.path.join(TU, "zdarzenia.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(' "%s": %s' % (k, json.dumps(v, ensure_ascii=False) if not isinstance(v, list) else "[\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in v) + "\n ]") for k, v in w.items()) + "\n}\n")
    print({k: len(v) for k, v in w.items() if isinstance(v, list)})


if __name__ == "__main__":
    main()
