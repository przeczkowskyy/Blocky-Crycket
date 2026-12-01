#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Buduje w Roblox Studio scenę z klocków zapisaną w `czesci.json` (format panelu: panel/README.md).

    python tools/studio_buduj.py swiat/demo_lesna_baza/czesci.json            # buduje / odbudowuje kontener
    python tools/studio_buduj.py swiat/demo_lesna_baza/czesci.json --sucho    # tylko pokaż, co by zrobił
    python tools/studio_buduj.py swiat/demo_lesna_baza/czesci.json --usun     # usuń wygenerowany kontener

Zasady bezpieczeństwa (wspólne miejsce Team Create):
- wszystko trafia do JEDNEGO kontenera (drugi człon ścieżki grupy, np. Workspace/DemoLesnaBaza); nic poza nim nie jest
  zmieniane ani usuwane;
- kontener ma atrybut `Wygenerowane = true`; odbudowa usuwa TYLKO kontener z tym atrybutem — jeśli pod tą nazwą jest
  coś cudzego, skrypt przerywa;
- przed i po budowie stawiany jest punkt historii (ChangeHistoryService) — całość cofa się jednym Ctrl+Z;
- skrypt niczego nie publikuje i nie zapisuje miejsca.
Części: Anchored, bez CanTouch, Locked (1.12.2026, D-212 / pytanie 130: klik w Studio nie zaznacza i nie przesuwa
klocków mapy — „zniknął sklep magiczny” 29.11; skrypty dalej je zmieniają); liście, kwiaty, dym, ogień i woda bez kolizji.
    python tools/studio_buduj.py <czesci.json> --zablokuj   # tylko Locked = true na częściach istniejącego kontenera
                                                            # (mapy zbudowane przed 1.12.2026), bez przebudowy
Tekstury (opcjonalnie, blok „tekstury” w czesci.json — np. swiat/miasteczko_bazar/tekstury.py): materiały własne
(MaterialVariant) w JEDNYM folderze MaterialService/<kontener> z atrybutem Wygenerowane (odbudowywany razem ze sceną;
cudzego folderu o tej nazwie skrypt nie rusza) i Material + MaterialVariant ustawiane częściom w tej samej paczce.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio_mcp import StudioMCP, StudioError, first_studio_id  # noqa: E402

BEZ_KOLIZJI = ("korona", "igły", "Krzak", "Kwiat", "Grzyb", "Dym", "Tatarak", "Lilia", "Ogień", "ogień", "woda", "tafla", "wir",
               "Łata trawy", "kropka", "Zlecenie", "łańcuch", "lina", "runa", "Kryształ", "światło", "Lampa", "markiza", "baner")
BEZ_CIENIA = ("Kwiat", "Łata trawy", "Droga", "Bruk", "kropka", "Dym", "woda", "tafla", "wir", "Zlecenie", "runa", "podkład")

WSPOLNE = r'''
local G = __GRUPY__
local M = __MATERIALY__
local W = __WARIANTY__
local cache = {}
local function grupa(i)
	local m = cache[i]
	if m then return m end
	local path = string.split(G[i], "/")
	local cur = workspace
	for k = 2, #path do
		local nxt = cur:FindFirstChild(path[k])
		if not nxt then
			nxt = Instance.new(k == #path and "Model" or "Folder")
			nxt.Name = path[k]
			nxt.Parent = cur
		end
		cur = nxt
	end
	cache[i] = cur
	return cur
end
'''

START = r'''
local CH = game:GetService("ChangeHistoryService")
local MS = game:GetService("MaterialService")
local nazwa = "__KORZEN__"
local TK = __TEKSTURY__
local stary = workspace:FindFirstChild(nazwa)
if stary and stary:GetAttribute("Wygenerowane") ~= true then
	return "STOP: w Workspace jest już obiekt '" .. nazwa .. "' bez atrybutu Wygenerowane — nie ruszam cudzej pracy"
end
local staryMS = TK and MS:FindFirstChild(TK.kontener)
if staryMS and staryMS:GetAttribute("Wygenerowane") ~= true then
	return "STOP: w MaterialService jest już '" .. TK.kontener .. "' bez atrybutu Wygenerowane — nie ruszam cudzej pracy"
end
if stary then
	CH:SetWaypoint("Panel: przed usunięciem " .. nazwa)
	stary:Destroy()
end
if staryMS then staryMS:Destroy() end
if __USUN__ then
	CH:SetWaypoint("Panel: usunięto " .. nazwa)
	return "USUNIETO"
end
CH:SetWaypoint("Panel: przed budową " .. nazwa)
if TK then
	local mf = Instance.new("Folder")
	mf.Name = TK.kontener
	mf:SetAttribute("Wygenerowane", true)
	mf:SetAttribute("Zrodlo", "__ZRODLO__")
	for _, d in TK.definicje do
		local v = Instance.new("MaterialVariant")
		v.Name = d[1]
		v.BaseMaterial = Enum.Material[d[2]]
		v.ColorMap = d[3]
		v.StudsPerTile = d[4]
		v.MaterialPattern = Enum.MaterialPattern[d[5]]
		v.Parent = mf
	end
	mf.Parent = MS
end
local f = Instance.new("Folder")
f.Name = nazwa
f:SetAttribute("Wygenerowane", true)
f:SetAttribute("Zrodlo", "__ZRODLO__")
f:SetAttribute("Zbudowano", "__CZAS__")
f.Parent = workspace
return "OK"
'''

