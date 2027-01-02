# -*- coding: utf-8 -*-
"""Generator zrodla/DaneBizuterii.luau (dane + przypadki wzorcowe logiki) z ustawienia.json i ocen kuźni.

    python -B swiat/bizuteria/dane.py            # zapisuje
    python -B swiat/bizuteria/dane.py --sprawdz  # kod 1, gdy plik jest nieaktualny
    python -B swiat/bizuteria/dane.py --bez-ikon # tylko DaneBizuterii.luau (IkonyBizuterii.luau bez zmian — np. gdy
                                                 # manifest czeka na wgranie nowych wersji ikon)
"""
import hashlib
import json
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, TU)
import logika_bizuterii as L  # noqa: E402

ZRODLA = os.path.join(TU, "zrodla")
PLIK = os.path.join(ZRODLA, "DaneBizuterii.luau")
# mapa ikon dla okna u maga (klient): id sztuki / sakwy krainy -> rbxassetid z assets/manifest.json
PLIK_IKON = os.path.join(REPO, "src", "shared", "IkonyBizuterii.luau")
# Karol 18.12 (zadanie: biżuteria Pustyni): sakwa Pustyni = sakwa Dżungli przebarwiona na piaskowe złoto (tools/bizuteria_worek_pustynia.py)
WOREK = {"las": "BizWorekLas", "bagno": "BizWorekBagno", "dzungla": "BizWorekDzungla", "pustynia": "BizWorekPustynia",
         # 21.12.2026 (biżuteria Gór, pula zamknięta do otwarcia Gór): ikona sakwy Gór na razie z Pustyni — okno pokazuje
         # sakwę najwyższej OTWARTEJ krainy, więc dziś jej nie widać; własna (np. przebarwiona na śnieżny liliowy) przy otwarciu Gór
         "gory": "BizWorekPustynia"}


class BladDanych(Exception):
    pass


# Karol 18.12 (zadanie: statystyki ×10, D-280): skala statystyk silnika (tools/walka/dane_walki.json,
# stale.skala_statystyk) — ustawienia.json zostają w DAWNYCH punktach, dane gry mają baza i dodatkowa krain × SKALA,
# a „co najmniej +1” plusa z łączenia to dawny punkt = +SKALA (D["skalaStatystyk"], logika_bizuterii.wartosci)
with open(os.path.join(REPO, "tools", "walka", "dane_walki.json"), encoding="utf-8") as _f:
    _SILNIK = json.load(_f)
SKALA = _SILNIK["stale"]["skala_statystyk"]

# Karol 21.12 (zadanie: premie ⚙ biżuterii w walce): klucze premii ⚙ z ustawienia.json (premia.silnik) → modyfikatory
# silnika walki (tools/walka/dane_walki.json, lista modyfikatory) i mnożnik wartości. Pełna mana = mana_maks silnika.
# Premia z kluczem spoza tej mapy zostaje „soon” (bez pola premie — okno dopisuje „(soon)”, walka jej nie widzi).
MAPA_PREMII = {
    "obrazenia": ("cios", 1),                                     # +8% damage → +8% całego ciosu
    "kryt": ("krytyk", 1),                                        # punkty procentowe szansy na krytyk
    "unik": ("unik", 1),                                          # punkty procentowe uniku
    "pelnaMana": ("mana_startowa", _SILNIK["stale"]["mana_maks"]),  # 1 = pełny pasek many na starcie
    "podpalenieKryt": ("podpalenie_kryt", 1),                     # krytyk podpala (1 = każdy)
    "leczeniePonizej": ("leczenie_prog", 1),                      # raz na walkę: próg życia
    "leczenie": ("leczenie", 1),                                  # raz na walkę: ile życia wraca
}
GRANICE_SILNIKA = {m["id"]: (m["min"], m["max"]) for m in _SILNIK["modyfikatory"]}


def premie_silnika(pid, silnik):
    """premia.silnik z ustawienia.json → {modyfikator silnika: wartość} albo None (klucz bez obsługi = „soon”)."""
    w = {}
    for k, v in silnik.items():
        if k not in MAPA_PREMII:
            print("UWAGA: %s — premia ⚙ %s bez obsługi w silniku walki (zostaje „soon”)" % (pid, k))
            return None
        mid, mnoznik = MAPA_PREMII[k]
        x = v * mnoznik
        lo, hi = GRANICE_SILNIKA[mid]
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not lo <= x <= hi:
            raise BladDanych("%s: premia ⚙ %s = %r poza granicami modyfikatora silnika %s [%s, %s]" % (pid, k, v, mid, lo, hi))
        w[mid] = w.get(mid, 0) + x
    return w


