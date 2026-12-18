#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""STARE BRONIE ZESTAWÓW jako przedmioty kuźni (Karol 18.12.2026, „2. Tak” po pilocie): 20 broni i tarcz dawnych
zestawów (rycerz_*, zwiadowca_*, kot_mag_*) z nowymi gładkimi modelami (swiat/postacie/bronie_gladkie_stare_zestawy.py)
wraca do gry pod NOWYMI id `klasyk_<stare id>`. Status: propozycja (liczby — patrz niżej). Wzór drogi:
sety_pustynia_sklep.py.

Dlaczego nowe id: kowal (swiat/kowal_proba/dane.py, `zamienniki`) i kuźnia zamieniają stare id w zapisach graczy na
inne przedmioty puli — wykuta broń pod starym id zmieniłaby się w inną. Akcesorium w ReplicatedStorage/BronieKlas
nazywa się nowym id; GLB (wynik/bronie_gladkie/<stare id>.glb) i ikona (bronie_stare_zestawy_ikony.json) — starym.

Liczby (ustalenie Karola 18.12): każda broń dochodzi do ISTNIEJĄCEGO szczebla zwykłych przedmiotów swojej klasy, slotu
i krainy (MAPA: stare id → przedmiot szczebla z bronie_klas_sklep.json) — ten sam poziom, baza, krok, cena i waga,
więc drabina kuźni (logika_kuzni.drabina) losuje między nimi, a balans się nie zmienia. Rzadkość „common”, bez setu,
kraina = kraina szczebla (stare „start” idą do Lasu). Zwiadowca: łuki też w slocie Weapon (rodzaj luk, lewa łapa).

Kołczan (łuki): osobny GLB <stare id>_kolczan.glb, położenie na plecach w <stare id>_kolczan.json (zaczep
BodyBackAttachment na UpperTorso, pos / rot w układzie biblioteki postaci jak chwyt kota). W grze to część „Kolczan”
akcesorium łuku (obok Handle, nie w nim — świat, walka i przymierzalnia klonują sam Handle), z zaczepem
„ZaczepKolczana” i atrybutami KotKosc, KotZaczep, KotPos, KotRot; kładą go KotRasySwiatClient (świat) i Aktorzy
(walka, w grupie Bron_<id>).

    python -B swiat/postacie/bronie_stare_zestawy_sklep.py zapisz              # katalog bronie_stare_zestawy_sklep.json
    python -B swiat/postacie/bronie_stare_zestawy_sklep.py sprawdz             # szczeble, nazwy, pliki (bez zapisu)
    python -B swiat/postacie/bronie_stare_zestawy_sklep.py luau                # linie do src/shared/IkonyPrzedmiotow.luau
    python -B swiat/postacie/bronie_stare_zestawy_sklep.py roblox plan|wgraj|wstaw|sprawdz [--tylko id,id]
                                                                               # GLB → zasoby Model → BronieKlas