PACZKA = r'''
local D = __DANE__
local n = 0
for _, c in D do
	local ks = c[1]
	local p
	if ks == 3 then
		p = Instance.new("WedgePart")
	elseif ks == 4 then
		p = Instance.new("CornerWedgePart")
	else
		p = Instance.new("Part")
		p.Shape = if ks == 1 then Enum.PartType.Ball elseif ks == 2 then Enum.PartType.Cylinder else Enum.PartType.Block
	end
	p.Name = c[15]
	p.Anchored = true
	p.Size = Vector3.new(c[9], c[10], c[11])
	p.CFrame = CFrame.new(c[3], c[4], c[5]) * CFrame.fromOrientation(c[6], c[7], c[8])
	p.Color = Color3.fromHex(c[12])
	p.Material = Enum.Material[M[c[13] + 1]]
	p.Transparency = c[14]
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.CanTouch = false
	p.Locked = true
	p.CanCollide = c[16] == 1
	p.CastShadow = c[17] == 1
	local w = c[18] and W[c[18]]
	if w then
		p.Material = Enum.Material[w[2]]
		p.MaterialVariant = w[1]
	end
	p.Parent = grupa(c[2] + 1)
	n += 1
end
return n
'''

# Locked = true na wszystkich częściach istniejącego kontenera (Wygenerowane) — paczkami, z punktami historii
BLOKADA = r'''
local f = workspace:FindFirstChild("__KORZEN__")
if not f then return "STOP: brak Workspace/__KORZEN__" end
if f:GetAttribute("Wygenerowane") ~= true then return "STOP: Workspace/__KORZEN__ bez atrybutu Wygenerowane — nie ruszam cudzej pracy" end
local CH = game:GetService("ChangeHistoryService")
CH:SetWaypoint("Blokada: przed __KORZEN__")
local n, juz = 0, 0
for i, d in f:GetDescendants() do
	if d:IsA("BasePart") then
		if d.Locked then juz += 1 else d.Locked = true n += 1 end
	end
	if i % 2000 == 0 then task.wait() end
end
CH:SetWaypoint("Blokada: po __KORZEN__")
return "zablokowano " .. n .. ", już zablokowanych " .. juz
'''

KONIEC = r'''
local f = workspace:FindFirstChild("__KORZEN__")
local n = 0
local obrysow = 0
local tekstur = 0
if f then
	for _, d in f:GetDescendants() do
		if d:IsA("BasePart") then
			n += 1
			if d.MaterialVariant ~= "" then tekstur += 1 end
		end
	end
	for _, sciezka in __OBRYSY__ do
		local path = string.split(sciezka, "/")
		local cur = workspace
		for k = 2, #path do
			cur = cur and cur:FindFirstChild(path[k])
		end
		if cur and cur:IsDescendantOf(f) then
			local h = Instance.new("Highlight")
			h.Name = "ObrysKomiksowy"
			h.FillTransparency = 1
			h.OutlineColor = Color3.fromRGB(24, 20, 18)
			h.OutlineTransparency = 0
			h.DepthMode = Enum.HighlightDepthMode.Occluded
			h.Adornee = cur
			h.Parent = cur
			obrysow += 1
		end
	end
end
game:GetService("ChangeHistoryService"):SetWaypoint("Panel: zbudowano __KORZEN__")
return n .. " części, obrysów: " .. obrysow .. (tekstur > 0 and (", z materiałem własnym: " .. tekstur) or "")
'''