def _json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def podstawa():
    U = _json(os.path.join(TU, "ustawienia.json"))
    UK = _json(os.path.join(REPO, "swiat", "kuznia", "ustawienia.json"))
    OK = UK["oceny"]
    R = U["rzadkosci"]
    if abs(sum(R["szanse"].values()) - 100) > 1e-9:
        raise BladDanych("szanse rzadkości nie sumują się do 100")
    przedmioty, kolejnosc, pule = {}, [], {k: {r: [] for r in R["kolejnosc"]} for k in U["krainy"]["kolejnosc"]}
    wlasne = {k: [] for k in U["krainy"]["kolejnosc"]}   # sztuki przypisane do krainy (pole `kraina`)
    wspolne = []                                          # sztuki bez pola `kraina` — pula krain bez własnych sztuk
    for p in U["przedmioty"]:
        if p["id"] in przedmioty or p["typ"] not in U["typy"] or p["rzadkosc"] not in R["kolejnosc"]:
            raise BladDanych("zły przedmiot " + p["id"])
        # Karol 18.12 (zadanie: biżuteria Pustyni): pole `kraina` = sztuka tylko z tej krainy (dziś Pustynia)
        if "kraina" in p and p["kraina"] not in wlasne:
            raise BladDanych("zła kraina %s w %s" % (p["kraina"], p["id"]))
        for s in p["stat"]:
            if s not in U["statystyki"]:
                raise BladDanych("zła statystyka %s w %s" % (s, p["id"]))
        w = {"id": p["id"], "typ": p["typ"], "rzadkosc": p["rzadkosc"], "nazwa": p["nazwa"], "stat": list(p["stat"])}
        if "kraina" in p:
            w["kraina"] = p["kraina"]
        if "premia" in p:
            w["premia"] = {"tekst": p["premia"]["tekst"]}
            if "lup" in p["premia"]:
                w["premia"]["lup"] = dict(p["premia"]["lup"])
            if "silnik" in p["premia"]:
                w["premia"]["silnik"] = dict(p["premia"]["silnik"])
                # Karol 21.12 (zadanie: premie ⚙ biżuterii w walce): te same premie jako modyfikatory silnika walki
                pr = premie_silnika(p["id"], p["premia"]["silnik"])
                if pr is not None:
                    w["premia"]["premie"] = pr
        przedmioty[p["id"]] = w
        kolejnosc.append(p["id"])
        (wlasne[p["kraina"]] if "kraina" in p else wspolne).append(p["id"])
    # pula krainy: jej własne sztuki, a gdy jej nie ma — wspólne (Las, Bagno, Dżungla); każda rzadkość musi mieć sztukę
    for k in pule:
        for pid in (wlasne[k] or wspolne):
            pule[k][przedmioty[pid]["rzadkosc"]].append(pid)
        for r in R["kolejnosc"]:
            if not pule[k][r]:
                raise BladDanych("kraina %s: pusta pula rzadkości %s" % (k, r))
    kr = {k: dict(U["krainy"][k]) for k in U["krainy"]["kolejnosc"]}
    D = {
        "kontener": U["kontener"], "zdalna": U["zdalna"], "prefiks": U["prefiks"], "stan": dict(U["stan"]),
        "mag": dict(U["mag"]), "limity": dict(U["limity"]), "krainy": kr, "kolejnoscKrain": list(U["krainy"]["kolejnosc"]),
        "sakwa": {k: v for k, v in U["sakwa"].items() if not k.startswith("_")},
        "otwarcia": {"ile": list(U["otwarcia"]["ile"]), "placone": dict(U["otwarcia"]["placone"]),
                     "gwarancja": dict(U["otwarcia"]["gwarancjaEpic"])},
        "rzadkosci": {"kolejnosc": list(R["kolejnosc"]), "szanse": dict(R["szanse"]), "mnoznik": dict(R["mnoznik"]),
                      "mnoznikDodatkowej": dict(R["mnoznikDodatkowej"])},
        # D-292 (Karol 16.12.2026): ulepszanie ocen biżuterii u maga — te same liczby koła co u kowala (D-245/D-270)
        "oceny": {"kolejnosc": list(OK["kolejnosc"]), "mnoznik": dict(OK["mnoznik"]), "wagi": dict(OK["wagiWykucia"]),
                  "szansaAwansu": dict(OK["szansaAwansu"]), "start": OK["start"],
                  "kosztRolki": {k: OK["kosztRolki"][k] for k in U["krainy"]["kolejnosc"] if k in OK["kosztRolki"]},
                  "mnoznikRolki": {r: OK["mnoznikRolki"][r] for r in R["kolejnosc"] if r in OK["mnoznikRolki"]}},
        "laczenie": {k: v for k, v in U["laczenie"].items() if not k.startswith("_")},
        "statystyki": dict(U["statystyki"]), "typy": dict(U["typy"]), "sloty": ["Amulet", "Ring", "Trinket"],
        "przedmioty": przedmioty, "kolejnoscPrzedmiotow": kolejnosc, "pule": pule,
        "straznicy": {k: v for k, v in U["straznicy"].items() if not k.startswith("_")},
        "teksty": dict(U["teksty"]),
        "skalaStatystyk": SKALA,
    }
    for i, k in enumerate(D["kolejnoscKrain"]):
        D["krainy"][k] = {x: v for x, v in D["krainy"][k].items() if not x.startswith("_")}
        K = D["krainy"][k]
        K["baza"] = K["baza"] * SKALA            # Karol 18.12 (statystyki ×10)
        K["dodatkowa"] = K["dodatkowa"] * SKALA
        if K.get("waga", 1) <= 0:
            raise BladDanych("kraina %s: waga ≤ 0" % k)
        if i == 0 and "atrybut" in K:
            raise BladDanych("pierwsza kraina (%s) musi być otwarta od początku — bez pola atrybut" % k)
        if i > 0 and (not isinstance(K.get("atrybut"), str) or not K.get("warunek")):
            raise BladDanych("kraina %s: brak atrybut / warunek odblokowania" % k)
    for k in D["kolejnoscKrain"]:
        if not isinstance(D["oceny"]["kosztRolki"].get(k), (int, float)) or D["oceny"]["kosztRolki"][k] <= 0:
            raise BladDanych("kuźnia oceny.kosztRolki.%s: brak albo ≤ 0 (ulepszanie biżuterii, D-292)" % k)
    for r in D["rzadkosci"]["kolejnosc"]:
        if not D["oceny"]["mnoznikRolki"].get(r, 0) >= 1:
            raise BladDanych("kuźnia oceny.mnoznikRolki.%s: brak albo < 1 (ulepszanie biżuterii)" % r)
    K = D["oceny"]["kolejnosc"]
    for o in K[:-1]:
        if not 0 < D["oceny"]["szansaAwansu"].get(o, 0) <= 1:
            raise BladDanych("kuźnia oceny.szansaAwansu.%s: brak albo poza (0, 1]" % o)
    if D["oceny"]["start"] != "obecna" and D["oceny"]["start"] not in K:
        raise BladDanych("kuźnia oceny.start: „obecna” albo ocena z kolejności")
    for ile in D["otwarcia"]["ile"]:
        if str(ile) not in D["otwarcia"]["placone"]:
            raise BladDanych("brak ceny dla x%d" % ile)
    D["sprzedaz"] = sprzedaz(U, UK, D)
    return D