Potem: python -B swiat/kuznia/dane.py, tools/indeks_dane.py --bez-ikon, stroje_proba i test_walki2 (--skrypty).
Nie zmienia bronie_gladkie_stare_zestawy.py (modele) ani bronie_klas_sklep.json.
"""
import collections
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

PREFIKS = "klasyk_"
WYNIK_BRONI = os.path.join(TU, "wynik", "bronie_gladkie")
WDROZENIE = os.path.join(WYNIK_BRONI, "stare_zestawy_wdrozenie.json")
REJESTR_IKON = os.path.join(TU, "bronie_stare_zestawy_ikony.json")
KATALOG_SZCZEBLI = os.path.join(TU, "bronie_klas_sklep.json")
KATALOG_STARY = os.path.join(TU, "sklep_przedmioty.json")
KATALOG = os.path.join(TU, "bronie_stare_zestawy_sklep.json")
ZACZEP_KOLCZANA = "ZaczepKolczana"            # nazwa zaczepu w części Kolczan (nie BodyBackAttachment — wyszukiwanie
                                              # rekurencyjne w kocie mogłoby wtedy trafić w kołczan zamiast w tułów)

# stare id → (kraina, poziom, id przedmiotu szczebla w bronie_klas_sklep.json) — ustalenie Karola 18.12.2026
MAPA = collections.OrderedDict([
    # Wojownik, broń
    ("rycerz_miecz", ("las", 3, "kot_rycerz_targowy_miecz")),
    ("rycerz_las_miecz", ("las", 7, "kot_rycerz_mleczarz_miecz")),
    ("rycerz_bagno_miecz", ("bagno", 13, "bagno_miecz_z_huby")),
    ("rycerz_dzungla_miecz", ("dzungla", 23, "dzungla_ananasowy_miecz")),
    # Wojownik, tarcza (OffHand)
    ("rycerz_tarcza", ("las", 3, "tarcza_szalka_wagi")),
    ("rycerz_las_tarcza", ("las", 5, "tarcza_pokrywka_garnka")),
    ("rycerz_bagno_tarcza", ("bagno", 13, "tarcza_kapelusz_muchomora")),
    ("rycerz_dzungla_tarcza", ("dzungla", 21, "tarcza_parasol_plazowy")),
    # Zwiadowca — wszystko w slocie Weapon (łuki też, jak inne łuki w grze)
    ("zwiadowca_sztylet", ("las", 1, "zwiad_proca_z_galezi")),
    ("zwiadowca_luk", ("las", 3, "zwiad_luk_z_wieszaka")),
    ("zwiadowca_las_luk", ("las", 5, "zwiad_noz_do_masla")),
    ("zwiadowca_las_sztylet", ("las", 7, "zwiad_sztylet_z_szyszki")),
    ("zwiadowca_bagno_luk", ("bagno", 11, "bagno_proca_z_drewna")),
    ("zwiadowca_bagno_sztylet", ("bagno", 13, "bagno_trzcinowy_luk")),
    ("zwiadowca_dzungla_luk", ("dzungla", 21, "dzungla_luk_z_mapa")),
    ("zwiadowca_dzungla_sztylet", ("dzungla", 23, "dzungla_bananowy_luk")),
    # Mag
    ("kot_mag_kostur", ("las", 3, "mag_kostur_z_miotly")),
    ("kot_mag_las_kostur", ("las", 7, "mag_rozdzka_ze_swieczki")),
    ("kot_mag_bagno_kostur", ("bagno", 13, "bagno_kostur_zarodnikow")),
    ("kot_mag_dzungla_kostur", ("dzungla", 23, "dzungla_kokosowa_laska")),
])


class BladDanych(Exception):
    pass


def _json(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


def _lista(d):
    it = d["przedmioty"]
    return list(it.values()) if isinstance(it, dict) else list(it)


def nowe_id(stare):
    return PREFIKS + stare


def ikony():
    return _json(REJESTR_IKON).get("obrazy", {})


def _efekty(w):
    if not w.get("efekty_json"):
        return None
    ef = _json(os.path.join(REPO, w["efekty_json"]))
    ef = collections.OrderedDict(ef)
    ef["rzadkosc"] = "common"          # w pliku modelu „zestaw” — w grze to zwykła broń kuźni (tylko puls kryształu)
    return ef


def _kolczan(stare):
    p = os.path.join(WYNIK_BRONI, stare + "_kolczan.json")
    if not os.path.isfile(p):
        return None
    k = _json(p)
    return collections.OrderedDict([("model", stare + "_kolczan"), ("kosc", k["kosc"]), ("zaczep", k["zaczep"]),
                                    ("pos", list(k["pos"])), ("rot", list(k["rot"]))])


def wpisy():
    """Wpisy katalogu (format bronie_klas_sklep.json) dla 20 broni; sprawdza szczeble, sloty, klasy i pliki."""
    wd = _json(WDROZENIE)
    szczeble = {p["id"]: p for p in _lista(_json(KATALOG_SZCZEBLI))}
    stary = {p["id"]: p for p in _lista(_json(KATALOG_STARY))}
    rej = ikony()
    if set(MAPA) != set(wd):
        raise BladDanych("MAPA a stare_zestawy_wdrozenie.json: różne id (%s)" % sorted(set(MAPA) ^ set(wd)))
    w = []
    for stare, (kraina, poziom, szczebel) in MAPA.items():
        d, s, st = wd[stare], szczeble.get(szczebel), stary.get(stare)
        if s is None or st is None:
            raise BladDanych("%s: brak przedmiotu szczebla %s albo starego wpisu" % (stare, szczebel))
        slot = "OffHand" if d["slot"] == "OffHand" else "Weapon"
        if (s["klasa"], s["slot"], s["stopien"], s["poziom"]) != (d["klasa"], slot, kraina, poziom):
            raise BladDanych("%s: szczebel %s to %s/%s/%s Lv %s, oczekiwano %s/%s/%s Lv %s" % (
                stare, szczebel, s["klasa"], s["slot"], s["stopien"], s["poziom"], d["klasa"], slot, kraina, poziom))
        if s.get("rzadkosc") not in (None, "zwykly", "common"):
            raise BladDanych("%s: szczebel %s nie jest zwykły (%s)" % (stare, szczebel, s.get("rzadkosc")))
        if not os.path.isfile(os.path.join(WYNIK_BRONI, stare + ".glb")):
            raise BladDanych("%s: brak GLB (python -B swiat/postacie/bronie_gladkie_stare_zestawy.py)" % stare)
        obraz = (rej.get(stare) or {}).get("obraz")
        if not obraz:
            raise BladDanych("%s: brak ikony w %s" % (stare, os.path.relpath(REJESTR_IKON, REPO)))
        chwyt = d["chwyt"]["rodzaj"]
        lewa = chwyt in ("luk", "tarcza")
        i = nowe_id(stare)
        e = collections.OrderedDict([
            ("id", i), ("nazwa", st["nazwa"]), ("nazwa_en", d["nazwa"]),
            ("opis", "dawna broń zestawu %s z nowym gładkim modelem (bronie_gladkie_stare_zestawy.py); szczebel kuźni "
                     "jak %s (Karol 18.12.2026)" % (stare, szczebel)),
            ("klasa", d["klasa"]), ("stopien", kraina), ("nr_stopnia", s["nr_stopnia"]), ("slot", slot),
            ("sprzedawany", True), ("cena", s["cena"]), ("poziom", s["poziom"]), ("podstawowy", False),
            ("waga", s["waga"]), ("baza", dict(s["baza"])), ("krok", dict(s["krok"])), ("kategoria", "Weapons"),
            ("cialo", "dowolne"), ("klasy", [d["klasa"]]), ("czesc_od", None), ("ukrywa", []), ("zestaw", None),
            ("czesci", []), ("ikona", d["ikona"]), ("pula", s["pula"]), ("akcesorium", i), ("chwyt", chwyt),
            ("lapa", "lewa" if lewa else "prawa"), ("zaczep", "LeftGripAttachment" if lewa else "RightGripAttachment"),
            ("ikona_roblox", "rbxassetid://%s" % obraz), ("rodzaj", d["rodzaj"]),
            ("kot", {"zaczep": d["kot"]["zaczep"], "pos": list(d["kot"]["pos"]), "rot": list(d["kot"]["rot"])}),
            ("rzadkosc", "common"), ("set", None), ("kraina", kraina), ("stare_id", stare), ("szczebel", szczebel)])
        ef = _efekty(d)
        if ef:
            e["efekty"] = ef
        k = _kolczan(stare)
        if chwyt == "luk":
            if not k or not os.path.isfile(os.path.join(WYNIK_BRONI, stare + "_kolczan.glb")):
                raise BladDanych("%s: łuk bez kołczana (GLB albo _kolczan.json)" % stare)
            e["kolczan"] = k
        w.append(e)
    return w


def sprawdz_nazwy(w):
    """Nowe id i nazwy EN nie dublują innych przedmiotów gry (katalogi swiat/postacie/*sklep*.json); stare id tych
    broni (sklep_przedmioty.json) się nie liczą — nowe wpisy je zastępują."""
    import glob
    stare = {x["stare_id"] for x in w}
    zajete_id, nazwy = {}, {}
    for sc in glob.glob(os.path.join(TU, "*sklep*.json")):
        if os.path.abspath(sc) == os.path.abspath(KATALOG):
            continue
        try:
            d = _json(sc)
        except (ValueError, KeyError):
            continue
        if "przedmioty" not in d:
            continue
        for p in _lista(d):
            if not isinstance(p, dict) or not p.get("id") or p["id"] in stare:
                continue
            zajete_id[p["id"]] = os.path.basename(sc)
            for n in (p.get("nazwa_en"), p.get("nazwa")):
                if n:
                    nazwy.setdefault(n.strip().lower(), "%s:%s" % (os.path.basename(sc), p["id"]))
    bledy = []
    for x in w:
        if x["id"] in zajete_id:
            bledy.append("id %s już jest w %s" % (x["id"], zajete_id[x["id"]]))
        if x["nazwa_en"].strip().lower() in nazwy:
            bledy.append("nazwa %r już jest (%s)" % (x["nazwa_en"], nazwy[x["nazwa_en"].strip().lower()]))
    if len({x["nazwa_en"].lower() for x in w}) != len(w):
        bledy.append("nazwy EN powtarzają się w katalogu")
    if bledy:
        raise BladDanych("; ".join(bledy))


def zapisz():
    w = wpisy()
    sprawdz_nazwy(w)
    dane = collections.OrderedDict([
        ("status", "propozycja"), ("wersja", 1),
        ("zrodlo", "Karol 18.12.2026 („2. Tak” po pilocie): 20 starych broni zestawów z gładkimi modelami jako "
                   "przedmioty kuźni, szczeble jak zwykłe przedmioty krain"),
        ("uwaga", "WYGENEROWANE przez swiat/postacie/bronie_stare_zestawy_sklep.py — nie edytować ręcznie. Pula kuźni "
                  "(swiat/kuznia/dane.py → KATALOGI_BRONI_KUZNI); kowal tego katalogu nie czyta."),
        ("opis", "Stare bronie zestawów pod nowymi id klasyk_<stare id> (format bronie_klas_sklep.json)."),
        ("kontener", "ReplicatedStorage/BronieKlas"), ("przedmioty", w)])
    with open(KATALOG, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dane, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("zapisano:", os.path.relpath(KATALOG, REPO), len(w), "przedmiotów")


def luau():
    for x in wpisy():
        print('\t%s = "%s", -- %s' % (x["id"], x["ikona_roblox"], x["nazwa_en"]))


# ------------------------------------------------------------------------------------------------ Roblox
KOD_KOLCZANY = r'''
local HS = game:GetService("HttpService")
local P = HS:JSONDecode(__JSON__)
local k = game:GetService("ReplicatedStorage"):FindFirstChild("BronieKlas")
if not k or k:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera BronieKlas" end
game:GetService("ChangeHistoryService"):SetWaypoint("BronieKlas: przed (kołczany łuków)")
local w = {}
for _, q in P do
	local luk, tmp = k:FindFirstChild(q.luk), k:FindFirstChild(q.tmp)
	if not (luk and luk:IsA("Accessory") and luk:GetAttribute("Wygenerowane") == true) then
		table.insert(w, q.luk .. ": BRAK łuku")
		continue
	end
	local h = tmp and tmp:FindFirstChild("Handle")
	local z = h and h:FindFirstChild(q.zaczep)
	if not (tmp and tmp:GetAttribute("Wygenerowane") == true and h and h:IsA("BasePart") and z and z:IsA("Attachment")) then
		table.insert(w, q.luk .. ": BRAK kołczana " .. q.tmp)
		continue
	end
	local stary = luk:FindFirstChild("Kolczan")
	if stary then stary:Destroy() end
	z.Name = q.nowyZaczep
	h.Name = "Kolczan"
	-- położenie w akcesorium tylko na pokaz (scenka wykucia klonuje wszystkie części broni): obok łuku, lekko
	-- pochylony; na kocie kołczan idzie na plecy według zaczepu i atrybutów Kot*, nie według tego położenia
	local uch = luk:FindFirstChild("Handle")
	if uch and uch:IsA("BasePart") then
		h.CFrame = uch.CFrame * CFrame.new(uch.Size.X / 2 + h.Size.X / 2 + 0.25, -0.35, 0) * CFrame.Angles(0, 0, math.rad(-12))
	end
	h:SetAttribute("KotKosc", q.kosc)
	h:SetAttribute("KotZaczep", q.kotZaczep)
	h:SetAttribute("KotPos", q.pos)
	h:SetAttribute("KotRot", q.rot)
	h:SetAttribute("ZasobModelu", tmp:GetAttribute("ZasobModelu"))
	h.Parent = luk
	luk:SetAttribute("Kolczan", true)
	tmp:Destroy()
	table.insert(w, string.format("%s: Kolczan %.2f×%.2f×%.2f, zaczep %s", q.luk, h.Size.X, h.Size.Y, h.Size.Z,
		tostring(z.Position)))
end
game:GetService("ChangeHistoryService"):SetWaypoint("BronieKlas: po (kołczany łuków)")
return table.concat(w, "\n")
'''


def lista_roblox(tylko=None):
    """Wpisy dla bronie_klas_roblox.py (zamiast jego `bronie`): broń pod nowym id z GLB starego id; łuk ma po sobie
    wpis kołczana <id>_kolczan (tymczasowe akcesorium, scalane potem w część Kolczan łuku)."""
    from swiat.postacie import bronie_gladkie as BG
    w = []
    for b in wpisy():
        stare = b["stare_id"]
        e = {"id": b["id"], "nazwa": b["nazwa_en"], "klasa": b["klasa"], "chwyt": b["chwyt"], "klucz": None,
             "zestaw": False, "glb": os.path.join(WYNIK_BRONI, stare + ".glb"), "lapa": b["lapa"], "zaczep": b["zaczep"],
             "zrodlo": "swiat/postacie/bronie_stare_zestawy_sklep.py (model %s: bronie_gladkie_stare_zestawy.py)" % stare,
             "ikona": b["ikona_roblox"].replace("rbxassetid://", ""),
             "dodatki": {"Rodzaj": b["rodzaj"], "Rzadkosc": "common", "Kraina": b["kraina"], "Set": "", "StareId": stare},
             "cieciwa": BG.cieciwa(stare) if b["chwyt"] == "luk" else None}
        if b["slot"] == "OffHand":
            k = b["kot"]
            e["dodatki"].update({"Slot": "OffHand", "KotZaczep": k["zaczep"],
                                 "KotPos": ",".join(repr(float(x)) for x in k["pos"]),
                                 "KotRot": ",".join(repr(float(x)) for x in k["rot"])})
        if b.get("efekty"):
            e["glowna"], e["efekty"] = stare, b["efekty"]
        w.append(e)
        if b.get("kolczan"):
            k = b["kolczan"]
            w.append({"id": b["id"] + "_kolczan", "nazwa": b["nazwa_en"] + " (quiver)", "klasa": b["klasa"],
                      "chwyt": "kolczan", "klucz": None, "zestaw": False,
                      "glb": os.path.join(WYNIK_BRONI, k["model"] + ".glb"), "lapa": "plecy", "zaczep": k["zaczep"],
                      "zrodlo": "swiat/postacie/bronie_stare_zestawy_sklep.py (kołczan %s)" % stare, "ikona": "",
                      "dodatki": {"Rodzaj": "kolczan"}, "cieciwa": None, "kolczan_luku": b["id"], "kolczan_opis": k})
    if tylko:
        # łuk i jego kołczan zawsze razem (wstawienie łuku od nowa usuwa scaloną część Kolczan)
        chce = set(tylko)
        for x in w:
            if x.get("kolczan_luku") in chce or x["id"] in chce:
                chce.add(x["id"])
                chce.add(x.get("kolczan_luku") or x["id"])
        w = [x for x in w if x["id"] in chce]
    return w


def scal_kolczany(lista, studio=None):
    sys.path.insert(0, os.path.join(REPO, "tools"))
    from studio_mcp import StudioMCP, first_studio_id
    from swiat.postacie import bronie_klas_roblox as BKR
    P = []
    for x in lista:
        if not x.get("kolczan_luku"):
            continue
        k = x["kolczan_opis"]
        P.append({"luk": x["kolczan_luku"], "tmp": x["id"], "zaczep": x["zaczep"], "nowyZaczep": ZACZEP_KOLCZANA,
                  "kosc": k["kosc"], "kotZaczep": k["zaczep"], "pos": ",".join(repr(float(v)) for v in k["pos"]),
                  "rot": ",".join(repr(float(v)) for v in k["rot"])})
    if not P:
        return
    with StudioMCP(timeout=120) as s:
        sid = studio or first_studio_id(s)
        kod = BKR.NAGLOWEK + KOD_KOLCZANY.replace("__JSON__", json.dumps(json.dumps(P, ensure_ascii=False),
                                                                          ensure_ascii=False))
        r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=120)
        tekst = (r["text"] or "").strip().strip('"')
        print("kołczany:\n  " + tekst.replace("\\n", "\n  "))
        if r["is_error"] or tekst.startswith("STOP") or "BRAK" in tekst:
            sys.exit("kołczany: nie wszystkie scalone")


def roblox(argv):
    import argparse
    from swiat.postacie import bronie_klas_roblox as BKR
    ap = argparse.ArgumentParser()
    ap.add_argument("co", nargs="?", default="plan", choices=["plan", "wgraj", "wstaw", "sprawdz"])
    ap.add_argument("--tylko", default="")
    ap.add_argument("--studio", default=None)
    a = ap.parse_args(argv)
    tylko = [x for x in a.tylko.split(",") if x]
    lista = lista_roblox(tylko)
    BKR.bronie = lambda _tylko=None: lista            # bronie_klas_roblox.main woła bronie(tylko) — tu nasza lista
    sys.argv = ["bronie_klas_roblox.py", a.co] + (["--studio", a.studio] if a.studio else [])
    BKR.main()
    if a.co == "wstaw":
        scal_kolczany(lista, a.studio)


def main(argv):
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    co = argv[0] if argv else "zapisz"
    if co == "zapisz":
        zapisz()
    elif co == "sprawdz":
        w = wpisy()
        sprawdz_nazwy(w)
        for x in w:
            print("%-34s %-9s %-7s %-7s Lv %-2d %-28s %s%s" % (
                x["id"], x["klasa"], x["slot"], x["stopien"], x["poziom"], x["szczebel"], x["nazwa_en"],
                " + kołczan" if x.get("kolczan") else ""))
        print("OK:", len(w), "przedmiotów")
    elif co == "luau":
        luau()
    elif co == "roblox":
        roblox(argv[1:])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
