#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Łatka Workspace/MiasteczkoBazar w Roblox Studio — tylko części, które zmieniły się w czesci.json, plus materiały
własne (MaterialVariant) z bloku „tekstury”, bez pełnej przebudowy (ta kasuje kontener, a z nim ustawienia modeli grup,
np. ModelStreamingMode = Persistent bramy Leśnej z swiat/brama_klodka/przebuduj_brame.py).

    python -B swiat/miasteczko_bazar/lataka_studio.py --sucho     # bez Studio: co się zmieniło (grupy, materiały)
    python -B swiat/miasteczko_bazar/lataka_studio.py --sprawdz   # Studio, tylko odczyt: czy Studio = wersja bazowa
    python -B swiat/miasteczko_bazar/lataka_studio.py             # łatka (Studio w Edit), punkty ChangeHistory
    python -B swiat/miasteczko_bazar/lataka_studio.py --cofnij    # łatka odwrotna (z nowej wersji do bazowej)
    --baza <rew|plik>             wersja bazowa (domyślnie HEAD: git show <rew>:swiat/miasteczko_bazar/czesci.json;
                                  plik = kopia czesci.json wdrożonego poprzednią łatką)
    --bez-zapytan G[,G2]          grupy, których części dostają CanQuery = CanTouch = CanCollide = false (domyślnie
                                  Rekwizyty/Zielsko — 29.11.2026: kępki trawy; format części nie niesie CanQuery, a pełna
                                  przebudowa (tools/studio_buduj.py) go nie ustawia → po niej: --tylko-zapytania)
    --tylko-zapytania             tylko ten krok (bez łatki), np. po pełnej przebudowie miasteczka
    Blokada (1.12.2026, D-212 / pytanie 130): nowe części dostają Locked z tools/studio_buduj.PACZKA, a po łatce cały
    kontener — Locked = true (studio_buduj.BLOKADA), żeby klik w Studio nie zaznaczał klocków mapy. Sama blokada
    istniejącej mapy: python tools/studio_buduj.py swiat/miasteczko_bazar/czesci.json --zablokuj
    --baza-grupy G=<rew>[,G2=…]   grupa G stoi w Studio w innej wersji (np. Uliczka/Bruk=2e2d6168 — 29.11.2026 bruk
                                  w Studio był sprzed zmiany obrysu Bramy Leśnej)

Wzór: swiat/brama_klodka/przejscie_studio.py (29.11.2026). Różnica to multizbiory wierszy (grupa, kształt, położenie,
obrót, rozmiar, kolor, materiał, nazwa, cechy, NAZWA materiału własnego — nie numer, bo numery wariantów przesuwają się,
gdy dojdzie nowy). Zanim cokolwiek zmieni: każda usuwana część MUSI stać w Studio tak jak w wersji bazowej (nazwa, grupa,
położenie i rozmiar co do 0,02 st, kolor, materiał własny), a żadnej nowej jeszcze nie ma — inaczej czyjaś praca albo inna wersja mapy → STOP.
Materiały: wariant, którego definicja się zmieniła, musi w Studio odpowiadać wersji bazowej (ColorMap, StudsPerTile,
wzór) — wtedy dostaje nowe wartości; nowy wariant powstaje w MaterialService/<kontener> (atrybut Wygenerowane).
Warianty, których nikt już nie używa, zostają (pełna przebudowa je sprzątnie). Lighting nietknięty, nic nie zapisuje
ani nie publikuje.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from collections import Counter

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
MIEJSCE = 129485428021967
KORZEN = "MiasteczkoBazar"
PLIK = "swiat/miasteczko_bazar/czesci.json"
PACZKA_N = 250

