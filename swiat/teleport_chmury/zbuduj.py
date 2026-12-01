#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Teleport przez chmury i makieta pasa krain — budowa kontenera Workspace/TeleportChmury w Roblox Studio.

    python -B swiat/teleport_chmury/zbuduj.py --sucho     # bez Studio: dane, Dane.luau, makieta, kontrola Luau, plan
    python -B swiat/teleport_chmury/zbuduj.py             # buduje / odbudowuje kontener (Studio w trybie Edit)
    python -B swiat/teleport_chmury/zbuduj.py --skrypty   # tylko Dane + dwa skrypty do istniejącego kontenera
    python -B swiat/teleport_chmury/zbuduj.py --usun      # usuwa Workspace/TeleportChmury
    python -B swiat/teleport_chmury/zbuduj.py --studio <studio_id>   # gdy otwartych jest kilka okien Studio

Co powstaje (tylko w Workspace/TeleportChmury z atrybutem Wygenerowane = true):
  Dane               ModuleScript — wygenerowany z krainy.json (zrodla/Dane.luau, nie edytować ręcznie)
  SerwerTeleportu    Script, RunContext = Server (zrodla/SerwerTeleportu.server.luau)
  KlientTeleportu    Script, RunContext = Client (zrodla/KlientTeleportu.client.luau)
  Zdalne/Teleport    RemoteFunction (klient → serwer: "stan", "przenies")
  Otworz             BindableEvent — uchwyt dla przycisku TELEPORT w HUD (klient: Otworz:Fire())
  Sygnaly/SterowanieSerwera, Sygnaly/SterowanieKlienta   BindableFunction — haczyki testowe
  Makieta            Model (ModelStreamingMode = Persistent, bez kolizji): Krainy/<id> (płytka, akcent, tabliczka,
                     kłódka), Chmury (morze i kłęby), Wskaznik (złota strzałka), Pinezka (chorągiewka „tu jesteś”)

Zasady (wspólne miejsce Team Create, PlaceId gry): okno wybiera swiat/test_walki_roblox/cel_studio.py; każdy
wysyłany kod sprawdza game.PlaceId i tryb Edit; ruszany jest tylko własny kontener (cudzy obiekt o tej nazwie
bez atrybutu → STOP); punkty historii przed i po; nic nie jest zapisywane ani publikowane; oświetlenia miejsca
budowa tylko CZYTA (kierunek słońca → obrót makiety). --sucho nie importuje studio_mcp ani cel_studio.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
import importlib.util as _ilu  # noqa: E402 — --publikacja: wersja do wydania (tools/publikacja_bc.py)
_spec = _ilu.spec_from_file_location("publikacja_bc", os.path.join(REPO, "tools", "publikacja_bc.py"))
PUB = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(PUB)
if TU not in sys.path:
    sys.path.insert(0, TU)
import makieta  # noqa: E402

DANE_JSON = os.path.join(TU, "krainy.json")
PLAN_PASA = os.path.join(REPO, "swiat", "las_pas", "krotki", "plan_pasa.json")   # krótki pas gry (D-096)
ZNACZNIKI_BAZARU = os.path.join(REPO, "swiat", "miasteczko_bazar", "znaczniki.json")   # start bazaru = start gry (26.11.2026)
ZRODLA = os.path.join(TU, "zrodla")
DANE_LUAU = os.path.join(ZRODLA, "Dane.luau")
STRAZNIK = 'if not game:GetService("RunService"):IsStudio() then'
LIMIT_ZRODLA = 199000
PARTIA = 110  # części na jedno wywołanie execute_luau

SKRYPTY = [  # (plik, klasa, nazwa w kontenerze, RunContext)
    ("Dane.luau", "ModuleScript", "Dane", None),
    ("SerwerTeleportu.server.luau", "Script", "SerwerTeleportu", "Server"),
    ("KlientTeleportu.client.luau", "Script", "KlientTeleportu", "Client"),
    ("KlientPortalu.client.luau", "Script", "KlientPortalu", "Client"),   # 1.12.2026: gniazdo gemu, banery, scenka
]

NAGLOWEK_MIEJSCA = ('if game.PlaceId ~= __MIEJSCE__ then return "STOP: inne miejsce (PlaceId " .. tostring(game.PlaceId) .. ")" end\n'
                    'if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play — buduję tylko w trybie Edit" end\n')

START = r'''
local CH = game:GetService("ChangeHistoryService")
local nazwa = "__KONTENER__"
local stare = {}
for _, d in workspace:GetChildren() do
	if d.Name == nazwa then
		if d:GetAttribute("Wygenerowane") ~= true then
			return "STOP: w Workspace jest obiekt '" .. nazwa .. "' bez atrybutu Wygenerowane — nie ruszam cudzej pracy"
		end
		table.insert(stare, d)
	end
end
if __USUN__ then
	if #stare == 0 then
		return "USUNIETO (kontenera nie było)"
	end
	CH:SetWaypoint(nazwa .. ": przed usunięciem")
	for _, d in stare do d:Destroy() end
	CH:SetWaypoint(nazwa .. ": usunięto")
	return "USUNIETO"
end
CH:SetWaypoint(nazwa .. ": przed budową")
for _, d in stare do d:Destroy() end
local f = Instance.new("Folder")
f.Name = nazwa
f:SetAttribute("Wygenerowane", true)
f:SetAttribute("Zrodlo", "swiat/teleport_chmury/zbuduj.py")
f:SetAttribute("Zbudowano", "__CZAS__")
f:SetAttribute("Skrot", "__SKROT__")
local function nowy(klasa, n, rodzic)
	local o = Instance.new(klasa)
	o.Name = n
	o.Parent = rodzic
	return o
end
nowy("RemoteFunction", "Teleport", nowy("Folder", "Zdalne", f))
local sy = nowy("Folder", "Sygnaly", f)
nowy("BindableFunction", "SterowanieSerwera", sy)
nowy("BindableFunction", "SterowanieKlienta", sy)
nowy("BindableEvent", "Otworz", f)
-- obrót makiety ze słońca miejsca (tylko odczyt): słońce zza kamery, przesunięte o __OBROT__°
local slonce = game:GetService("Lighting"):GetSunDirection()
local poziom = Vector3.new(slonce.X, 0, slonce.Z)
local yaw = if poziom.Magnitude > 1e-3 then math.atan2(poziom.X, poziom.Z) else 0
yaw += math.rad(__OBROT__)
local P = CFrame.new(__SRODEK__) * CFrame.Angles(0, yaw, 0)
local m = Instance.new("Model")
m.Name = "Makieta"
m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
m:SetAttribute("Pivot", P)
m:SetAttribute("LiczbaCzesci", __LICZBA__)
m:SetAttribute("ObrotStopnie", math.deg(yaw))
nowy("Folder", "Krainy", m)
m.Parent = f
f.Parent = workspace
return string.format("OK (obrót makiety %.1f°, słońce %.2f %.2f %.2f)", math.deg(yaw), slonce.X, slonce.Y, slonce.Z)
'''

