# -*- coding: utf-8 -*-
"""Nowe produkty sklepu za Robuxy po statystykach x10 (Karol 19.12.2026: „Dodajmy wiele więcej pasywek i passów do gry
za Robuxy. Rybki też można kupić, material bundle…”). Narzędzie analizy — nie kod gry. Agent Karola, 19.12.2026.

    python -B swiat/przejscie_gry/produkty_po_x10.py typowy|pospieszny [graczy_na_klasę=10] [--produkty bez,xp2x,...]
                                                     [--ziarno 1] [--produkty-json '{"nazwa": {...}}']

Wypisuje jeden wiersz JSON na produkt: czas przejścia czterech krain (czas_min) i trzech (trzy_min), minuty krain,
walki, wykucia, Rybki zarobione i niewydane, składniki z walk. Oszczędność = wiersz „bez” minus wiersz produktu.
Opis wyników: B&C/Gra/Sklep za Robuxy — lista i ceny (propozycja).md, sekcja „Nowe produkty (19.12, propozycja)”.

Model: dlugosc_z_plikow.py → balans_v5.py (każda walka z silnika tools/walka/silnik.py) z nakładką x10 z notatki
B&C/Gra/Tempo gry po ×10 — tabela (propozycja).md, liczoną w pamięci, bez zmian w plikach repo:
  * katalogi przedmiotów × skala statystyk; D-291: darmowy gracz nie pomija walk; tempo walk Las ×1, Bagno ×1,
    Dżungla ×2, Pustynia ×4; Pustynia jako czwarta kraina (wykucie 650);
  * profil „typowy” — na Strażnika najwcześniej 3 poziomy przed nim; „pospieszny” — przy pierwszej szansie 30 %;
  * te same ziarna losowania dla każdego produktu (mniej szumu w różnicach);
  * pokrętła produktów: xp_x, zloto_x, zloto_plus, gemy, bron, tempo (dojście i karta wyniku), pomija, miejsc
    (zagroda), skladniki_x / skladniki_x_kr (łup składników), skl_kr i rybki_kr (paczka na starcie krainy),
    pety_aktywne, czas (mnożniki CZAS modelu), styl (zmiany STYL).
Czego model nie zna: kuźni D-283 (liczy starą, część przedmiotów wykutych za wysoko przepada), gwiazdek petów, limitu
99 składników. Różnice poniżej ok. 10 min mieszczą się w szumie.
"""
import os, sys, json, statistics, types, importlib.util
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
_poz = [a for a in sys.argv[1:] if not a.startswith("--")]
_poz = [a for i, a in enumerate(_poz) if not (i > 0 and sys.argv[sys.argv.index(a) - 1].startswith("--"))]
PROFIL = _poz[0] if _poz else "typowy"
N = int(_poz[1]) if len(_poz) > 1 and _poz[1].isdigit() else 10
PUSTYNIA = True
sys.path.insert(0, TU)
sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")

import symulacja_przejscia as SP  # noqa
if PUSTYNIA:
    SP.BIOMY.append({"id": "pustynia", "pakiet": "pustynia_pas_gra", "potwory": "DanePotworowPustyni.luau",
                     "pas": "DanePustyni.luau", "przeciwnicy": "przeciwnicy.py"})

src = open(os.path.join(TU, "balans_v5.py"), encoding="utf-8").read()
def podmien(a, b):
    global src
    assert src.count(a) >= 1, a
    src = src.replace(a, b)