SPRAWDZ = r'''
if game.PlaceId ~= __MIEJSCE__ then return "STOP: inne miejsce" end
if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play" end
local f = workspace:FindFirstChild("__KORZEN__")
if not f or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak Workspace/__KORZEN__ z atrybutem Wygenerowane" end
local USUN, DODAJ = __USUN__, __DODAJ__
local function znajdz(r, zajete)
	local cur = workspace
	for _, k in string.split(r[1], "/") do
		if k ~= "Workspace" then
			cur = cur and cur:FindFirstChild(k)
		end
	end
	if not cur then return nil end
	for _, d in cur:GetChildren() do
		if d:IsA("BasePart") and not zajete[d] and d.Name == r[2]
			and (d.Position - Vector3.new(r[3], r[4], r[5])).Magnitude < 0.02
			and (d.Size - Vector3.new(r[6], r[7], r[8])).Magnitude < 0.02
			and string.upper(d.Color:ToHex()) == r[9] and d.MaterialVariant == r[10] then
			return d
		end
	end
	return nil
end
local zajete, brak = {}, {}
for i, r in USUN do
	local d = znajdz(r, zajete)
	if d then zajete[d] = i else table.insert(brak, r[1] .. " | " .. r[2] .. string.format(" (%.2f, %.2f, %.2f)", r[3], r[4], r[5])) end
end
-- części do usunięcia nie liczą się jako „nowe już stoją” (30.11.2026: część, która zmienia tylko obrót, kształt albo
-- materiał, ma te same nazwę, położenie, rozmiar i kolor co jej stara wersja — bez tego fałszywy STOP)
local zajeteN, nowe = table.clone(zajete), 0
for _, r in DODAJ do
	local d = znajdz(r, zajeteN)
	if d then zajeteN[d] = true; nowe += 1 end
end
local wynik = string.format("usuwane: %d/%d w Studio, nowe już stoją: %d/%d", #USUN - #brak, #USUN, nowe, #DODAJ)
	.. (#brak > 0 and ("\nBRAK: " .. table.concat(brak, "\nBRAK: ", 1, math.min(#brak, 12))) or "")
if __USUWAJ__ then
	if #brak > 0 or nowe > 0 then return "STOP: Studio różni się od wersji bazowej — bez zmian\n" .. wynik end
	for d in zajete do d:Destroy() end
	return "USUNIĘTO " .. tostring(#USUN)
end
return wynik
'''

WARIANTY = r'''
local MS = game:GetService("MaterialService")
local K = "__KONTENER__"
local ZMIANY = __ZMIANY__   -- {nazwa, stara definicja albo false, nowa definicja}
local ROB = __ROB__
local mf = MS:FindFirstChild(K)
if mf and mf:GetAttribute("Wygenerowane") ~= true then return "STOP: MaterialService/" .. K .. " bez atrybutu Wygenerowane" end
if not mf then return "STOP: brak MaterialService/" .. K .. " (najpierw pełna budowa miasteczka)" end
local function zgodny(v, d)
	return v:IsA("MaterialVariant") and v.ColorMap == d[3] and math.abs(v.StudsPerTile - d[4]) < 1e-3
		and v.MaterialPattern == Enum.MaterialPattern[d[5]] and v.BaseMaterial == Enum.Material[d[2]]
end
local log = {}
for _, z in ZMIANY do
	local v = mf:FindFirstChild(z[1])
	local nowa = z[3]
	if v and zgodny(v, nowa) then
		table.insert(log, z[1] .. ": już jest")
	elseif v and z[2] and not zgodny(v, z[2]) then
		return "STOP: " .. z[1] .. " w Studio ≠ wersja bazowa (czyjaś zmiana?)"
	elseif v and not z[2] then
		return "STOP: " .. z[1] .. " już jest w Studio, a w wersji bazowej go nie ma"
	elseif ROB then
		if not v then
			v = Instance.new("MaterialVariant")
			v.Name = nowa[1]
		end
		v.BaseMaterial = Enum.Material[nowa[2]]
		v.ColorMap = nowa[3]
		v.StudsPerTile = nowa[4]
		v.MaterialPattern = Enum.MaterialPattern[nowa[5]]
		v.Parent = mf
		table.insert(log, z[1] .. (z[2] and ": zmieniony" or ": dodany"))
	else
		table.insert(log, z[1] .. (z[2] and ": do zmiany" or ": do dodania"))
	end
end
return table.concat(log, ", ")
'''

