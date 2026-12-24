"""Chwile wszystkich zdarzeń, które potrzebują dźwięku: czyta oś czasu z zrodla/Atak/Czas.luau i pisze zdarzenia.json.

python -B swiat/pojedynek_klebek/zdarzenia.py      (po każdej zmianie Czas.luau albo Starcie.ZRYWY)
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
        ("nitka", 0.60, 0.20, "strzelec łapie luźną nitkę przy szaliku, nitka zapala się"),
        ("pociagniecie_1", 0.80, 0.20, "pierwsze pociągnięcie nitki"),
        ("pociagniecie_2", 1.12, 0.18, "drugie, mocniejsze pociągnięcie"),
        ("strzepniecie", 1.33, 0.17, "nitka wystrzela w górę i leci pętlą do piłki"),
        ("galaktyka", 1.65, 1.10, "pod piłką rośnie wirująca galaktyka"),
        ("nazwa_strzelca_start", k("NS", 0.25), C["NSK"] - C["NS"] - 0.25,
         "pas GALAXY YARN czytelny (wjeżdża od %.2f, zjeżdża od %.2f, znika przy %.2f)" % (C["NS"], C["NSK"], C["NSK"] + 0.26)),
        ("nawija", 1.84, 0.88, "nitka owija piłkę coraz szybciej, najszybciej przy 2.55"),
        ("klebek", C["NAWIN"], 0, "kłębek gotowy, błysk"),
        ("nazwa_bramkarza_start", k("NB", 0.25), C["NBK"] - C["NB"] - 0.25,
         "pas CARDBOARD TITAN czytelny (wjeżdża od %.2f, zjeżdża od %.2f, znika przy %.2f)" % (C["NB"], C["NBK"], C["NBK"] + 0.26)),
        ("klasniecie", C["KL"], 0, "bramkarz klaszcze rękawicami i wyrzuca je w górę"),
        ("karton_leci", C["KL"], 1.50, "z obu stron nadlatują arkusze tektury, szum i trzask zagięć"),
        ("biodra", 2.98, 0, "ciężkie pudło bioder siada na miejsce"), ("tulow", 3.20, 0, "ciężkie pudło tułowia"),
        ("bark_1", 3.36, 0, "bark"), ("bark_2", 3.44, 0, "bark"), ("ramie_1", 3.52, 0, "ramię"), ("ramie_2", 3.58, 0, "ramię"),
        ("przedramie_1", 3.66, 0, "przedramię"), ("przedramie_2", 3.72, 0, "przedramię"), ("dlon_1", 3.80, 0.35, "dłoń, po niej pyknięcia palców"), ("dlon_2", 3.86, 0.35, "dłoń, po niej pyknięcia palców"),
        ("glowa", 4.02, 0, "najcięższe pudło: głowa"), ("ucho_1", 4.10, 0, "ucho"), ("ucho_2", 4.16, 0, "ucho"),
        ("tasma_1", 3.40, 0.14, "taśma na szwie"), ("tasma_2", 3.60, 0.14, "taśma na szwie"), ("tasma_3", 4.10, 0.14, "taśma na szwie"),
        ("kopniecie", C["U1"], 0, "strzał: kłębek rusza, za nim trzy warkocze nitek"),
        ("lot_klebka", C["U1"], C["KON"] - C["U1"], "kłębek leci przez boisko i rozwija nitki"),
        ("oczy", C["OCZY"], 0.40, "zapalają się miętowe oczy, marker rysuje uśmiech do 4.52"),
        ("tytan_rusza", C["WSTAJE"], C["KON"] - C["WSTAJE"], "tytan sięga łapami do piłki"),
        ("uderzenie_w_lape", C["KON"], 0, "kłębek wbija się między łapy tytana"),
        ("zwoje", 4.97, 0.56, "nitki owijają nadgarstki tytana: świst dwa razy po ok. 4 obroty"),
        ("napor", C["KON"], C["ZD"] - C["KON"], "nitki owijają łapy, tektura trzeszczy"),
        ("plansza_strzelca", C["S1"], 0.32, "z lewej wjeżdża plansza strzelca"),
        ("znaki_strzelca", k("S1", 0.50), 0.4, "cztery znaki wbijają się co 0,1 s"),
        ("nazwa_strzelca", k("S1", 0.92), 0.26, "wjeżdża nazwa GALAXY YARN"),
        ("plansza_bramkarza", C["S2"], C["ZD"] - C["S2"], "z prawej wjeżdża plansza bramkarza"),
        ("zderzenie_plansz", C["ZD"], 0, "plansze zderzają się na środku"),
        ("znaki_bramkarza", k("S2", 0.52), 0.4, "cztery znaki wbijają się co 0,1 s"),
        ("nazwa_bramkarza", k("S2", 0.90), 0.26, "wjeżdża nazwa CARDBOARD TITAN"),
        ("wloczka_kontra_karton", C["WALKA"], 0, "łapa z włóczki i łapa z kartonu zderzają się na krawędzi"),
        ("liczba_ataku", C["LICZ"], 0, "wbija się 99.4K"),
        ("liczba_obrony", k("LICZ", 0.15), 0, "wbija się 98.7K"),
        ("liczby_maleja", C["BOJ"], 2.62, "obie liczby spadają, krawędź jeździ w obie strony"),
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
            ("nitki_obiegaja", C["PEK"], 0.49, "nitki obiegają tułów tytana"),
            ("zacisk", 10.66, 0.22, "nitki zaciskają się na tytanie jak sznurek na paczce"),
            ("zdziwienie", 10.50, 0.16, "tytan robi zdziwioną minę"),
            ("rozpad", C["KR"], 0, "tytan rozpada się na pudła"),
            ("bramkarz_siada", 11.66, 0, "bramkarz siada na posadzce"),
            ("pudla_spadaja", 11.80, 0.66, "pudła uderzają o dach, najcięższe 11.80, 12.05 i 12.22, lżejsze odbicia do 13.3"),
            ("sznur_na_bramkarzu", 11.85, 0.35, "sznur zaciska się na bramkarzu"),
            ("gol", C["U2"], 0, "kłębek wypycha siatkę"),
            ("napis", C["NAPIS"], 0, "wbija się GOAL!"),
            ("pudlo_na_glowe", C["PUDLO"], 0, "ostatnie pudło spada bramkarzowi na głowę"),
            ("wyglada", 13.14, 0.18, "bramkarz wygląda spod pudła"),
            ("otrzasa_sie", C["OTRZ"], 0.24, "bramkarz otrząsa się"),
            ("zrzuca_pudlo", 13.99, 0, "pudło spada z głowy, ląduje przy 14.80"),
            ("pudla_odlatuja", 14.30, 1.40, "pudła składają się na płask i odlatują"),
            ("podskok_1", 11.65, 0.42, "strzelec skacze z radości"),
            ("podskok_2", 12.08, 0.42, "strzelec skacze drugi raz"),
            ("lasso", 13.05, 0.69, "zamach nad głową i rzut nitką od 13.28"),
            ("lasso_lapie", 13.74, 0, "nitka łapie piłkę"),
            ("szarpniecie", 14.10, 0, "strzelec szarpie nitkę"),
            ("odskok_strzelca", 14.34, 0.52, "strzelec odskakuje na swoje miejsce"),
            ("pilka_wraca", C["WRACA"], 0.6, "piłka znów u strzelca"),
        ]
    return [
        ("zamkniecie", C["SM"], 0, "tytan zamyka kłębek w łapach i składa się w pudło"),
        ("pudlo_uderza", 11.33, 0, "wielkie pudło uderza o dach"),
        ("wieko", C["WIEKO"], 0, "klapy wielkiego pudła zatrzaskują się"),
        ("wyskok_pilki", 11.46, 0, "piłka wyskakuje klapą"),
        ("bramkarz_siada", 11.63, 0, "bramkarz siada na wieku"),
        ("tasma_na_wieku", 11.72, 0.10, "taśma na wieku, druga przy 11.82"),
        ("zlapana", C["LAP"], 0, "piłka wyskakuje górą prosto w rękawice"),
        ("napis", C["NAPIS"], 0, "wbija się SAVED!"),
        ("wyrzut", C["RZUT"], 0, "bramkarz odrzuca piłkę strzelcowi"),
        ("glowa_strzelca", 13.30, 0.70, "strzelec kręci głową"),
        ("odskok_strzelca", 14.60, 0.58, "strzelec odskakuje na swoje miejsce"),
        ("nitka_wraca", 14.50, 1.12, "nitka pełznie po posadzce do szalika"),
        ("radosc", 13.06, 0.2, "bramkarz unosi piłkę nad głowę"),
        ("rozklad", C["ROZKLAD"], 0.27, "pudło się rozkłada"),
        ("sciany_klapia", 14.82, 0, "ściany pudła klapią o posadzkę"),
        ("ladowanie", 14.98, 0, "bramkarz ląduje na linii"),
        ("arkusze_odlatuja", 14.90, 0.80, "arkusze odlatują z wiatrem"),
        ("pilka_wraca", C["WRACA"], 0.6, "piłka odbija się przy strzelcu"),
    ]


def main():
    w = {"opis": "Pojedynek 3 (GALAXY YARN kontra CARDBOARD TITAN): sekundy od początku pętli; trwa = 0 to pojedyncze uderzenie. Plik powstaje z zdarzenia.py.", "dlugosc": G["D"]}
    for nazwa, gol in (("OBRONA", False), ("GOL", True)):
        z = sorted(wspolne(gol) + wynik(gol), key=lambda x: x[1])
        w[nazwa] = [dict(id=a, t=round(b, 2), trwa=round(c, 2), opis=d) for a, b, c, d in z]
    with open(os.path.join(TU, "zdarzenia.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(' "%s": %s' % (k, json.dumps(v, ensure_ascii=False) if not isinstance(v, list) else "[\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in v) + "\n ]") for k, v in w.items()) + "\n}\n")
    print({k: len(v) for k, v in w.items() if isinstance(v, list)})


if __name__ == "__main__":
    main()
