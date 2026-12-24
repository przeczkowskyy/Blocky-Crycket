"""Chwile wszystkich zdarzeń, które potrzebują dźwięku: czyta oś czasu z zrodla/Atak/Czas.luau i pisze zdarzenia.json.

python -B swiat/pojedynek_fala/zdarzenia.py      (po każdej zmianie Czas.luau albo Starcie.ZRYWY)
"""
import json
import os
import re

TU = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(TU, "zrodla", "Atak", "Czas.luau"), encoding="utf-8").read()
wsp, reszta = t.split("if gol then")
gole, obrona = reszta.split("\nelse")


def czasy(kawalek):
    w = {n: float(x) for n, x in re.findall(r"\b([A-Z][A-Z0-9]*) = ([0-9.]+)", kawalek)}
    for lewa, prawa in re.findall(r"((?:Z\.\w+, )+Z\.\w+) = ([0-9., ]+)", kawalek):
        w.update(zip(re.findall(r"Z\.(\w+)", lewa), map(float, prawa.strip().split(","))))
    return w


G, O = {**czasy(wsp), **czasy(gole)}, {**czasy(wsp), **czasy(obrona)}
Z = [G["BOJ"] + x for x in (0.55, 1.52, 2.45)]  # Starcie.ZRYWY


def wspolne(gol):
    C = G if gol else O
    k = lambda n, i: C[n] + i
    return [
        ("duchy_kraza", 0.00, 2.4, "dziewięć ognistych duchów krąży wokół strzelca, łapa pod piłką się żarzy"),
        ("nazwa_strzelca_start", k("NS", 0.25), C["NSK"] - C["NS"] - 0.25,
         "pas NINE LIVES czytelny (wjeżdża od %.2f, zjeżdża od %.2f, znika przy %.2f)" % (C["NS"], C["NSK"], C["NSK"] + 0.26)),
        ("nazwa_bramkarza_start", k("NB", 0.25), C["NBK"] - C["NB"] - 0.25,
         "pas TIDAL CLAW czytelny (wjeżdża od %.2f, zjeżdża od %.2f, znika przy %.2f)" % (C["NB"], C["NBK"], C["NBK"] + 0.26)),
        ("duchy_wpadaja", 1.40, 1.50, "duchy ruszają co 0,08 s od 1.40 i wpadają w piłkę co 0,08 s od 2.26 do 2.90: dziewięć krótkich świstów, każdy wyżej"),
        ("klasniecie", C["KL"], 0, "bramkarz uderza mokrymi rękawicami i wyciąga je do księżyca"),
        ("ksiezyc", C["MOON"], 0.70, "księżyc robi się turkusowy, po posadzce biegną kręgi wody"),
        ("krople_w_gore", k("MOON", 0.10), 1.9, "krople odrywają się od dachu i płyną w górę"),
        ("fala_rosnie", C["FALA"], C["USZY"] + 0.07 - C["FALA"], "za bramką rośnie olbrzymia fala, zwija się, piana otwiera się w kocią łapę"),
        ("kopniecie", C["U1"], 0, "strzał: piłka rusza jak kometa, za nią dziewięć ognistych ogonów"),
        ("lot_komety", C["U1"], C["KON"] - C["U1"], "kometa leci przez boisko, duchy biegną obok"),
        ("uszy_w_dol", C["USZY"], 0.25, "duchy widzą wodę i kładą uszy, przestraszone miauknięcie"),
        ("fala_uderza", C["WSTAJE"], C["KON"] - C["WSTAJE"], "bramkarz macha rękawicami w dół, łapa z wody spada przed bramkę"),
        ("uderzenie_w_lape", C["KON"], 0, "kometa wbija się w poduszkę łapy: ogień w lewo, krople w prawo"),
        ("para", C["KON"], 1.1, "z miejsca zderzenia bucha biała para, syk"),
        ("napor", C["KON"], C["ZD"] - C["KON"], "ogień i woda się siłują"),
        ("plansza_strzelca", C["S1"], 0.32, "z lewej wjeżdża czerwona plansza strzelca"),
        ("znaki_strzelca", k("S1", 0.50), 0.4, "cztery znaki wbijają się co 0,1 s"),
        ("nazwa_strzelca", k("S1", 0.92), 0.26, "wjeżdża nazwa NINE LIVES"),
        ("plansza_bramkarza", C["S2"], C["ZD"] - C["S2"], "z prawej wjeżdża morska plansza bramkarza"),
        ("zderzenie_plansz", C["ZD"], 0, "plansze zderzają się na środku"),
        ("znaki_bramkarza", k("S2", 0.52), 0.4, "cztery znaki wbijają się co 0,1 s"),
        ("nazwa_bramkarza", k("S2", 0.90), 0.26, "wjeżdża nazwa TIDAL CLAW"),
        ("ogien_kontra_woda", C["WALKA"], 0, "płonąca łapa i łapa z wody zderzają się na krawędzi, bucha para"),
        ("liczba_ataku", C["LICZ"], 0, "wbija się 97.6K"),
        ("liczba_obrony", k("LICZ", 0.15), 0, "wbija się 99.1K"),
        ("liczby_maleja", C["BOJ"], 2.62, "obie liczby spadają, krawędź jeździ w obie strony, syk pary"),
        ("zryw_1", Z[0], 0, "mocne pchnięcie: spada siła %s" % ("ataku" if gol else "obrony")),
        ("zryw_2", Z[1], 0, "odpowiedź: spada siła %s" % ("obrony" if gol else "ataku")),
        ("zryw_3", Z[2], 0, "ostatni zryw: siła %s leci do zera" % ("obrony" if gol else "ataku")),
        ("zero", k("BOJ", 2.62), 0.38, "0 po stronie %s mruga, narasta światło" % ("bramkarza" if gol else "strzelca")),
        ("plansza_peka", C["PEK"], 0, "plansza %s rozpada się na kawałki razem z zerem" % ("bramkarza" if gol else "strzelca")),
        ("plansza_wraca", k("PEK", 0.10), 0.46, "plansza %s zsuwa się na swoją stronę" % ("strzelca" if gol else "bramkarza")),
    ]