podmien('los = random.Random("%s|%s|%s|%d" % (P["nazwa"], klasa, pakiet, ziarno))', 'los = random.Random("%s|%s|%d" % (P["nazwa"], klasa, ziarno))')
# 2) mnoznik skladnikow z walk (2X MATERIALS)
podmien('                n = los.randint(lo, hi)\n', '                n = los.randint(lo, hi)\n                n = _mnoz_skl(n, X.get("skladniki_x", 1.0) * X.get("skladniki_x_kr", {}).get(kraina, 1.0), los)\n')
# 3) paczki kupione na starcie krainy: Rybki i skladniki (zwykle / rzadkie) tej krainy
podmien('        R["krainy"][kraina] = kr\n', '        R["krainy"][kraina] = kr\n        zloto += X.get("rybki_kr", {}).get(kraina, 0)\n        for _rg, _ile in X.get("skl_kr", {}).get(kraina, {}).items(): skladniki[kraina][_rg] += _ile\n')
podmien('KRAINY = ["las", "bagno", "dzungla"]', 'KRAINY = ["las", "bagno", "dzungla"] + (["pustynia"] if %r else [])' % PUSTYNIA)
podmien('tempo = STYL["tempo_znane"] if znany else STYL["tempo_nowe"]', 'tempo = STYL["tempo_kraina"].get(kraina, 1)')
podmien('straznik["od"] - STYL["straznik_ponizej"]', 'straznik["od"] - STYL.get("brama_kraina", {}).get(kraina, STYL["straznik_ponizej"])')
podmien('R["wydane"]["kuznia"] += koszt', 'R["wydane"]["kuznia"] += koszt; _wk(R, kraina, "kuznia", koszt)')
podmien('R["wydane"]["oceny"] += rolek * cena', 'R["wydane"]["oceny"] += rolek * cena; _wk(R, kraina, "oceny", rolek * cena)')
podmien('R["wydane"]["jajka"] += cena', 'R["wydane"]["jajka"] += cena; _wk(R, kraina, "jajka", cena)')
podmien('                skladniki[kraina][ranga] += n\n', '                skladniki[kraina][ranga] += n\n                kr["skl"] = kr.get("skl", 0) + n\n')
podmien('''        if aktywny:
            mp = LP.mod_peta(Dp, aktywny)
            if mp:
                mody.append(mp)
''', '''        if aktywny:
            mp = LP.mod_peta(Dp, aktywny)
            if mp:
                mody.append(mp)
            if X.get("pety_aktywne", 1) > 1:
                _inne = sorted([q for q in pety if q != aktywny], key=lambda q: (-pety_rzadkosc[pet_po_id[q]["rzadkosc"]], -mn_jajek[pet_po_id[q]["jajko"]]))
                for _q in _inne[:X.get("pety_aktywne", 1) - 1]:
                    mp2 = LP.mod_peta(Dp, _q)
                    if mp2:
                        mody.append(mp2)
''')
podmien('            pety.append(pid)\n', '            pety.append(pid)\n            if X.get("pety_aktywne", 1) > 1: wersja[0] += 1\n')
podmien('R["zarobione"] += zl', 'R["zarobione"] += zl; _wk(R, kraina, "zarobione", zl)')
# 19.12 (D-306): boost czasowy 2X EXP — premia boost_xp dodawana do xp_x (dodawanie premii jak w grze: karnet +100 %,
# boost +100 %, VIP +10 %), tylko gdy czas gry (online, z wizytami w mieście) jest w [boost_od_s, boost_do_s)
podmien('* X.get("xp_x", 1.0)))\n            suf', '* (X.get("xp_x", 1.0) + (X.get("boost_xp", 0.0) if X.get("boost_od_s", 0.0) <= czas < X.get("boost_do_s", 0.0) else 0.0))))\n            suf')
podmien('            kr["walki"] += 1\n', '            kr["walki"] += 1; kr["t_pokaz"] = kr.get("t_pokaz", 0.0) + t_widok; kr["t_sym"] = kr.get("t_sym", 0.0) + r["czas"]; kr["xp"] = kr.get("xp", 0) + zysk_xp(r, LS, Ds, premia, X)\n')
src += '''

def _mnoz_skl(n, x, los):
    v = n * x
    c = int(v)
    return c + (1 if los.random() < v - c else 0)


def _wk(R, kraina, co, ile):
    R.setdefault("kr_rybki", {}).setdefault(kraina, {}).setdefault(co, 0.0)
    R["kr_rybki"][kraina][co] += ile


def zysk_xp(r, LS, Ds, premia, X):
    lup = r["lup"]
    dod = LS.premia_lupu(Ds, lup, premia)
    return int(round((lup["doswiadczenie"] + dod["doswiadczenie"]) * X.get("xp_x", 1.0)))
'''
spec = importlib.util.spec_from_loader("balans_v5", loader=None)
B = importlib.util.module_from_spec(spec)
B.__file__ = os.path.join(TU, "balans_v5.py")
sys.modules["balans_v5"] = B
exec(compile(src, B.__file__, "exec"), B.__dict__)
import dlugosc_z_plikow as DL  # noqa

B.KUZNIA_DZIS["koszt"]["pustynia"] = 650
B.CZAS["poznawanie_s"]["pustynia"] = 120.0
B.CZAS["limit_min"] = 30 * 60.0
B.STYL["ocena_maks"] = "S"
SKALA = SP.silnik.SKALA

p = DL.liczby(False, "S", False)
I = p["przedmioty"]
I["bron"] = [I["bron"][0] * SKALA, I["bron"][1] * SKALA]
I["pancerz_na_poziom"], I["staty_na_poziom"] = I["pancerz_na_poziom"] * SKALA, I["staty_na_poziom"] * SKALA
p["kuznia"]["koszt"]["pustynia"] = 650