CZESCI = r'''
local f = workspace:FindFirstChild("__KONTENER__")
local m = f and f:FindFirstChild("Makieta")
if not m or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera albo makiety" end
local P = m:GetAttribute("Pivot")
local KOLOR_NAPISU = Color3.fromHex("__NAPIS__")
local TUSZ = Color3.fromHex("__TUSZ__")
local TEX = {__TEX__}
local dane = {
__WIERSZE__
}
local function grupa(sciezka)
	local r = m
	for _, n in string.split(sciezka, "/") do
		local d = r:FindFirstChild(n)
		if not d then
			d = Instance.new(if n == "Krainy" then "Folder" else "Model")
			d.Name = n
			d.Parent = r
		end
		r = d
	end
	return r
end
local n = 0
for _, w in dane do
	local p = Instance.new(w[2])
	p.Name = w[1]
	if w[2] == "Part" then p.Shape = Enum.PartType[w[3]] end
	p.Size = Vector3.new(w[4], w[5], w[6])
	p.CFrame = P * CFrame.new(w[7], w[8], w[9], w[10], w[11], w[12], w[13], w[14], w[15], w[16], w[17], w[18])
	p.Color = Color3.fromHex(w[19])
	p.Material = Enum.Material[w[20]]
	p.Transparency = w[21]
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = w[23] ~= "chmura"
	p.CastShadow = w[24]
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if string.match(w[22], "^Krainy/") then
		if w[23] == "klodka" then
			p:SetAttribute("Klodka", true)
		else
			p:SetAttribute("KolorJasny", p.Color)
			if w[20] == "Neon" then p:SetAttribute("Neon", true) end
		end
	end
	for _, t in w[26] do
		local x = Instance.new("Texture")
		x.Texture = TEX[t[1]]
		x.Face = Enum.NormalId[t[2]]
		x.StudsPerTileU = t[3]
		x.StudsPerTileV = t[3]
		x.Transparency = t[4]
		if string.match(w[22], "^Krainy/") and w[23] ~= "klodka" then x:SetAttribute("KolorJasny", x.Color3) end
		x.Parent = p
	end
	if w[23] == "tabliczka" then
		local sg = Instance.new("SurfaceGui")
		sg.Name = "Tablica"
		sg.Face = Enum.NormalId.Front
		sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		sg.PixelsPerStud = 12
		sg.LightInfluence = 0.15
		sg.MaxDistance = 5000
		local t = Instance.new("TextLabel")
		t.Name = "Napis"
		t.BackgroundTransparency = 1
		t.Size = UDim2.fromScale(0.94, 0.84)
		t.Position = UDim2.fromScale(0.03, 0.08)
		t.Font = Enum.Font.FredokaOne
		t.TextScaled = true
		t.Text = w[25]
		t.TextColor3 = KOLOR_NAPISU
		local s = Instance.new("UIStroke")
		s.Thickness = 3
		s.Color = TUSZ
		s.Parent = t
		t.Parent = sg
		sg.Parent = p
	end
	p.Parent = grupa(w[22])
	n += 1
end
return "OK " .. n
'''

KONIEC = r'''
local f = workspace:FindFirstChild("__KONTENER__")
local m = f and f:FindFirstChild("Makieta")
if not m then return "STOP: brak makiety" end
local P = m:GetAttribute("Pivot")
local NJ, NS = __JASNOSC__, __NASYCENIE__
local OTWARTY, ZAMKNIETY = Color3.fromHex("__NAPIS__"), Color3.fromHex("__NAPIS_Z__")
for i, k in { __KRAINY__ } do
	local model = m.Krainy:FindFirstChild(k[1])
	if not model then return "STOP: brak krainy " .. k[1] end
	model:SetAttribute("Kraina", k[1])
	model:SetAttribute("Indeks", i)
	model.WorldPivot = P * CFrame.new(k[2], 0, 0)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			if d:GetAttribute("Klodka") then
				d.Transparency = if k[3] then 0 else 1
			elseif k[3] and d:GetAttribute("KolorJasny") then
				local h, s, v = d.Color:ToHSV()
				d.Color = Color3.fromHSV(h, s * NS, v * NJ)
				if d:GetAttribute("Neon") then d.Material = Enum.Material.SmoothPlastic end
			end
		elseif d:IsA("Texture") then
			if k[3] and typeof(d:GetAttribute("KolorJasny")) == "Color3" then
				local h, s, v = d.Color3:ToHSV()
				d.Color3 = Color3.fromHSV(h, s * NS, v * NJ)
			end
		elseif d:IsA("TextLabel") and d.Name == "Napis" then
			d.TextColor3 = if k[3] then ZAMKNIETY else OTWARTY
		end
	end
end
local wsk = m:FindFirstChild("Wskaznik")
if wsk then wsk.WorldPivot = P * CFrame.new(__WSK__) end
local pin = m:FindFirstChild("Pinezka")
if pin then pin.WorldPivot = P * CFrame.new(__PIN__) end
m.WorldPivot = P
local razem, czesci, skrypty = 0, 0, 0
for _, d in f:GetDescendants() do
	razem += 1
	if d:IsA("BasePart") then czesci += 1 end
	if d:IsA("LuaSourceContainer") then skrypty += 1 end
end
-- 1.12.2026: liczymy tylko części makiety (gniazdo gemu ma własne)
local czesciMakiety = 0
for _, d in m:GetDescendants() do
	if d:IsA("BasePart") then czesciMakiety += 1 end
end
if czesciMakiety ~= m:GetAttribute("LiczbaCzesci") then
	return "STOP: części makiety " .. czesciMakiety .. " zamiast " .. tostring(m:GetAttribute("LiczbaCzesci"))
end
game:GetService("ChangeHistoryService"):SetWaypoint("__KONTENER__: zbudowano")
return string.format("instancji: %d, części: %d, skryptów: %d, Skrot = %s", razem, czesci, skrypty, tostring(f:GetAttribute("Skrot")))
'''