def wynik(gol):
    C = G if gol else O
    if gol:
        return [
            ("fala_wrze", C["PEK"], C["KR"] - C["PEK"], "płonąca łapa świeci przez wodę, fala wrze i bulgocze"),
            ("fala_peka", C["KR"], 0, "fala rozrywa się na grube krople i białą parę"),
            ("bramkarz_leci", C["KR"], 0.6, "bramkarz odrzucony, siada na posadzce przy 11.55"),
            ("krople_spadaja", C["KR"] + 0.65, 1.3, "grube krople plaskają o dach"),
            ("gol", C["U2"], 0, "kometa wypycha siatkę: wybuch ognia"),
            ("napis", C["NAPIS"], 0, "wbija się GOAL!"),
            ("odcisk", C["PIEC"], 0, "nad bramką zapala się ognisty odcisk łapy"),
            ("wiadro", C["WIADRO"], 0, "ostatnia porcja wody spada na głowę bramkarza (kropla leci od %.2f)" % (C["WIADRO"] - 0.42)),
            ("kapie", C["WIADRO"] + 0.30, 0.6, "bramkarz siedzi w kałuży, woda kapie, krzywe gogle"),
            ("otrzasa_sie", C["OTRZ"], 0.95, "bramkarz otrzepuje się jak kot, krople lecą na boki"),
            ("duchy_wracaja", 13.20, 1.85, "dziewięć żyć wylatuje z odcisku co 0,075 s i wraca do strzelca (dolatują od 14.45 do 15.05)"),
            ("piesc", 13.56, 0, "strzelec unosi pięść (trzyma ją do 13.97)"),
            ("odcisk_gasnie", C["ZNIKA"], 0.70, "odcisk gaśnie"),
            ("ksiezyc_wraca", 14.20, 1.0, "księżyc znów jest kremowy, woda spływa z dachu"),
            ("mala_fala", 13.85, C["WRACA"] - 13.85, "mała fala wynosi piłkę z bramki i niesie ją pod nogi strzelca"),
            ("pilka_wraca", C["WRACA"], 0.6, "piłka zeskakuje z fali i odbija się przy strzelcu"),
        ]
    return [
        ("zgniecenie", C["SM"], 0, "łapa z wody zamyka się na komecie i gasi ją: syk"),
        ("para_2", C["SM"], 1.2, "kłęby pary po zgaszonej komecie"),
        ("duchy_mokre", 11.10, 2.3, "dziewięć mokrych szarych duchów wyskakuje z pary (co 0,05 s) i odpływa z obrażonymi minami"),
        ("fala_opada", 11.15, 0.50, "wielka fala zapada się i rozlewa po dachu"),
        ("wybicie", 11.30, 0, "bramkarz wskakuje bokiem na małą falę i sunie na niej do 12.50"),
        ("zlapana", C["LAP"], 0, "piłka w rękawicach: turkusowy błysk"),
        ("napis", C["NAPIS"], 0, "wbija się SAVED!"),
        ("ladowanie", 12.50, 0, "fala pod bramkarzem opada, hamuje stopami w wodzie i staje"),
        ("deszcz_kropel", C["SM"] + 0.35, 2.2, "krople padają jak perły"),
        ("radosc", 13.02, 0.44, "bramkarz skacze z piłką nad głową"),
        ("glowa_strzelca", 13.00, 0.65, "strzelec kręci głową, od 13.48 mokre duchy wracają do niego"),
        ("ksiezyc_wraca", 14.20, 1.0, "księżyc znów jest kremowy, woda spływa z dachu"),
        ("wyrzut", C["RZUT"], 0, "bramkarz odrzuca piłkę strzelcowi"),
        ("duchy_zapalaja", 14.98, 0.6, "duchy jeden po drugim (co 0,075 s) znów stają w ogniu"),
        ("pilka_wraca", C["WRACA"], 0.6, "piłka odbija się przy strzelcu"),
    ]


def main():
    w = {"opis": "Pojedynek 2 (NINE LIVES kontra TIDAL CLAW): sekundy od początku pętli; trwa = 0 to pojedyncze uderzenie. Plik powstaje z zdarzenia.py.", "dlugosc": G["D"]}
    for nazwa, gol in (("OBRONA", False), ("GOL", True)):
        z = sorted(wspolne(gol) + wynik(gol), key=lambda x: x[1])
        w[nazwa] = [dict(id=a, t=round(b, 2), trwa=round(c, 2), opis=d) for a, b, c, d in z]
    with open(os.path.join(TU, "zdarzenia.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(' "%s": %s' % (k, json.dumps(v, ensure_ascii=False) if not isinstance(v, list) else "[\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in v) + "\n ]") for k, v in w.items()) + "\n}\n")
    print({k: len(v) for k, v in w.items() if isinstance(v, list)})


if __name__ == "__main__":
    main()