D291 = {"las": 1, "bagno": 1, "dzungla": 2, "pustynia": 4}
PROFILE = {
    # stare zalozenia modelu (przed D-291): polowa znanych walk pominieta, znane w tempie x2
    "stare": dict(pomija=0.5, tempo={"las": 2, "bagno": 2, "dzungla": 2, "pustynia": 2}),
    # D-291 i D-292: bez pomijania, tempo z drzewka po Strazniku Bagna / Dzungli / Lv 40
    "typowy": dict(pomija=0.0, tempo=D291),
    # pospieszny: idzie na Straznika, gdy tylko szacuje >= 30 % szansy (bez czekania do poziomu Straznika - 3)
    "pospieszny": dict(pomija=0.0, tempo=D291, styl={"straznik_ponizej": 99, "ponad_poziom": 4}),
    # SKIP PASS (Robux): kazda znana walka pominieta
    "skip": dict(pomija=1.0, tempo=D291),
}
pr = PROFILE[PROFIL]
B.STYL["pomija_znane"] = pr["pomija"]
B.STYL["tempo_kraina"] = pr["tempo"]
for k, v in pr.get("styl", {}).items():
    B.STYL[k] = v


def _arg(flaga):
    return sys.argv[sys.argv.index(flaga) + 1] if flaga in sys.argv else None


def _slownik(s):
    return {k: float(v) for k, v in (x.split("=") for x in s.split(","))}


if _arg("--tempo"):
    B.STYL["tempo_kraina"] = dict(B.STYL["tempo_kraina"], **_slownik(_arg("--tempo")))
if _arg("--brama"):
    B.STYL["straznik_ponizej"] = int(_arg("--brama"))
if _arg("--brama-kr"):
    B.STYL["brama_kraina"] = {k: int(v) for k, v in _slownik(_arg("--brama-kr")).items()}
if _arg("--lup-zwykly"):
    a, b = _arg("--lup-zwykly").split("-")
    p["kuznia"] = dict(p["kuznia"], lup=dict(p["kuznia"]["lup"], zwykly=[int(a), int(b)]))
if _arg("--koszt"):
    p["kuznia"]["koszt"].update(_slownik(_arg("--koszt")))
if _arg("--rolka"):
    p["rolka"].update(_slownik(_arg("--rolka")))
if _arg("--xp-b"):
    p["krzywa"]["b"] = float(_arg("--xp-b"))
if _arg("--xp-a"):
    p["krzywa"]["a"] = float(_arg("--xp-a"))
if _arg("--straznik-x"):
    # mnoznik statystyk (zycie, cios przez punkty i bron) Straznikow — na kopii danych silnika
    mx = float(_arg("--straznik-x"))
    for pid, d in SP.baza()["przeciwnicy"].items():
        if d.get("ranga") == "straznik":
            d["statystyki"] = {k: [x * mx for x in v] for k, v in d["statystyki"].items()}
            d["bron"] = [x * mx for x in d["bron"]]
print("styl:", {k: B.STYL[k] for k in ("pomija_znane", "tempo_kraina", "straznik_ponizej", "ponad_poziom")},
      "koszt:", p["kuznia"]["koszt"], "krzywa:", p["krzywa"])