SKRYPT = r'''
local f = workspace:FindFirstChild("__KONTENER__")
if not f or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera" end
local stary = f:FindFirstChild("__NAZWA__")
if stary then stary:Destroy() end
local s = Instance.new("__KLASA__")
s.Name = "__NAZWA__"
__RUNCONTEXT__
s.Source = __ZRODLO__
s.Parent = f
return "OK " .. s:GetFullName() .. " (" .. #s.Source .. " znaków)"
'''

# 1.12.2026 (D-205): zdarzenie portalu, sygnał komunikatu i kamienne gniazdo gemu obok portalu w mieście (położenie ze
# znaczników mapy miasteczka; wysokość gruntu z promienia w dół). Gniazdo jest odbudowywane przy każdej budowie i przy
# --skrypty (tylko nasz kontener; mapy miasteczka nie ruszamy — kolizje z nią tylko zgłaszamy).
GNIAZDO = r'''
local f = workspace:FindFirstChild("__KONTENER__")
if not f or f:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera" end
local function nowy(klasa, n, rodzic)
	local o = rodzic:FindFirstChild(n)
	if o and o.ClassName ~= klasa then o:Destroy() o = nil end
	if not o then o = Instance.new(klasa) o.Name = n o.Parent = rodzic end
	return o
end
nowy("RemoteEvent", "Portal", nowy("Folder", "Zdalne", f))
nowy("BindableEvent", "KomunikatPortalu", nowy("Folder", "Sygnaly", f))
local stary = f:FindFirstChild("Gniazdo")
if stary then stary:Destroy() end
if not __WLACZONY__ then return "OK (blokada portalu wyłączona — bez gniazda)" end
local G = Vector3.new(__X__, __Y__, __Z__)
local kier = Vector3.new(__KX__, 0, __KZ__)
if kier.Magnitude < 1e-3 then kier = Vector3.new(0, 0, 1) end
kier = kier.Unit
local par = RaycastParams.new()
par.FilterType = Enum.RaycastFilterType.Exclude
par.FilterDescendantsInstances = { f }
par.RespectCanCollide = true
local r = workspace:Raycast(G + Vector3.new(0, 40, 0), Vector3.new(0, -80, 0), par)
local y = if r then r.Position.Y else G.Y
local stopa = Vector3.new(G.X, y, G.Z)
local baza = CFrame.lookAt(stopa, stopa + kier)
local m = Instance.new("Model")
m.Name = "Gniazdo"
m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
local KAMIEN, KAMIEN_C, TUSZ, RUNA = "__KAMIEN__", "__KAMIEN_C__", "__TUSZ__", "__RUNA__"
local function czesc(n, rozmiar, cf, kolor, mat, kolizja, ksztalt)
	local p = Instance.new("Part")
	p.Name = n
	if ksztalt then p.Shape = ksztalt end
	p.Size = rozmiar
	p.CFrame = baza * cf
	p.Color = Color3.fromHex(kolor)
	p.Material = mat
	p.Anchored = true
	p.CanCollide = kolizja
	p.CanTouch = false
	p.CanQuery = kolizja
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = m
	return p
end
local PION = CFrame.Angles(0, 0, math.rad(90))
local cokol = czesc("Cokół", Vector3.new(2.6, 2.6, 2.6), CFrame.new(0, 1.9, 0), KAMIEN, Enum.Material.Slate, true)
czesc("Cokół stopa", Vector3.new(3.4, 0.6, 3.4), CFrame.new(0, 0.3, 0), KAMIEN_C, Enum.Material.Slate, true)
czesc("Cokół czapa", Vector3.new(3.2, 0.45, 3.2), CFrame.new(0, 3.425, 0), KAMIEN_C, Enum.Material.Slate, true)
czesc("Obręcz", Vector3.new(0.14, 2.0, 2.0), CFrame.new(0, 3.68, 0) * PION, KAMIEN, Enum.Material.Slate, false, Enum.PartType.Cylinder)
czesc("Wgłębienie", Vector3.new(0.16, 1.4, 1.4), CFrame.new(0, 3.7, 0) * PION, TUSZ, Enum.Material.SmoothPlastic, false, Enum.PartType.Cylinder)
for i, x in { -0.75, 0, 0.75 } do
	czesc("Runa", Vector3.new(0.34, if i == 2 then 1.3 else 0.8, 0.08), CFrame.new(x, 1.9, -1.33), RUNA, Enum.Material.Neon, false)
end
local e = czesc("Punkt E", Vector3.new(1, 1, 1), CFrame.new(0, 2.6, 0), TUSZ, Enum.Material.SmoothPlastic, false)
e.Transparency = 1
local pp = Instance.new("ProximityPrompt")
pp.Name = "Podpowiedz"
pp.ActionText = "__AKCJA__"
pp.ObjectText = "__OBIEKT__"
pp.KeyboardKeyCode = Enum.KeyCode.E
pp.HoldDuration = 0
pp.MaxActivationDistance = __ZASIEG__
pp.RequiresLineOfSight = false
pp.Parent = e
m.PrimaryPart = cokol
m:SetAttribute("Gem", baza.Position + Vector3.new(0, 4.35, 0))
m:SetAttribute("Grunt", r ~= nil)
-- części mapy w miejscu cokołu (tylko zgłoszenie; grunt pod stopą się nie liczy)
local op = OverlapParams.new()
op.FilterType = Enum.RaycastFilterType.Exclude
op.FilterDescendantsInstances = { f }
op.RespectCanCollide = true
local kolizje = {}
for _, p in workspace:GetPartBoundsInBox(baza * CFrame.new(0, 2.1, 0), Vector3.new(3.2, 3.4, 3.2), op) do
	table.insert(kolizje, p:GetFullName())
end
m.Parent = f
return string.format("OK gniazdo %.1f %.1f %.1f (grunt %s); kolizje z mapą: %d %s", stopa.X, stopa.Y, stopa.Z,
	tostring(r ~= nil), #kolizje, table.concat(kolizje, ", "))
'''


# ------------------------------------------------------------------ pomocnicze
def wczytaj(sciezka):
    with open(sciezka, encoding="utf-8-sig") as f:
        return f.read().replace("\r\n", "\n")


def dlugi_napis(tekst):
    poziom = 3
    while ("]" + "=" * poziom + "]") in tekst or ("[" + "=" * poziom + "[") in tekst:
        poziom += 1
    return "[" + "=" * poziom + "[\n" + tekst + "]" + "=" * poziom + "]"


def luau_napis(s):
    return json.dumps(s, ensure_ascii=False)


SLOWA = {"and", "break", "do", "else", "elseif", "end", "false", "for", "function", "if", "in", "local", "nil", "not",
         "or", "repeat", "return", "then", "true", "until", "while", "continue", "type", "export"}