def luau(v):
    """Wartość Pythona jako literał Luau."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, (list, tuple)):
        return "{" + ",".join(luau(x) for x in v) + "}"
    raise TypeError(type(v))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Buduje scenę z czesci.json w Roblox Studio")
    ap.add_argument("plik")
    ap.add_argument("--paczka", type=int, default=150)
    ap.add_argument("--sucho", action="store_true")
    ap.add_argument("--usun", action="store_true")
    ap.add_argument("--zablokuj", action="store_true",
                    help="tylko Locked = true na częściach istniejącego kontenera (bez przebudowy)")
    ap.add_argument("--obrysy", action="store_true",
                    help="dodaj komiksowy obrys sylwetki (Highlight) grupom z listy „obrysy” w pliku; limit silnika: 31 naraz")
    ap.add_argument("--czekaj", type=float, default=0,
                    help="opcjonalnie: gdy ktoś inny ma Studio w trybie Play, czekaj do N minut i ponawiaj paczkę (domyślnie 0 = przerwij)")
    a = ap.parse_args()
    with open(a.plik, encoding="utf-8") as f:
        d = json.load(f)
    grupy, materialy, czesci = d["grupy"], d["materialy"], d["czesci"]
    korzenie = {g.split("/")[1] for g in grupy if g.startswith("Workspace/") and g.count("/") >= 1}
    if len(korzenie) != 1:
        sys.exit("Wszystkie grupy muszą leżeć w jednym kontenerze Workspace/<Nazwa>/… (jest: %s)" % sorted(korzenie))
    korzen = korzenie.pop()
    jest_v2 = d.get("generator") == "biblioteka-v2" or "obrysy" in d or any(len(c) > 15 for c in czesci)   # v2: cechy w 16. polu
    print("Kontener: Workspace/%s · części: %d · grup: %d · materiały: %s" % (korzen, len(czesci), len(grupy), ", ".join(materialy)))
    if a.sucho:
        return
    tk = d.get("tekstury")
    if tk and len(tk.get("czesci", [])) != len(czesci):
        sys.exit("Blok „tekstury” nie pasuje do części (%d ≠ %d) — uruchom generator jeszcze raz" % (len(tk["czesci"]), len(czesci)))
    if tk and not tk.get("definicje"):
        tk = None
    if tk:
        print("Tekstury: %d materiałów własnych w MaterialService/%s, %d części" % (
            len(tk["definicje"]), tk["kontener"], sum(1 for x in tk["czesci"] if x)))
    wspolne = (WSPOLNE.replace("__GRUPY__", luau(grupy)).replace("__MATERIALY__", luau(materialy))
               .replace("__WARIANTY__", luau(tk["definicje"]) if tk else "{}"))
    zrodlo = os.path.relpath(os.path.abspath(a.plik), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/")
    try:
        with StudioMCP() as s:
            sid = first_studio_id(s)
            if not sid:
                sys.exit("Roblox Studio nie jest podłączone (Assistant → Manage MCP Servers → Enable Studio as MCP server).")

            def wykonaj(kod):
                koniec = time.time() + 60 * a.czekaj
                while True:
                    r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=180)
                    if r["is_error"] and a.czekaj > 0 and "Play mode" in r["text"] and time.time() < koniec:
                        print("  (Studio w trybie Play — czekam 30 s i ponawiam tę samą paczkę)", flush=True)
                        time.sleep(30)                 # paczka w Play nie wykonała się wcale, więc ponowienie jest bezpieczne
                        continue
                    if r["is_error"]:
                        raise StudioError(r["text"])
                    return r["text"].strip()

            if a.zablokuj:
                print("blokada:", wykonaj(BLOKADA.replace("__KORZEN__", korzen)))
                return
            tk_luau = ("{kontener=%s, definicje=%s}" % (luau(tk["kontener"]), luau(tk["definicje"]))) if tk else "nil"
            kod = (START.replace("__TEKSTURY__", tk_luau).replace("__KORZEN__", korzen).replace("__USUN__", "true" if a.usun else "false")
                   .replace("__ZRODLO__", zrodlo).replace("__CZAS__", time.strftime("%Y-%m-%dT%H:%M:%S")))
            wynik = wykonaj(kod)
            print("start:", wynik)
            if a.usun or not wynik.endswith("OK"):
                return
            t0 = time.time()
            razem = 0
            for i in range(0, len(czesci), a.paczka):
                paczka = []
                for c in czesci[i:i + a.paczka]:
                    nazwa = c[14]
                    if len(c) > 15:                            # v2: cechy zapisane w pliku (1 = bez kolizji, 2 = bez cienia)
                        kolizja, cien = (0 if int(c[15]) & 1 else 1), (0 if int(c[15]) & 2 else 1)
                    elif jest_v2:
                        kolizja, cien = 1, 1
                    else:                                      # v1: po słowach w nazwie części
                        kolizja = 0 if any(k in nazwa for k in BEZ_KOLIZJI) else 1
                        cien = 0 if any(k in nazwa for k in BEZ_CIENIA) else 1
                    wiersz = list(c[:15]) + [kolizja, cien]
                    if tk:
                        wiersz.append(int(tk["czesci"][i + len(paczka)]))
                    paczka.append(wiersz)
                n = wykonaj(wspolne + PACZKA.replace("__DANE__", luau(paczka)))
                razem += int(float(n))
                print("  %5d / %d" % (razem, len(czesci)), flush=True)
            obrysy = [g for g in d.get("obrysy") or [] if isinstance(g, str)][:31] if a.obrysy else []
            n = wykonaj(KONIEC.replace("__KORZEN__", korzen).replace("__OBRYSY__", luau(obrysy)))
            print("gotowe: w Studio jest %s w Workspace/%s (%.0f s)" % (n, korzen, time.time() - t0))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