# produkty policzone 19.12 (nazwy jak w notatce: xp2x = 2X EXP, vip_10xp_150g = VIP, starter_k1 = STARTER PACK,
# swift = SWIFT PAWS, kowal_mistrz = MASTER SMITH, pet2 = +1 PET, mat2x = 2X MATERIALS, fish2x = 2X FISH,
# pen2 = +2 PEN SLOTS, ultimate_799 = ULTIMATE, skl_* = paczki składników, rybki_* = paczki Rybek, sufit_* = suma zakupów;
# 19.12 D-306: boost30_* = 2X EXP na 30 min gry od podanej minuty (start, 1 h, 2 h, 4 h), boost60/120_2h = 2 / 4 zakupy z rzędu)
WSZYSTKIE = json.loads(r'''{"bez": {}, "auto": {"tempo": 0.5}, "skip": {"pomija": 1.0}, "xp2x": {"xp_x": 2.0}, "xp15x": {"xp_x": 1.5}, "fish2x": {"zloto_x": 2.0}, "mat2x": {"skladniki_x": 2.0}, "mat15x": {"skladniki_x": 1.5}, "mat2x_las": {"skladniki_x_kr": {"las": 2.0}}, "mat2x_bagno": {"skladniki_x_kr": {"bagno": 2.0}}, "mat2x_dzungla": {"skladniki_x_kr": {"dzungla": 2.0}}, "mat2x_pustynia": {"skladniki_x_kr": {"pustynia": 2.0}}, "pen2": {"miejsc": 7}, "vip_stary": {"zloto_plus": 0.1, "xp_x": 1.1, "gemy": 40, "miejsc": 6}, "vip_nowy": {"xp_x": 1.15, "gemy": 150, "miejsc": 6}, "starter": {"gemy": 150, "bron": {"K": 5, "rz": "rare", "oc": "B"}}, "swift": {"czas": {"dojscie_s": 0.7}}, "kuznia_wszedzie": {"czas": {"wizyta_miasto_s": 0.25}}, "szybka_kuznia": {"czas": {"wykucie_s": 0.35, "rolka_s": 0.5}}, "kowal_mistrz": {"czas": {"wizyta_miasto_s": 0.25, "wykucie_s": 0.35, "rolka_s": 0.5}}, "rybki_1h": {"rybki_kr": {"las": 6600, "bagno": 15000, "dzungla": 47000, "pustynia": 81000}}, "rybki_las_10k": {"rybki_kr": {"las": 10000}}, "ultimate_stary": {"xp_x": 2.2, "tempo": 0.5, "zloto_plus": 0.1, "gemy": 40, "miejsc": 6}, "ultimate_nowy": {"xp_x": 1.15, "gemy": 150, "miejsc": 6, "tempo": 0.5, "czas": {"wizyta_miasto_s": 0.25, "wykucie_s": 0.35, "rolka_s": 0.5}}, "wszystko": {"xp_x": 2.3, "gemy": 3300, "miejsc": 8, "tempo": 0.5, "pomija": 1.0, "skladniki_x": 2.0, "czas": {"wizyta_miasto_s": 0.25, "wykucie_s": 0.35, "rolka_s": 0.5, "dojscie_s": 0.7}}, "pet2": {"pety_aktywne": 2}, "jajka12": {"styl": {"jajek_na_kraine": 12}}, "skl_S_bagno": {"skl_kr": {"bagno": {"zwykly": 24}}}, "skl_M_bagno": {"skl_kr": {"bagno": {"zwykly": 72, "rzadki": 8}}}, "skl_L_bagno": {"skl_kr": {"bagno": {"zwykly": 180, "rzadki": 20}}}, "skl_M_dzungla": {"skl_kr": {"dzungla": {"zwykly": 72, "rzadki": 8}}}, "skl_L_dzungla": {"skl_kr": {"dzungla": {"zwykly": 180, "rzadki": 20}}}, "skl_M_kazda": {"skl_kr": {"las": {"zwykly": 72, "rzadki": 8}, "bagno": {"zwykly": 72, "rzadki": 8}, "dzungla": {"zwykly": 72, "rzadki": 8}, "pustynia": {"zwykly": 72, "rzadki": 8}}}, "mat2x_rybki": {"skladniki_x": 2.0, "rybki_kr": {"las": 6600, "bagno": 15000, "dzungla": 47000, "pustynia": 81000}}, "rybki_L_kazda": {"rybki_kr": {"las": 34000, "bagno": 100000, "dzungla": 280000, "pustynia": 500000}}, "starter_k1": {"gemy": 150, "bron": {"K": 1, "rz": "rare", "oc": "B"}}, "starter_k1_bez_gemow": {"bron": {"K": 1, "rz": "rare", "oc": "B"}}, "dzis_caly_sklep": {"tempo": 0.5, "pomija": 1.0, "gemy": 3000}, "auto_skip": {"tempo": 0.5, "pomija": 1.0}, "auto_skip_xp2x": {"tempo": 0.5, "pomija": 1.0, "xp_x": 2.0}, "zalecany_start": {"tempo": 0.5, "pomija": 1.0, "gemy": 3300, "xp_x": 1.1, "miejsc": 6, "bron": {"K": 1, "rz": "rare", "oc": "B"}, "czas": {"wizyta_miasto_s": 0.25, "wykucie_s": 0.35, "rolka_s": 0.5, "dojscie_s": 0.7}}, "vip_10xp_150g": {"xp_x": 1.1, "gemy": 150, "miejsc": 6}, "xp2x_auto": {"xp_x": 2.0, "tempo": 0.5}, "sufit_a": {"tempo": 0.5, "pomija": 1.0, "gemy": 3300, "xp_x": 2.2, "miejsc": 6, "bron": {"K": 1, "rz": "rare", "oc": "B"}}, "sufit_b": {"tempo": 0.5, "pomija": 1.0, "gemy": 3300, "xp_x": 2.2, "miejsc": 6, "bron": {"K": 1, "rz": "rare", "oc": "B"}, "pety_aktywne": 2, "czas": {"wizyta_miasto_s": 0.25, "wykucie_s": 0.35, "rolka_s": 0.5, "dojscie_s": 0.7}}, "ultimate_799": {"xp_x": 2.2, "tempo": 0.5, "gemy": 150, "miejsc": 6}, "boost30_start": {"boost_xp": 1.0, "boost_od_s": 0, "boost_do_s": 1800}, "boost30_1h": {"boost_xp": 1.0, "boost_od_s": 3600, "boost_do_s": 5400}, "boost30_2h": {"boost_xp": 1.0, "boost_od_s": 7200, "boost_do_s": 9000}, "boost30_4h": {"boost_xp": 1.0, "boost_od_s": 14400, "boost_do_s": 16200}, "boost60_2h": {"boost_xp": 1.0, "boost_od_s": 7200, "boost_do_s": 10800}, "boost120_2h": {"boost_xp": 1.0, "boost_od_s": 7200, "boost_do_s": 14400}}''')
if _arg("--produkty-json"):
    PRODUKTY = json.loads(_arg("--produkty-json"))