def sprzedaz(U, UK, D):
    """Cennik sprzedaży (D-277): wspólne liczby z kuźni (jedno źródło) + plus biżuterii z tego pakietu."""
    SK, SB = UK["sprzedaz"], U["sprzedaz"]
    for r in D["rzadkosci"]["kolejnosc"]:
        if SK["udzial"].get(r, 0) <= 0:
            raise BladDanych("kuźnia sprzedaz.udzial.%s: brak albo ≤ 0" % r)
    for o in D["oceny"]["kolejnosc"]:
        if SK["mnoznikOcen"].get(o, 0) < 1:
            raise BladDanych("kuźnia sprzedaz.mnoznikOcen.%s: brak albo < 1" % o)
    if not 0 <= SB["procentPlusa"] <= 1 or not isinstance(SB["potwierdzPlusOd"], int) or SB["potwierdzPlusOd"] < 1:
        raise BladDanych("sprzedaz: procentPlusa 0..1, potwierdzPlusOd ≥ 1")
    if SK["potwierdzOd"] not in D["rzadkosci"]["kolejnosc"] or SK["potwierdzOcenaOd"] not in D["oceny"]["kolejnosc"]:
        raise BladDanych("kuźnia sprzedaz: potwierdzOd / potwierdzOcenaOd")
    return {"udzial": {r: SK["udzial"][r] for r in D["rzadkosci"]["kolejnosc"]},
            "mnoznikOcen": {o: SK["mnoznikOcen"][o] for o in D["oceny"]["kolejnosc"]},
            "najmniej": SK["najmniej"], "potwierdzOd": SK["potwierdzOd"], "potwierdzOcenaOd": SK["potwierdzOcenaOd"],
            "maksNaRaz": SK["maksNaRaz"], "kwotaMaks": SK["kwotaMaks"], "teksty": dict(SK["teksty"]),
            "procentPlusa": SB["procentPlusa"], "potwierdzPlusOd": SB["potwierdzPlusOd"]}