def luau_wartosc(v, wc=1):
    if isinstance(v, bool):
        return "true" if v else "false"
    if v is None:
        return "nil"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return repr(round(v, 6))
    if isinstance(v, str):
        return luau_napis(v)
    if isinstance(v, list):
        return "{ " + ", ".join(luau_wartosc(x, wc + 1) for x in v) + " }"
    if isinstance(v, dict):
        linie = []
        for k, x in v.items():
            if k == "opis":
                continue
            klucz = k if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", k) and k not in SLOWA else "[%s]" % luau_napis(k)
            linie.append("\t" * wc + "%s = %s," % (klucz, luau_wartosc(x, wc + 1)))
        return "{\n" + "\n".join(linie) + "\n" + "\t" * (wc - 1) + "}"
    raise TypeError(type(v))


def skrot_danych(dane):
    return hashlib.sha1(json.dumps(dane, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]


# ------------------------------------------------------------------ kontrola danych
def sprawdz_dane(dane):
    bledy, uwagi = [], []
    ids = [k["id"] for k in dane["krainy"]]
    if len(ids) != len(set(ids)):
        bledy.append("powtórzone id krain")
    if ids[:2] != ["miasteczko", "las"]:
        bledy.append("kolejność: pierwsze muszą być miasteczko i las")
    for k in dane["krainy"]:
        for pole in ("kolor_gruntu", "kolor_podloza", "kolor_drogi"):
            if not re.match(r"^[0-9A-Fa-f]{6}$", k[pole]):
                bledy.append("%s.%s: zły kolor %r" % (k["id"], pole, k[pole]))
        if k["id"] not in makieta.AKCENTY:
            bledy.append("%s: brak akcentu w makieta.py" % k["id"])
        if not k["przybycie"]:
            bledy.append("%s: brak punktu przybycia" % k["id"])
        for p in k["przybycie"]:
            if not any(x in p for x in ("atrybut", "xyz", "xz", "uchwyt")):
                bledy.append("%s: wpis przybycia bez atrybut/xyz/xz/uchwyt: %r" % (k["id"], p))
            if "uchwyt" in p and not (p.get("gdy_jest") and p.get("punkt")
                                      and 0 <= p.get("przelot_po_s", 0) <= 10):
                bledy.append("%s: uchwyt bez gdy_jest/punkt albo przelot_po_s poza 0–10: %r" % (k["id"], p))
            if "xz" in p and "patrz_xz" not in p:
                bledy.append("%s: xz bez patrz_xz" % k["id"])
            if "xyz" in p and "patrz_xyz" not in p:
                bledy.append("%s: xyz bez patrz_xyz" % k["id"])
        if len(k["napis"]) > 12:
            uwagi.append("%s: napis „%s” ma %d znaków (na telefonie mało miejsca)" % (k["id"], k["napis"], len(k["napis"])))
    if not any(k["od_poczatku"] for k in dane["krainy"]):
        bledy.append("żadna kraina nie jest otwarta od początku")
    cz = dane["czasy"]
    jedna = cz["wejscie_s"] + cz["wylonienie_s"] + cz["zanurzenie_s"] + cz["opadanie_s"] + cz["biel_min_s"]
    if not 3.0 <= jedna <= 5.5:
        uwagi.append("przejście bez wyboru trwa %.2f s (cel 3–5 s)" % jedna)
    # zgodność z planem pasa (tylko odczyt krótkiego planu gry swiat/las_pas/krotki/plan_pasa.json, D-096)
    if os.path.isfile(PLAN_PASA):
        with open(PLAN_PASA, encoding="utf-8") as f:
            plan = json.load(f)
        X0, Z0 = plan["swiat"]["X0"], plan["swiat"]["Z0"]
        poid = {k["id"]: k for k in dane["krainy"]}
        las = next((p for p in plan["punkty_przybycia"] if p["id"] == "las"), None)
        if las:
            oczek = [X0 + las["u"], Z0 + las["v"]]
            jest = next((p["xz"] for p in poid["las"]["przybycie"] if "xz" in p), None)
            if jest != oczek:
                uwagi.append("las: przybycie %r, a plan pasa mówi %r" % (jest, oczek))
        for b in plan.get("kolejne_biomy", []):
            k = poid.get(b["id"])
            if not k:
                uwagi.append("plan pasa ma biom %s, którego nie ma w krainy.json" % b["id"])
                continue
            oczek = [X0 + b["przybycie_u"], Z0]
            jest = next((p["xz"] for p in k["przybycie"] if "xz" in p), None)
            if jest != oczek:
                uwagi.append("%s: przybycie %r, plan pasa %r" % (k["id"], jest, oczek))
            if k["obszary_xz"][0][:2] != b["swiat_x"]:
                uwagi.append("%s: obszar x %r, plan pasa %r" % (k["id"], k["obszary_xz"][0][:2], b["swiat_x"]))
    else:
        uwagi.append("brak swiat/las_pas/krotki/plan_pasa.json — bez porównania z planem pasa")
    # 26.11.2026: Miasteczko = bazar — zapasowy punkt przybycia (xz) to start bazaru ze znaczników jego mapy;
    # wpisów starego miasteczka, starego lasu i Workspace/LasTeleport nie ma już w miejscu
    for k in dane["krainy"]:
        for p in k["przybycie"]:
            if "LasTeleport" in (p.get("atrybut") or []) or p.get("gdy_jest") in ("LasTeleport", "BiomLas", "KrzyweMiasteczko"):
                bledy.append("%s: wpis przybycia do usuniętego kontenera: %r" % (k["id"], p))
    if os.path.isfile(ZNACZNIKI_BAZARU):
        with open(ZNACZNIKI_BAZARU, encoding="utf-8-sig") as f:
            st = json.load(f)["start"]
        oczek = [st["swiat"][0], st["swiat"][2]]
        patrz = [st["swiat"][0] + st["kier"][0] * 10, st["swiat"][2] + st["kier"][2] * 10]
        mi = next(k for k in dane["krainy"] if k["id"] == "miasteczko")
        jest = next((p for p in mi["przybycie"] if "xz" in p), None)
        if not jest or jest["xz"] != oczek or jest["patrz_xz"] != patrz:
            bledy.append("miasteczko: zapasowe przybycie %r, a start bazaru (znaczniki.json) to xz %r, patrz %r"
                         % (jest, oczek, patrz))
    return bledy, uwagi, jedna


# ------------------------------------------------------------------ punkty w krainie (D-175, 30.11.2026)
def _r2(x):
    return round(float(x), 2)


def punkty_krainy(k, P):
    """Punkty teleportu w krainie k (wpis z krainy.json z polem „punkty”) → (lista, błędy).
    Start = punkt przybycia z planu; strefa = lądowanie za przejściem do niej (u_do + za_przejsciem, środek otwarcia),
    obszar odwiedzin = koło strefy z planu; Strażnik = punkt przybycia <kraina>_arena z planu, obszar = arena.
    Nazwy stref i Strażnika = nazwy potworów (gatunek strefy) z wygenerowanych danych potworów krainy."""
    cfg = k["punkty"]
    bledy = []
    with open(os.path.join(REPO, cfg["plan"]), encoding="utf-8") as f:
        plan = json.load(f)
    tekst = wczytaj(os.path.join(REPO, cfg["potwory"]))
    nazwy = dict(re.findall(r'\n\t\t(\w+) = \{ nazwa = "([^"]+)"', tekst))
    gatunki = dict(re.findall(r'\n\t\t\tid = "(\w+)",\n\t\t\tpodbiom = "\w+",\n\t\t\tgatunek = "(\w+)"', tekst))
    X0, Z0 = plan["swiat"]["X0"], plan["swiat"]["Z0"]
    pp = {p["id"]: p for p in plan["punkty_przybycia"]}
    st, ar = pp.get(cfg["start"]), pp.get(cfg["arena"])
    if not st or not ar:
        return [], ["%s: w planie brak punktu przybycia %s albo %s" % (k["id"], cfg["start"], cfg["arena"])]
    u0, u1 = st["u"], ar["u"]

    def punkt(pid, nazwa, u, v, patrz_u, srodek, r, gatunek=None):
        w = {"id": pid, "nazwa": nazwa, "u": _r2((u - u0) / (u1 - u0)), "poz": [_r2(X0 + u), _r2(Z0 + v)],
             "patrz": [_r2(X0 + patrz_u), _r2(Z0 + v)], "srodek": [_r2(X0 + srodek[0]), _r2(Z0 + srodek[1])], "r": r}
        if gatunek:
            w["gatunek"] = gatunek   # 1.12.2026 (D-206): mini-znacznik potwora na płytce = szablon tego gatunku
        return w

    lista = [punkt("start", P["start_nazwa"], st["u"], st["v"], st["patrz"][0], [st["u"], st["v"]], 0)]
    for s in plan["strefy"]:
        prz = next((x for x in plan["przejscia"] if x["miedzy"][1] == s["podbiom"]), None)
        gat = gatunki.get(s["id"])
        if not prz or not gat or gat not in nazwy:
            bledy.append("%s/%s: brak przejścia do strefy albo nazwy potwora" % (k["id"], s["id"]))
            continue
        u = prz["u_do"] + P["za_przejsciem"]
        v = (prz["otwarcie"][0] + prz["otwarcie"][1]) / 2.0
        lista.append(punkt(s["id"], nazwy[gat], u, v, u + P["patrz_dalej"], s["srodek"], s["r"], gat))
    gat = gatunki.get("straznik")
    arena = (plan.get("straznik") or {}).get("arena") or {}
    if not gat or gat not in nazwy:
        bledy.append("%s: brak nazwy Strażnika w danych potworów" % k["id"])
    else:
        lista.append(punkt("straznik", nazwy[gat], ar["u"], ar.get("v", 0.0), ar["patrz"][0],
                           arena.get("srodek", [ar["u"], 0.0]), arena.get("r", 0), gat))
    us = [p["u"] for p in lista]
    if us != sorted(us) or us[0] != 0 or us[-1] != 1:
        bledy.append("%s: punkty nie idą po kolei wzdłuż pasa: %r" % (k["id"], us))
    return lista, bledy


def punkty_krain(dane):
    wynik, bledy = {}, []
    for k in dane["krainy"]:
        if k.get("punkty"):
            lista, b = punkty_krainy(k, dane["punkty"])
            wynik[k["id"]] = lista
            bledy += b
    return wynik, bledy


# ------------------------------------------------------------------ figurki potworów na płytkach: grunt i przeszkody
# 1.12.2026 (Karol: „nie na każdym biomie jest to przybliżenie mapy i ikony dobre”): w Bagnie figurki stały na wierzchu
# płytki (y 0), a pomost nad drogą ma wierzch 0,75 — krążki i nogi figurek tonęły w deskach; w Dżungli dwie kolumny ruin
# stały na drodze, w miejscu figurek Coconut Brute i Vine Serpent. Teraz zbuduj.py liczy wysokość gruntu pod każdym punktem
# z części makiety (pole „y” punktu w Dane.luau, klient stawia na nim krążek i figurkę), a --sucho przerywa, gdy w „rdzeń”
# figurki wchodzi część wyższa od gruntu.
GRUNT_MAX = 1.0       # część z wierzchem niżej niż to (nad wierzchem płytki) to grunt pod figurką (droga, pomost, kwiatek)
GRUNT_PROMIEN = 0.6   # promień wokół punktu, w którym szukamy najwyższego gruntu
RDZEN = 0.35          # promień rdzenia figurki = RDZEN × szerokosc_maks (Strażnik: × szerokosc_maks_straznika)
ZAPAS_GRUNTU = 0.12   # część wystająca nad grunt mniej niż to nie jest przeszkodą


def _bryla(c):
    """Część makiety → (środek, osie X/Y/Z części, połowy rozmiaru): prostopadłościan otaczający (walec, kula, klin też)."""
    cf = c["cf"]
    return cf[:3], [(cf[3 + j], cf[6 + j], cf[9 + j]) for j in range(3)], [x / 2.0 for x in c["r"]]


def _wierzch(b):
    p, osie, h = b
    return p[1] + sum(hj * abs(a[1]) for a, hj in zip(osie, h))


def _pion(b, x, z):
    """Odcinek pionowej prostej (x; z) wewnątrz bryły → (y_od, y_do) albo None."""
    p, osie, h = b
    lo, hi = -1e9, 1e9
    for a, hj in zip(osie, h):
        A = (x - p[0]) * a[0] + (z - p[2]) * a[2]
        if abs(a[1]) < 1e-9:
            if abs(A) > hj + 1e-9:
                return None
            continue
        t1, t2 = (-hj - A) / a[1], (hj - A) / a[1]
        lo, hi = max(lo, min(t1, t2)), min(hi, max(t1, t2))
        if lo > hi:
            return None
    return p[1] + lo, p[1] + hi


def _kolo(r, krok=0.3):
    n = int(r / krok)
    return [(i * krok, j * krok) for i in range(-n, n + 1) for j in range(-n, n + 1) if (i * i + j * j) * krok * krok <= r * r]


def figurki_na_plytkach(dane, czesci, info, punkty):
    """Grunt pod punktami i przeszkody w rdzeniu figurek → ({kraina: {punkt: y}}, błędy, opis).
    Układ lokalny makiety: x wzdłuż pasa, y 0 = wierzch płytki, z ku kamerze; figurka stoi na drodze (z 0)."""
    P = dane["punkty"]
    ZN = P.get("znaczniki") or {}
    w = dane["makieta"]["plytka"][0]
    xs = info["srodki_x"]
    grunt, bledy, opis = {}, [], []
    for i, k in enumerate(dane["krainy"]):
        lst = punkty.get(k["id"])
        if not lst:
            continue
        g = "Krainy/" + k["id"]
        bryly = [(c, _bryla(c)) for c in czesci if (c["g"] == g or c["g"].startswith(g + "/"))
                 and c["rola"] not in ("klodka", "tabliczka")]
        niskie = [b for _, b in bryly if _wierzch(b) <= GRUNT_MAX]
        gr, ys = {}, []
        for p in lst:
            fx = xs[i] + (p["u"] - 0.5) * w * P["rozstaw"]
            y = 0.0
            for dx, dz in _kolo(GRUNT_PROMIEN):
                for b in niskie:
                    o = _pion(b, fx + dx, dz)
                    if o and o[1] > y:
                        y = o[1]
            gr[p["id"]] = round(y, 2)
            ys.append("%s %.2f" % (p["id"], y))
            if not (p.get("gatunek") and ZN):
                continue
            s = p["id"] == "straznik"
            H = ZN["wysokosc_straznika" if s else "wysokosc"]
            r = RDZEN * ZN["szerokosc_maks_straznika" if s else "szerokosc_maks"]
            kolizje = set()
            for dx, dz in _kolo(r):
                for c, b in bryly:
                    o = _pion(b, fx + dx, dz)
                    if o and o[1] > y + ZAPAS_GRUNTU and o[0] < y + 0.3 + H:
                        kolizje.add(c["n"].replace(" — kontur", ""))
            if kolizje:
                bledy.append("%s/%s (%s): w miejscu figurki stoi %s — przestaw w miniatury.py" % (
                    k["id"], p["id"], p["nazwa"], ", ".join(sorted(kolizje))))
        grunt[k["id"]] = gr
        opis.append("%s: %s" % (k["id"], ", ".join(ys)))
    return grunt, bledy, opis


def _znacznik(drzewo, zid):
    """Pierwszy słownik z polem id == zid w danych znaczników mapy (dowolnie zagnieżdżonych)."""
    if isinstance(drzewo, dict):
        if drzewo.get("id") == zid and "swiat" in drzewo:
            return drzewo
        drzewo = list(drzewo.values())
    if isinstance(drzewo, list):
        for x in drzewo:
            w = _znacznik(x, zid)
            if w is not None:
                return w
    return None


def dane_portalu(dane):
    """Blokada Teleportu gemem (D-205, 1.12.2026): położenie gniazda i środek wiru z mapy miasteczka (tylko odczyt
    swiat/miasteczko_bazar/znaczniki.json) → (słownik dla Dane.portal albo None, błędy)."""
    P = dane.get("portal")
    if not P:
        return None, []
    bledy = []
    for k in ("atrybut_odblokowania", "atrybut_gemu", "atrybut_straznika", "znacznik", "znacznik_wiru"):
        if not isinstance(P.get(k), str) or not P[k]:
            bledy.append("portal.%s: brak nazwy" % k)
    for k, t in (P.get("teksty") or {}).items():
        if not isinstance(t, str) or not t.strip() or len(t) > 64:
            bledy.append("portal.teksty.%s: pusty albo dłuższy niż 64 znaki" % k)
    for k in ("zablokowany", "brak_gemu", "gem", "gem_podpis", "odblokowany", "akcja", "obiekt"):
        if k not in (P.get("teksty") or {}):
            bledy.append("portal.teksty: brak %s" % k)
    if not os.path.isfile(ZNACZNIKI_BAZARU):
        return None, bledy + ["brak swiat/miasteczko_bazar/znaczniki.json — bez położenia gniazda"]
    with open(ZNACZNIKI_BAZARU, encoding="utf-8-sig") as f:
        zn = json.load(f)
    st = _znacznik(zn, P.get("znacznik"))
    wir = _znacznik(zn, P.get("znacznik_wiru"))
    if not st or "stoisko" not in st:
        bledy.append("portal: brak znacznika %r ze stoiskiem w mapie miasteczka" % P.get("znacznik"))
    if not wir:
        bledy.append("portal: brak znacznika %r (środek wiru) w mapie miasteczka" % P.get("znacznik_wiru"))
    if bledy:
        return None, bledy
    o = P["gniazdo_od_stoiska"]
    w = {k: v for k, v in P.items() if k != "opis"}
    w["gniazdo"] = [_r2(st["stoisko"][i] + o[i]) for i in range(3)]
    w["kier_gniazda"] = [_r2(x) for x in st.get("kier", [0, 0, 1])]
    w["wir"] = [_r2(x) for x in wir["swiat"]]
    w["kier_wiru"] = [_r2(x) for x in wir.get("kier", [0, 0, 1])]
    w["promien_wiru"] = _r2(wir.get("promien", 6.0))
    return w, []


def generuj_dane_luau(dane, info, czesci):
    d = json.loads(json.dumps(dane))
    punkty, _ = punkty_krain(dane)
    grunt, _, _ = figurki_na_plytkach(dane, czesci, info, punkty)
    for kid, lst in punkty.items():
        for p in lst:
            p["y"] = grunt.get(kid, {}).get(p["id"], 0.0)   # wysokość gruntu pod figurką (pomost Bagna 0,75)
    for k in d["krainy"]:
        if k.get("punkty"):
            # 1.12.2026 (D-206): folder szablonów potworów krainy w ReplicatedStorage (mini-znaczniki na płytce)
            if k["punkty"].get("szablony"):
                k["szablony_potworow"] = k["punkty"]["szablony"]
            k["punkty"] = punkty[k["id"]]
    portal, _ = dane_portalu(dane)
    if portal:
        d["portal"] = portal
    else:
        d.pop("portal", None)
    d["makieta"]["srodki_x"] = info["srodki_x"]
    d["makieta"]["polowa_dlugosci"] = info["polowa_dlugosci"]
    d["skrot"] = skrot_danych([dane, punkty])
    tekst = ("-- Dane — WYGENEROWANE przez swiat/teleport_chmury/zbuduj.py z krainy.json. Nie edytuj ręcznie: zmień\n"
             "-- krainy.json i uruchom zbuduj.py (--sucho też odświeża ten plik).\n"
             + STRAZNIK + "\n\treturn {}\nend\n\nreturn " + luau_wartosc(d) + "\n")
    stary = wczytaj(DANE_LUAU) if os.path.isfile(DANE_LUAU) else None
    if stary != tekst:
        with open(DANE_LUAU, "w", encoding="utf-8", newline="\n") as f:
            f.write(tekst)
        return True, d["skrot"]
    return False, d["skrot"]


def kontrola_luau():
    sys.path.insert(0, os.path.join(REPO, "swiat", "las_potwory"))
    import sprawdz_luau  # noqa: E402  (tylko odczyt: reguły 1–4 z pakietu potworów)
    bledy = []
    pliki = sorted(n for n in os.listdir(ZRODLA) if n.endswith(".luau"))
    for n in pliki:
        tekst = wczytaj(os.path.join(ZRODLA, n))
        bledy += sprawdz_luau.sprawdz_tekst(tekst, "swiat/teleport_chmury/zrodla/" + n, pelne=True)
        if len(tekst) > LIMIT_ZRODLA:
            bledy.append("%s: %d znaków (limit Source 200 000)" % (n, len(tekst)))
    return pliki, bledy


REJESTR_TEKSTUR_PLIK = os.path.join(REPO, "assets", "processed", "LowPolyTextures", "obrazy.json")


def idy_tekstur(czesci):
    """Kody tekstur użyte w częściach (np. Lp08, LpB01) → numer obrazu z rejestru assets/processed/LowPolyTextures.
    Błąd, gdy kodu nie ma w rejestrze albo obraz nie jest wgrany i zatwierdzony."""
    uzyte = sorted({t[0] for c in czesci for t in c.get("tex", [])})
    with open(REJESTR_TEKSTUR_PLIK, encoding="utf-8") as f:
        obrazy = json.load(f)["obrazy"]
    wynik, bledy = {}, []
    for kod in uzyte:
        klucze = [k for k in obrazy if k.startswith(kod + "_")]
        if len(klucze) != 1:
            bledy.append("tekstura %s: w rejestrze %d wpisów" % (kod, len(klucze)))
            continue
        w = obrazy[klucze[0]]
        if not w.get("obraz") or w.get("moderacja") != "Approved":
            bledy.append("tekstura %s: obraz niewgrany albo niezatwierdzony" % klucze[0])
            continue
        wynik[kod] = "rbxassetid://" + str(w["obraz"])
    return wynik, bledy


def wiersz_czesci(c):
    w = [c["n"], c["k"], c["s"]] + c["r"] + c["cf"] + [c["c"], c["m"], c["t"], c["g"], c["rola"], c["cien"],
                                                       c.get("napis", ""), c.get("tex", [])]
    return "{" + ", ".join(luau_wartosc(x) for x in w) + "}"


# ------------------------------------------------------------------ główna
def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Buduje Workspace/TeleportChmury w Roblox Studio")
    ap.add_argument("--sucho", action="store_true", help="bez Studio: sprawdź dane i źródła, pokaż plan")
    ap.add_argument("--skrypty", action="store_true", help="tylko Dane i skrypty do istniejącego kontenera")
    ap.add_argument("--usun", action="store_true", help="usuń Workspace/TeleportChmury")
    ap.add_argument("--studio", default=None, help="studio_id (gdy otwartych jest kilka okien Studio)")
    PUB.dodaj_flage(ap)
    a = ap.parse_args()

    with open(DANE_JSON, encoding="utf-8") as f:
        dane = json.load(f)
    kontener = dane["kontener"]
    teksty = {}
    if not a.usun:
        bledy, uwagi, jedna = sprawdz_dane(dane)
        punkty, bl_pkt = punkty_krain(dane)
        bledy += bl_pkt
        portal, bl_portalu = dane_portalu(dane)
        bledy += bl_portalu
        czesci, info = makieta.zbuduj_czesci(dane)
        _, bl_fig, opis_fig = figurki_na_plytkach(dane, czesci, info, punkty)
        bledy += bl_fig
        zmienione, skrot = generuj_dane_luau(dane, info, czesci)
        pliki, bl_luau = kontrola_luau()
        tekstury, bl_tex = idy_tekstur(czesci)
        bl_luau = bl_luau + bl_tex
        print("krainy.json: %d krain, skrót %s; zrodla/Dane.luau %s" % (len(dane["krainy"]), skrot,
                                                                         "odświeżony" if zmienione else "aktualny"))
        print("przejście w jedną stronę bez wyboru: %.2f s (A %.2f + B %.2f + C %.2f + biel %.2f + D %.2f)" % (
            jedna, dane["czasy"]["wejscie_s"], dane["czasy"]["wylonienie_s"], dane["czasy"]["zanurzenie_s"],
            dane["czasy"]["biel_min_s"], dane["czasy"]["opadanie_s"]))
        print("makieta: %d części (%s); tekstur: %d kodów, %d nałożeń" % (
            info["razem"], ", ".join("%s %d" % kv for kv in info["liczba"].items()), len(tekstury),
            sum(len(c.get("tex", [])) for c in czesci)))
        print("punkty w krainach (D-175): %s" % "; ".join("%s %s" % (kid, ", ".join(p["nazwa"] for p in lst))
                                                        for kid, lst in punkty.items()))
        print("grunt pod figurkami (y nad wierzchem płytki): %s; przeszkody w miejscu figurek: %s" % (
            "; ".join(opis_fig), "brak" if not bl_fig else "%d" % len(bl_fig)))
        print("kontrola Luau (reguły 1–4 swiat/las_potwory/sprawdz_luau.py): %d plików, %s" % (
            len(pliki), "OK" if not bl_luau else "BŁĘDY %d" % len(bl_luau)))
        for u in uwagi:
            print("  uwaga: " + u)
        for b in bledy + bl_luau:
            print("  BŁĄD: " + b)
        if bledy or bl_luau:
            sys.exit(2)
        for plik, klasa, nazwa, ctx in SKRYPTY:
            tekst = wczytaj(os.path.join(ZRODLA, plik))
            print("  %-34s → %s %s%s (%d znaków)" % ("zrodla/" + plik, klasa, nazwa,
                                                    " [RunContext=%s]" % ctx if ctx else "", len(tekst)))
        teksty = dict(PUB.wydanie([(nazwa, wczytaj(os.path.join(ZRODLA, plik))) for plik, _k, nazwa, _c in SKRYPTY],
                                  "teleport_chmury", a.publikacja, tekst=1, nazwa=0))
    if a.sucho:
        print("sucho: OK (Studio nieużywane)")
        return

    for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
        if _s not in sys.path:
            sys.path.insert(0, _s)
    from cel_studio import MIEJSCE, wybierz_studio  # noqa: E402
    from studio_mcp import StudioMCP, StudioError  # noqa: E402
    try:
        with StudioMCP() as s:
            s.studios(wait=15)
            sid = wybierz_studio(s, a.studio)
            stan = s.call("get_studio_state", {"studio_id": sid})["text"]
            if "Current Studio Mode: Edit" not in stan:
                sys.exit("Studio nie jest w trybie Edit — zatrzymaj Play i spróbuj ponownie.\n" + stan)

            def wykonaj(kod):
                kod = NAGLOWEK_MIEJSCA.replace("__MIEJSCE__", str(MIEJSCE)) + kod
                r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
                if r["is_error"]:
                    raise StudioError(r["text"][:3000])
                w = r["text"].strip()
                if w.startswith("STOP"):
                    print(w)
                    sys.exit(2)
                return w

            def gniazdo():
                P = portal or {}
                g = P.get("gniazdo") or [0, 0, 0]
                kg = P.get("kier_gniazda") or [0, 0, 1]
                T = P.get("teksty") or {}
                kod = GNIAZDO.replace("__KONTENER__", kontener).replace("__WLACZONY__", "true" if P.get("wlaczony") else "false")
                for k, v in (("__X__", g[0]), ("__Y__", g[1]), ("__Z__", g[2]), ("__KX__", kg[0]), ("__KZ__", kg[2]),
                             ("__ZASIEG__", P.get("zasieg_e", 10))):
                    kod = kod.replace(k, repr(float(v)))
                for k, v in (("__KAMIEN__", P.get("kolor_kamienia", "B4AEBE")), ("__KAMIEN_C__", P.get("kolor_kamienia_c", "8E889C")),
                             ("__TUSZ__", P.get("kolor_tuszu", "17121F")), ("__RUNA__", P.get("kolor_runy", "2E6B4A")),
                             ("__AKCJA__", T.get("akcja", "")), ("__OBIEKT__", T.get("obiekt", ""))):
                    kod = kod.replace(k, str(v).replace('"', "'"))
                print("  gniazdo:", wykonaj(kod))

            def skrypty():
                gniazdo()
                for plik, klasa, nazwa, ctx in SKRYPTY:
                    kod = (SKRYPT.replace("__KONTENER__", kontener).replace("__NAZWA__", nazwa)
                           .replace("__KLASA__", klasa)
                           .replace("__RUNCONTEXT__", "s.RunContext = Enum.RunContext.%s" % ctx if ctx else ""))
                    kod = kod.replace("__ZRODLO__", dlugi_napis(teksty[nazwa]))
                    print("  skrypt:", wykonaj(kod))

            t0 = time.time()
            if a.skrypty:
                wykonaj('local f = workspace:FindFirstChild("%s") if not f or f:GetAttribute("Wygenerowane") ~= true '
                        'then return "STOP: brak kontenera — zbuduj całość" end '
                        'game:GetService("ChangeHistoryService"):SetWaypoint("%s: przed wymianą skryptów") '
                        'f:SetAttribute("Skrot", "%s") return "OK"' % (kontener, kontener, skrot))
                skrypty()
                print("  wydanie:", wykonaj(PUB.kod_kontenera(kontener, "teleport_chmury", a.publikacja)))
                wykonaj('game:GetService("ChangeHistoryService"):SetWaypoint("%s: skrypty wymienione") return "OK"'
                        % kontener)
                print("gotowe (%.0f s)" % (time.time() - t0))
                return
            md = dane["makieta"]
            wynik = wykonaj(START.replace("__KONTENER__", kontener).replace("__USUN__", "true" if a.usun else "false")
                            .replace("__CZAS__", time.strftime("%Y-%m-%dT%H:%M:%S"))
                            .replace("__SKROT__", "" if a.usun else skrot)
                            .replace("__OBROT__", repr(float(md["slonce_obrot_stopnie"])))
                            .replace("__SRODEK__", ", ".join(repr(float(x)) for x in md["srodek"]))
                            .replace("__LICZBA__", str(0 if a.usun else len(czesci))))
            print("start:", wynik)
            if a.usun:
                return
            for i in range(0, len(czesci), PARTIA):
                kod = (CZESCI.replace("__KONTENER__", kontener).replace("__NAPIS__", md["napis_kolor"])
                       .replace("__TUSZ__", makieta.TUSZ)
                       .replace("__TEX__", ", ".join("%s = %s" % (k, luau_napis(v)) for k, v in tekstury.items()))
                       .replace("__WIERSZE__", ",\n".join(wiersz_czesci(c) for c in czesci[i:i + PARTIA])))
                print("  części %d–%d: %s" % (i + 1, min(i + PARTIA, len(czesci)), wykonaj(kod)))
            skrypty()
            print("  wydanie:", wykonaj(PUB.kod_kontenera(kontener, "teleport_chmury", a.publikacja)))
            xs = info["srodki_x"]
            krainy = ", ".join("{%s, %r, %s}" % (luau_napis(k["id"]), float(x), "false" if k["od_poczatku"] else "true")
                               for k, x in zip(dane["krainy"], xs))
            d = md["plytka"][1]
            kod = (KONIEC.replace("__KONTENER__", kontener).replace("__KRAINY__", krainy)
                   .replace("__JASNOSC__", repr(float(md["przyciemnienie"]["jasnosc"])))
                   .replace("__NASYCENIE__", repr(float(md["przyciemnienie"]["nasycenie"])))
                   .replace("__NAPIS__", md["napis_kolor"]).replace("__NAPIS_Z__", md["napis_kolor_zamkniety"])
                   .replace("__WSK__", "%r, %r, 0" % (float(xs[0]), float(md["wskaznik_y"])))
                   .replace("__PIN__", "%r, 0, %r" % (float(xs[0] - 11.5), float(d / 2 - 2.5))))
            print("gotowe: %s (%.0f s)" % (wykonaj(kod), time.time() - t0))
    except StudioError as e:
        sys.exit("BŁĄD Studio: %s" % e)


if __name__ == "__main__":
    main()
