# -*- coding: utf-8 -*-
"""Generator zrodla/DaneBizuterii.luau (dane + przypadki wzorcowe logiki) z ustawienia.json i ocen kuźni.

    python -B swiat/bizuteria/dane.py            # zapisuje
    python -B swiat/bizuteria/dane.py --sprawdz  # kod 1, gdy plik jest nieaktualny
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
WOREK = {"las": "BizWorekLas", "bagno": "BizWorekBagno", "dzungla": "BizWorekDzungla"}


class BladDanych(Exception):
    pass


def _json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def podstawa():
    U = _json(os.path.join(TU, "ustawienia.json"))
    OK = _json(os.path.join(REPO, "swiat", "kuznia", "ustawienia.json"))["oceny"]
    R = U["rzadkosci"]
    if abs(sum(R["szanse"].values()) - 100) > 1e-9:
        raise BladDanych("szanse rzadkości nie sumują się do 100")
    przedmioty, kolejnosc, pule = {}, [], {r: [] for r in R["kolejnosc"]}
    for p in U["przedmioty"]:
        if p["id"] in przedmioty or p["typ"] not in U["typy"] or p["rzadkosc"] not in R["kolejnosc"]:
            raise BladDanych("zły przedmiot " + p["id"])
        for s in p["stat"]:
            if s not in U["statystyki"]:
                raise BladDanych("zła statystyka %s w %s" % (s, p["id"]))
        w = {"id": p["id"], "typ": p["typ"], "rzadkosc": p["rzadkosc"], "nazwa": p["nazwa"], "stat": list(p["stat"])}
        if "premia" in p:
            w["premia"] = {"tekst": p["premia"]["tekst"]}
            if "lup" in p["premia"]:
                w["premia"]["lup"] = dict(p["premia"]["lup"])
            if "silnik" in p["premia"]:
                w["premia"]["silnik"] = dict(p["premia"]["silnik"])
        przedmioty[p["id"]] = w
        kolejnosc.append(p["id"])
        pule[p["rzadkosc"]].append(p["id"])
    kr = {k: dict(U["krainy"][k]) for k in U["krainy"]["kolejnosc"]}
    D = {
        "kontener": U["kontener"], "zdalna": U["zdalna"], "prefiks": U["prefiks"], "stan": dict(U["stan"]),
        "mag": dict(U["mag"]), "limity": dict(U["limity"]), "krainy": kr, "kolejnoscKrain": list(U["krainy"]["kolejnosc"]),
        "otwarcia": {"ile": list(U["otwarcia"]["ile"]), "placone": dict(U["otwarcia"]["placone"]),
                     "gwarancja": dict(U["otwarcia"]["gwarancjaEpic"])},
        "rzadkosci": {"kolejnosc": list(R["kolejnosc"]), "szanse": dict(R["szanse"]), "mnoznik": dict(R["mnoznik"]),
                      "mnoznikDodatkowej": dict(R["mnoznikDodatkowej"])},
        "oceny": {"kolejnosc": list(OK["kolejnosc"]), "mnoznik": dict(OK["mnoznik"]), "wagi": dict(OK["wagiWykucia"])},
        "laczenie": {k: v for k, v in U["laczenie"].items() if not k.startswith("_")},
        "statystyki": dict(U["statystyki"]), "typy": dict(U["typy"]), "sloty": ["Amulet", "Ring", "Trinket"],
        "przedmioty": przedmioty, "kolejnoscPrzedmiotow": kolejnosc, "pule": pule,
        "straznicy": {k: v for k, v in U["straznicy"].items() if not k.startswith("_")},
        "teksty": dict(U["teksty"]),
    }
    for k in D["kolejnoscKrain"]:
        D["krainy"][k] = {x: v for x, v in D["krainy"][k].items() if not x.startswith("_")}
    for ile in D["otwarcia"]["ile"]:
        if str(ile) not in D["otwarcia"]["placone"]:
            raise BladDanych("brak ceny dla x%d" % ile)
    return D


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
    for r in D["rzadkosci"]["kolejnosc"]:
        dodaj("losujPrzedmiot", r, 0.61)
    dane = L.nowe(D)
    for i, (k, ile) in enumerate((("las", 1), ("las", 10), ("bagno", 5), ("dzungla", 2), ("las", 10), ("dzungla", 10))):
        losy = [round(los.random(), 6) for _ in range(5 * ile)]
        if i == 1:
            losy = [0.01] * (5 * ile)  # same Common → gwarancja Epic i łączenie duplikatów
        dodaj("otworz", dane, k, ile, losy, 1000 + i)
        dane = L.otworz(D, dane, k, ile, losy, 1000 + i)[0]
    for e in dane["egzemplarze"][:6]:
        dodaj("wartosci", e)
    ok, z = L.zaloz(D, dane, dane["egzemplarze"][0]["uid"])
    dodaj("zaloz", dane, dane["egzemplarze"][0]["uid"])
    dodaj("zaloz", dane, "brak")
    for e in dane["egzemplarze"]:
        z = L.zaloz(D, z, e["uid"])[1]
    dodaj("mod", z)
    dodaj("zdejmij", z, "Ring")
    dodaj("czyste", {"egzemplarze": [{"uid": "x", "id": "BizN01", "kraina": "las", "oceny": {"LUCK": "Z"}, "plus": 9},
                                     {"uid": "y", "id": "BizN01", "kraina": "las"}, {"uid": "z", "id": "Nope"}],
                     "darmowe": {"las": 3, "zz": 2}, "zalozone": {"Amulet": "x", "Ring": "x"}})
    dodaj("dodajDarmowa", z, "bagno")
    dodaj("uzyjDarmowej", L.dodajDarmowa(D, z, "bagno"), "bagno")
    dodaj("uzyjDarmowej", z, "las")
    dodaj("koszt", "dzungla", 10)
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
    ti = tekst_ikon()
    if "--sprawdz" not in argv:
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