NISKI_DETAL = r'''
local f = workspace:FindFirstChild("__KORZEN__")
local n = 0
for _, sciezka in __GRUPY__ do
	local cur = f
	for _, k in string.split(sciezka, "/") do cur = cur and cur:FindFirstChild(k) end
	if cur then
		local lista = cur:GetDescendants()
		table.insert(lista, cur)
		for _, m in lista do
			if m:IsA("Model") and m.LevelOfDetail ~= Enum.ModelLevelOfDetail.StreamingMesh then
				m.LevelOfDetail = Enum.ModelLevelOfDetail.StreamingMesh
				n += 1
			end
		end
	end
end
return "modeli ustawionych: " .. n
'''

BEZ_ZAPYTAN = r'''
local f = workspace:FindFirstChild("__KORZEN__")
local n, razem = 0, 0
for _, sciezka in __GRUPY__ do
	local cur = f
	for _, k in string.split(sciezka, "/") do cur = cur and cur:FindFirstChild(k) end
	if cur then
		for _, d in cur:GetDescendants() do
			if d:IsA("BasePart") then
				razem += 1
				if d.CanQuery or d.CanTouch or d.CanCollide then
					d.CanQuery = false
					d.CanTouch = false
					d.CanCollide = false
					n += 1
				end
			end
		end
	end
end
return "części bez zapytań, dotyku i kolizji: " .. n .. " z " .. razem
'''

PUNKT = r'''
if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play" end
game:GetService("ChangeHistoryService"):SetWaypoint("__OPIS__")
return "OK"
'''


def git_json(rew, sciezka=PLIK):
    """czesci.json z rewizji git albo z pliku (np. kopia wersji wdrożonej poprzednią łatką)."""
    if os.path.isfile(rew):
        with open(rew, encoding="utf-8") as f:
            return json.load(f)
    t = subprocess.run(["git", "show", "%s:%s" % (rew, sciezka)], cwd=REPO, capture_output=True)
    if t.returncode:
        sys.exit("BŁĄD: git show %s:%s — %s" % (rew, sciezka, t.stderr.decode("utf-8", "replace")[:300]))
    return json.loads(t.stdout.decode("utf-8"))


def wiersze(d, tylko=None, bez=()):
    """Wiersze części jako tekst JSON z grupą po nazwie i NAZWĄ materiału własnego na końcu."""
    G = d["grupy"]
    tk = d.get("tekstury") or {}
    defs, tkc = tk.get("definicje") or [], tk.get("czesci")
    out = []
    for i, c in enumerate(d["czesci"]):
        g = G[c[1]]
        if (tylko is not None and g not in tylko) or g in bez:
            continue
        r = list(c)
        r[1] = g
        r.append(defs[tkc[i] - 1][0] if tkc and tkc[i] else "")
        out.append(json.dumps(r, ensure_ascii=False))
    return out


def klucz(r):
    """[grupa, nazwa, x, y, z, sx, sy, sz, kolor, materiał własny] — część w Studio musi się zgadzać we wszystkim
    (sama geometria nie wystarczy: zmiana koloru albo tekstury zostawia część w tym samym miejscu)."""
    return [r[1], r[14], r[2], r[3], r[4], r[8], r[9], r[10], r[11].upper(), r[-1]]


def do_budowy(r, d, idx):
    """Wiersz w formacie tools/studio_buduj.PACZKA: grupa jako indeks w d["grupy"], kolizja, cień, numer wariantu."""
    w = list(r[:15])
    w[1] = d["grupy"].index(r[1])
    fl = int(r[15]) if len(r) > 16 else 0
    w += [0 if fl & 1 else 1, 0 if fl & 2 else 1, idx.get(r[-1], 0)]
    return w