def przypadki(D):
    los = random.Random(271)
    c = []

    def dodaj(f, *args):
        w = getattr(L, f)(D, *args)
        w = list(w) if isinstance(w, tuple) else [w]
        c.append({"f": f, "a": list(args), "w": w})

    for x in (0.0, 0.17, 0.5, 0.93, 0.999):
        dodaj("ocenaZLosu", x)
        dodaj("losujRzadkosc", x)
    for k in D["kolejnoscKrain"]:   # Karol 18.12: pula zależy od krainy (Pustynia ma własne sztuki)
        for r in D["rzadkosci"]["kolejnosc"]:
            for x in (0.0, 0.61, 0.999):
                dodaj("losujPrzedmiot", r, x, k)
    # D-281: pula krain z atrybutów gracza (las od początku, bagno po Strażniku Lasu, dżungla po Strażniku Bagna)
    KR = D["kolejnoscKrain"]
    a_bagno, a_dzungla = D["krainy"][KR[1]]["atrybut"], D["krainy"][KR[2]]["atrybut"]
    for atr in ({}, {a_bagno: True}, {a_bagno: True, a_dzungla: True}, {a_dzungla: True}, {a_bagno: 1}, "zle"):
        dodaj("odblokowane", atr)
    for kr in (KR[:1], KR[:2], KR):
        dodaj("cenaSakwy", kr)
        for x in (0.0, 0.4, 0.6, 0.999):
            dodaj("losujKraine", kr, x)
    dane = L.nowe(D)
    for i, (n, ile) in enumerate(((1, 1), (1, 10), (2, 5), (3, 2), (1, 10), (3, 10), (4, 10), (4, 5), (4, 10))):
        kr = KR[:n]
        losy = [round(los.random(), 6) for _ in range(6 * ile)]
        if i == 1:
            losy = [0.01] * (6 * ile)  # same Common → gwarancja Epic i łączenie duplikatów
        dodaj("otworz", dane, kr, ile, losy, 1000 + i)
        dane = L.otworz(D, dane, kr, ile, losy, 1000 + i)[0]
    for e in dane["egzemplarze"][:6]:
        dodaj("wartosci", e)
    ok, z = L.zaloz(D, dane, dane["egzemplarze"][0]["uid"])
    dodaj("zaloz", dane, dane["egzemplarze"][0]["uid"])
    dodaj("zaloz", dane, "brak")
    for e in dane["egzemplarze"]:
        z = L.zaloz(D, z, e["uid"])[1]
    dodaj("mod", z)
    # Karol 21.12 (zadanie: premie ⚙ biżuterii w walce): założone sztuki z premiami ⚙ (Oko Sfinksa + Pierścień Kociej
    # Fortuny + Królewska Grzechotka; Ankh + Pazur Lwiego Serca) → pole premie wpisu Modyfikatory
    for ids in (("BizN14", "BizP11", "BizT11"), ("BizN15", "BizP10", "BizT10"), ("BizN11", "BizP05")):
        db = L.nowe(D)
        for i, pid in enumerate(ids):
            P = D["przedmioty"][pid]
            uid = "pm%d" % i
            db["egzemplarze"].append({"uid": uid, "id": pid, "kraina": P.get("kraina", "las"), "plus": i,
                                      "oceny": {s: D["oceny"]["kolejnosc"][i] for s in P["stat"]}, "kiedy": 0})
            db["zalozone"][P["typ"]] = uid
        dodaj("mod", db)
    dodaj("zdejmij", z, "Ring")
    dodaj("czyste", {"egzemplarze": [{"uid": "x", "id": "BizN01", "kraina": "las", "oceny": {"LUCK": "Z"}, "plus": 9},
                                     {"uid": "y", "id": "BizN01", "kraina": "las"}, {"uid": "z", "id": "Nope"}],
                     "darmowe": {"las": 3, "zz": 2}, "zalozone": {"Amulet": "x", "Ring": "x"}})
    # D-281: darmowe sakwy — stary zapis krain (suma, limit), nowy (liczba), śmieci
    for dar in ({"las": 2, "bagno": 1, "dzungla": 4}, {"las": 999}, {"bagno": -1, "las": 1.5}, 4, 999, -2, 2.5, "3", True):
        dodaj("czyste", {"darmowe": dar})
    dodaj("dodajDarmowa", z)
    dodaj("uzyjDarmowej", L.dodajDarmowa(D, z))
    dodaj("uzyjDarmowej", z)
    for kr in (KR[:1], KR[:2], KR):
        dodaj("koszt", kr, 10)
        dodaj("koszt", kr, 1)
    # sprzedaż (D-277): ceny i potwierdzenie (ocena, plus, rzadkość), blokady, limit uid
    for e in dane["egzemplarze"][:8]:
        dodaj("cenaSprzedazy", e)
        dodaj("potwierdzSprzedaz", e)
    K = D["oceny"]["kolejnosc"]
    for i, pid in enumerate(("BizN01", "BizP05", "BizT08", "BizN10", "BizT11")):
        P = D["przedmioty"][pid]
        for plus in (0, 5):
            e = {"uid": "s%d" % i, "id": pid, "kraina": D["kolejnoscKrain"][i % 3], "plus": plus,
                 "oceny": {s: K[-1] if plus else K[0] for s in P["stat"]}, "kiedy": 0}
            dodaj("cenaSprzedazy", e)
            dodaj("potwierdzSprzedaz", e)
    uidy = [e["uid"] for e in z["egzemplarze"]]
    dodaj("sprzedaz", z, uidy + ["brak", 7, uidy[0]], False)
    dodaj("sprzedaz", z, uidy, True)
    zd = L.zdejmij(D, z, "Ring")[1]
    dodaj("sprzedaz", zd, list(reversed(uidy)), True)
    dodaj("sprzedaz", zd, "nie lista", True)
    dodaj("sprzedaz", zd, ["x%d" % i for i in range(D["sprzedaz"]["maksNaRaz"])] + uidy[:2], True)
    # ulepszanie ocen na kole u maga (D-292): plany (cele, odmowy) i przebieg rolek (trafienia, pudło)
    du = L.nowe(D)
    du["egzemplarze"] = [
        {"uid": "u1", "id": "BizN01", "kraina": "las", "oceny": {"LUCK": "C"}, "plus": 0, "kiedy": 0},
        {"uid": "u2", "id": "BizT11", "kraina": "dzungla", "oceny": {s: K[i % len(K)] for i, s in enumerate(D["przedmioty"]["BizT11"]["stat"])},
         "plus": 3, "kiedy": 0},
        {"uid": "u3", "id": "BizP05", "kraina": "bagno", "oceny": {s: K[-1] for s in D["przedmioty"]["BizP05"]["stat"]}, "plus": 0, "kiedy": 0},
    ]
    s2 = D["przedmioty"]["BizT11"]["stat"][-1]
    s3 = D["przedmioty"]["BizP05"]["stat"][0]
    for a in (("u1", "LUCK", "B"), ("u1", "LUCK", "SSS"), ("u1", "LUCK", "C"), ("u1", "LUCK", "D"), ("u1", "STR", "B"),
              ("u1", "LUCK", "Z"), ("brak", "LUCK", "B"), (7, "LUCK", "B"), ("u2", s2, "SSS"), ("u3", s3, "SSS")):
        dodaj("planUlepszenia", du, *a)
    for a, losy in ((("u1", "LUCK", "A"), [0.1, 0.2]), (("u1", "LUCK", "A"), [0.1, 0.99]), (("u1", "LUCK", "A"), [0.9, 0.1]),
                    (("u2", s2, "SSS"), [0.0] * 8)):
        ok, pl = L.planUlepszenia(D, du, *a)
        dodaj("ulepsz", du, pl, losy)
    return c