elif _arg("--produkty"):
    PRODUKTY = {k: WSZYSTKIE[k] for k in _arg("--produkty").split(",")}
else:
    PRODUKTY = WSZYSTKIE
med = lambda xs: statistics.median(xs) if xs else float("nan")
for pid, X in PRODUKTY.items():
    B.PAKIETY[pid] = X
    import copy as _c
    _czas0 = _c.deepcopy(B.CZAS)
    for _k, _v in X.get("czas", {}).items():
        if isinstance(B.CZAS[_k], dict):
            B.CZAS[_k] = {a: b * _v for a, b in B.CZAS[_k].items()}
        else:
            B.CZAS[_k] = B.CZAS[_k] * _v
    _styl0 = dict(B.STYL)
    B.STYL.update(X.get("styl", {}))
    p2 = p
    if "miejsc" in X:
        p2 = _c.deepcopy(p); p2["zagroda"]["poziomy"] = [{"miejsc": X["miejsc"], "cena": 0}]
    W = B.policz(p2, ["wojownik", "zwiadowca", "mag"], N, pakiet=pid, ziarno0=int(_arg("--ziarno") or 1))
    B.CZAS.clear(); B.CZAS.update(_czas0)
    B.STYL.clear(); B.STYL.update(_styl0)
    ok = [r for _, r in W if r["skonczyl"]]
    if not ok:
        print(json.dumps({"produkt": pid, "skonczylo": 0}), flush=True); continue
    kr = {k: med([r["krainy"][k]["min"] for r in ok]) for k in B.KRAINY}
    trzy = med([sum(r["krainy"][k]["min"] for k in ("las", "bagno", "dzungla")) for r in ok])
    wyn = {"produkt": pid, "graczy": len(W), "skonczylo": len(ok), "czas_min": round(med([r["czas_min"] for r in ok]), 1),
           "trzy_min": round(trzy, 1), "krainy": {k: round(v, 1) for k, v in kr.items()},
           "walki": med([r["walki"] for r in ok]), "wykuc": med([r["wykuc"] for r in ok]),
           "zarobione": round(med([r["zarobione"] for r in ok])), "zostalo": round(med([r["zloto_zostalo"] for r in ok])),
           "gemy": [med([r["gemy_zdobyte"] for r in ok]), med([r["gemy_wydane"] for r in ok])],
           "wykuc_kr": {k: med([r["krainy"][k]["wykuc"] for r in ok]) for k in B.KRAINY},
           "skl_kr": {k: med([r["krainy"][k].get("skl", 0) for r in ok]) for k in B.KRAINY},
           "walki_kr": {k: med([r["krainy"][k]["walki"] for r in ok]) for k in B.KRAINY},
           "miasto_kr": {k: round(med([r["krainy"][k]["t_miasto"] / 60 for r in ok]), 1) for k in B.KRAINY},
           "zarob_kr": {k: round(med([r.get("kr_rybki", {}).get(k, {}).get("zarobione", 0) for r in ok])) for k in B.KRAINY},
           "rybki_zagrody": round(med([r["rybki_zagrody"] for r in ok])),
           "poziom_proby": {k: med([r["krainy"][k].get("poziom_pierwszej_proby", 0) for r in ok]) for k in B.KRAINY},
           "czasy": [round(r["czas_min"], 1) for _, r in W]}
    print(json.dumps(wyn, ensure_ascii=False), flush=True)