def tylko_zapytania(a):
    """Samo CanQuery = false w grupach `--bez-zapytan` (np. po pełnej przebudowie); Studio w Edit, punkty ChangeHistory."""
    sys.path.insert(0, os.path.join(REPO, "tools"))
    sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki_roblox"))
    import studio_buduj as SB  # noqa: E402
    from cel_studio import wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    grupy = [g.strip() for g in a.bez_zapytan.split(",") if g.strip()]
    if not grupy:
        sys.exit("BŁĄD: --bez-zapytan jest puste")
    try:
        with StudioMCP() as s:
            s.studios(wait=15)
            sid = wybierz_studio(s, a.studio)
            for kod in (PUNKT.replace("__OPIS__", "Miasteczko: przed ustawieniem CanQuery zielska"),
                        BEZ_ZAPYTAN.replace("__KORZEN__", KORZEN).replace("__GRUPY__", SB.luau(grupy)),
                        PUNKT.replace("__OPIS__", "Miasteczko: po ustawieniu CanQuery zielska")):
                r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=300)
                if r["is_error"]:
                    raise StudioError(r["text"][:3000])
                if r["text"].strip().startswith("STOP"):
                    sys.exit(r["text"].strip())
                print("  %s" % r["text"].strip())
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Łatka Workspace/MiasteczkoBazar w Studio (tylko zmienione części)")
    ap.add_argument("--sucho", action="store_true")
    ap.add_argument("--sprawdz", action="store_true")
    ap.add_argument("--cofnij", action="store_true")
    ap.add_argument("--baza", default="HEAD")
    ap.add_argument("--baza-grupy", default="")
    ap.add_argument("--studio", default=None)
    ap.add_argument("--bez-zapytan", default="Rekwizyty/Zielsko",
                    help="grupy (przecinek), których części dostają CanQuery/CanTouch/CanCollide = false; pusty = nic")
    ap.add_argument("--tylko-zapytania", action="store_true",
                    help="tylko ustaw CanQuery = false w grupach z --bez-zapytan (bez łatki części)")
    ap.add_argument("--niski-detal", default="Tlo/Miasto",
                    help="grupy (przecinek), których modele dostają LevelOfDetail = StreamingMesh (tło widoczne z daleka "
                         "także poza promieniem streamingu, jako uproszczona bryła); pusty = nic")
    a = ap.parse_args()
    if a.tylko_zapytania:
        return tylko_zapytania(a)
    with open(os.path.join(REPO, PLIK), encoding="utf-8") as f:
        nowy = json.load(f)
    stary = git_json(a.baza)
    pref = "Workspace/" + KORZEN + "/"
    inne = {}
    for wpis in filter(None, a.baza_grupy.split(",")):
        g, rew = wpis.split("=")
        inne.setdefault(rew.strip(), set()).add(pref + g.strip())
    w_stare = wiersze(stary, bez=set().union(*inne.values()) if inne else ())
    for rew, grupy in inne.items():
        w_stare += wiersze(git_json(rew), tylko=grupy)
    w_nowe = wiersze(nowy)
    A, B = Counter(w_stare), Counter(w_nowe)
    usun, dodaj = [json.loads(x) for x in (A - B).elements()], [json.loads(x) for x in (B - A).elements()]
    d_st = {x[0]: x for x in (stary.get("tekstury") or {}).get("definicje") or []}
    d_nw = {x[0]: x for x in (nowy.get("tekstury") or {}).get("definicje") or []}
    if a.cofnij:
        usun, dodaj, nowy, d_st, d_nw = dodaj, usun, stary, d_nw, d_st
    zmiany = [[n, d_st.get(n) or False, d] for n, d in sorted(d_nw.items()) if d_st.get(n) != d]
    grupy = Counter(r[1][len(pref):] for r in usun + dodaj)
    print("%s: usuwane %d, nowe %d — grupy: %s" % (KORZEN, len(usun), len(dodaj),
                                                    ", ".join("%s %d" % kv for kv in sorted(grupy.items()))))
    print("materiały własne: %s" % (", ".join("%s (%s)" % (z[0], "zmiana" if z[1] else "nowy") for z in zmiany) or "bez zmian"))
    if a.sucho or not (usun or dodaj or zmiany):
        return
    sys.path.insert(0, os.path.join(REPO, "tools"))
    sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki_roblox"))
    import studio_buduj as SB  # noqa: E402
    from cel_studio import MIEJSCE as MIEJSCE_GRY, wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    if MIEJSCE_GRY != MIEJSCE:
        sys.exit("BŁĄD: placeId w cel_studio.py ≠ %s" % MIEJSCE)
    tk = nowy.get("tekstury") or {}
    defs = tk.get("definicje") or []
    idx = {x[0]: i + 1 for i, x in enumerate(defs)}
    try:
        with StudioMCP() as s:
            s.studios(wait=15)
            sid = wybierz_studio(s, a.studio)

            def wykonaj(kod):
                r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=300)
                if r["is_error"]:
                    raise StudioError(r["text"][:3000])
                w = r["text"].strip()
                if w.startswith("STOP"):
                    sys.exit(w)
                return w

            kod_w = (WARIANTY.replace("__KONTENER__", tk.get("kontener", "")).replace("__ZMIANY__", SB.luau(zmiany)))
            if zmiany:
                print("  materiały — %s" % wykonaj(kod_w.replace("__ROB__", "false")))
            kod = (SPRAWDZ.replace("__MIEJSCE__", str(MIEJSCE)).replace("__KORZEN__", KORZEN)
                   .replace("__USUN__", SB.luau([klucz(r) for r in usun]))
                   .replace("__DODAJ__", SB.luau([klucz(r) for r in dodaj])))
            w = wykonaj(kod.replace("__USUWAJ__", "false"))
            print("  części — %s" % w)
            stoja = int(w.split("usuwane: ")[1].split("/")[0])
            nowe_stoja = int(w.split("już stoją: ")[1].split("/")[0])
            if stoja == 0 and nowe_stoja == len(dodaj) and (usun or dodaj):
                print("  części: już zastosowane")
                usun, dodaj = [], []
            elif stoja != len(usun) or nowe_stoja:
                sys.exit("STOP: %s w Studio różni się od wersji bazowej (%s) — nie nadpisuję (czyjaś praca albo inna "
                         "wersja mapy)" % (KORZEN, a.baza))
            if a.sprawdz:
                return
            t0 = time.time()
            wykonaj(PUNKT.replace("__OPIS__", "Miasteczko: przed łatką wyglądu (%s)" % KORZEN))
            if zmiany:
                print("  materiały: %s" % wykonaj(kod_w.replace("__ROB__", "true")))
            n_us = wykonaj(kod.replace("__USUWAJ__", "true")) if usun else "0"
            wsp = (SB.WSPOLNE.replace("__GRUPY__", SB.luau(nowy["grupy"])).replace("__MATERIALY__", SB.luau(nowy["materialy"]))
                   .replace("__WARIANTY__", SB.luau(defs) if defs else "{}"))
            n_do = 0
            for k in range(0, len(dodaj), PACZKA_N):
                n_do += int(wykonaj(wsp + SB.PACZKA.replace("__DANE__", SB.luau([do_budowy(r, nowy, idx)
                                                                                for r in dodaj[k:k + PACZKA_N]]))))
            if a.niski_detal:
                print("  niski detal: %s" % wykonaj(NISKI_DETAL.replace("__KORZEN__", KORZEN).replace(
                    "__GRUPY__", SB.luau([g.strip() for g in a.niski_detal.split(",") if g.strip()]))))
            if a.bez_zapytan:
                print("  zielsko: %s" % wykonaj(BEZ_ZAPYTAN.replace("__KORZEN__", KORZEN).replace(
                    "__GRUPY__", SB.luau([g.strip() for g in a.bez_zapytan.split(",") if g.strip()]))))
            print("  blokada: %s" % wykonaj(SB.BLOKADA.replace("__KORZEN__", KORZEN)))
            wykonaj(PUNKT.replace("__OPIS__", "Miasteczko: po łatce wyglądu (%s)" % KORZEN))
            print("  %s: usunięto %s, dodano %d (%.1f s)" % (KORZEN, n_us, n_do, time.time() - t0))
            w = wykonaj(SPRAWDZ.replace("__MIEJSCE__", str(MIEJSCE)).replace("__KORZEN__", KORZEN)
                        .replace("__USUN__", "{}").replace("__DODAJ__", SB.luau([klucz(r) for r in dodaj]))
                        .replace("__USUWAJ__", "false"))
            print("  po łatce — %s" % w)
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