def lua(v, wc=0):
    if v is None:
        return "nil"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return repr(v) if v != int(v) or abs(v) > 1e15 else ("%d" % v if v == int(v) and "e" not in repr(v) else repr(v))
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    if isinstance(v, list):
        return "{" + ", ".join(lua(x, wc + 1) for x in v) + "}"
    if isinstance(v, dict):
        cz = []
        for k in sorted(v, key=lambda x: str(x)):
            kk = k if isinstance(k, str) and k.isidentifier() and k not in ("end", "and", "or", "not", "nil") else None
            cz.append(("%s = " % kk if kk else "[%s] = " % lua(k)) + lua(v[k], wc + 1))
        return "{" + ", ".join(cz) + "}"
    raise BladDanych("nie umiem zapisać %r" % (v,))


def tekst():
    D = podstawa()
    D["przypadki"] = przypadki(D)
    tresc = lua({k: v for k, v in D.items()})
    skrot = hashlib.sha1(tresc.encode("utf-8")).hexdigest()[:12]
    return ("-- WYGENEROWANE przez swiat/bizuteria/dane.py z ustawienia.json — nie edytuj ręcznie\n"
            "-- Biżuteria z sakiew u maga (D-271). Skrót: %s\nlocal D = %s\nD.skrot = \"%s\"\nreturn D\n"
            % (skrot, tresc, skrot)), skrot, D


def tekst_ikon():
    m = _json(os.path.join(REPO, "assets", "manifest.json"))
    a = m.get("assets", m)
    ust = _json(os.path.join(TU, "ustawienia.json"))
    brak = []

    def id_(nazwa):
        v = (a.get(nazwa) or {}).get("roblox_image")
        if not v:
            brak.append(nazwa)
            return ""
        return "rbxassetid://%s" % v

    w = ["-- WYGENEROWANE przez swiat/bizuteria/dane.py z assets/manifest.json — nie edytuj ręcznie",
         "-- Ikony biżuterii (D-271) i sakiew krain dla okna u maga.", "return {", "\tPrzedmioty = {"]
    for p in ust["przedmioty"]:
        w.append('\t\t%s = "%s",' % (p["id"], id_(p["id"])))
    w.append("\t},")
    w.append("\tSakwy = {")
    for k in ust["krainy"]["kolejnosc"]:
        w.append('\t\t%s = "%s",' % (k, id_(WOREK[k])))
    w += ["\t},", "}", ""]
    if brak:
        raise BladDanych("brak roblox_image w manifeście: " + ", ".join(brak))
    return "\n".join(w)


def main(argv):
    for strumien in (sys.stdout, sys.stderr):    # konsola Windows (cp1250) nie zna znaku ⚙ z ostrzeżeń
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ti = None if "--bez-ikon" in argv else tekst_ikon()
    if ti is not None and "--sprawdz" not in argv:
        with open(PLIK_IKON, "w", encoding="utf-8", newline="\n") as f:
            f.write(ti)
        print("IkonyBizuterii.luau zapisane")
    t, skrot, D = tekst()
    if "--sprawdz" in argv:
        stare = open(PLIK, encoding="utf-8").read() if os.path.isfile(PLIK) else ""
        print("aktualne" if stare == t else "NIEAKTUALNE", skrot)
        return 0 if stare == t else 1
    os.makedirs(ZRODLA, exist_ok=True)
    with open(PLIK, "w", encoding="utf-8", newline="\n") as f:
        f.write(t)
    print("DaneBizuterii.luau: %d przedmiotów, %d przypadków, skrót %s, %d znaków"
          % (len(D["przedmioty"]), len(D["przypadki"]), skrot, len(t)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
