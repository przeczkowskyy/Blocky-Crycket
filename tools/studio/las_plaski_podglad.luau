--[[
	Poglądowy Las „płaski”: ta sama krótka mapa Lasu (Workspace/LasPas), ale BEZ tekstur — sam kolor na każdej bryle —
	i z grubszym obrysem wpisanym w ściany klocków (Decal z ramką na każdej widocznej ścianie, wklejony na stałe w kopię
	mapy, nie liczony w locie u gracza). Paweł 29.11.2026 (Telegram): „zrób z o wiele prostszymi teksturami, nawet bez
	tekstur, sam kolor na dany obiekt… obwódki… żeby to była już tekstura z tym jakby model z tą obwódką… trochę cięższe…
	bardziej w poli stylu… i zobaczymy, czy nie wyglądało lepiej”.

	Uruchomienie (Studio w trybie Edit): python tools/studio_mcp.py luau tools/studio/las_plaski_podglad.luau
	Usunięcie: usuń Workspace/LasPlaskiPodglad (ma atrybut Wygenerowane) albo uruchom z USUN = true.
	Oryginalny LasPas, jego dane gry i pliki map w repo zostają bez zmian — to kopia obok (przesunięta o DZ).
	Kolory: części z teksturą miały kolor rozjaśniony ku bieli (tekstura mnoży kolor; „rozjasnij” wg wariantu w
	swiat/biomy/styl_lowpoly.json) — tu kolor wraca do pierwotnego (odwrócenie wzoru), potem materiał SmoothPlastic.
]]
local USUN = false
local ZRODLO, CEL = "LasPas", "LasPlaskiPodglad"
local DZ = Vector3.new(0, 0, -800) -- za dalekim tłem krain (tło sięga Z −1358); grunt na tej samej wysokości
local PREFIKS = "BC_Las_"
-- „rozjasnij” wariantów Lasu (swiat/biomy/styl_lowpoly.json, 29.11.2026)
local ROZJASNIJ = { LpKora = 0.55, LpLiscie = 0.68, LpMech = 0.7, LpTrawa = 0.75, LpZiemia = 0.7, LpPiasek = 0.8,
	LpKamien = 0.8, LpGlaz = 0.75, LpDrewno = 0.7, LpBelka = 0.75, LpMuchomor = 0.6, LpStrzecha = 0.8 }
local KRESKA = 0.24 -- studów (w grze ObrysKlockowClient rysuje 0,13 — tu „trochę cięższe”)
local MIN_SCIANA = 0.8 -- ściana węższa niż tyle studów zostaje bez ramki (drobiazgi)
local MAKS_BOK = 40
local LIMIT_DECALI = 30000
local POMIN_GRUPY = { Teren = true, Sciezka = true, Punkty = true, Piny = true, Niewidzialne = true }
local POMIN_MATERIALY = { [Enum.Material.Neon] = true, [Enum.Material.Glass] = true, [Enum.Material.ForceField] = true }
local USUN_KONTUR = true -- listwy „Kontur” z geometrii (styl low poly) — w tym podglądzie obrys daje ramka

-- ramki obrysu (assets/processed/Obrys, wgrane 29.11; te same, których używa src/client/ObrysKlockowClient.client.luau)
local RAMKI = {
	["Ramka_u0_v0"] = 78096979647685, ["Ramka_u0_v1"] = 135194330954062, ["Ramka_u0_v2"] = 110261254910823,
	["Ramka_u0_v3"] = 122761841443560, ["Ramka_u1_v0"] = 87332336455906, ["Ramka_u1_v1"] = 133520932771920,
	["Ramka_u1_v2"] = 92971258648303, ["Ramka_u1_v3"] = 94951691786361, ["Ramka_u2_v0"] = 139360530152387,
	["Ramka_u2_v1"] = 92255263734716, ["Ramka_u2_v2"] = 71519658345315, ["Ramka_u2_v3"] = 80944145456076,
	["Ramka_u3_v0"] = 82339514162566, ["Ramka_u3_v1"] = 125721595962615, ["Ramka_u3_v2"] = 77424209595912,
	["Ramka_u3_v3"] = 117116084737396,
}
local FR = { 0.01, 0.025, 0.06, 0.14 } -- ułamek boku ramki na kreskę (jak w generatorze ramek)

if game.PlaceId ~= 129485428021967 then
	return "STOP: inne miejsce (PlaceId " .. tostring(game.PlaceId) .. ")"
end
if game:GetService("RunService"):IsRunning() then
	return "STOP: Studio w trybie Play — buduję tylko w trybie Edit"
end
local CH = game:GetService("ChangeHistoryService")
local stary = workspace:FindFirstChild(CEL)
if stary and stary:GetAttribute("Wygenerowane") ~= true then
	return "STOP: w Workspace jest '" .. CEL .. "' bez atrybutu Wygenerowane — nie ruszam cudzej pracy"
end
CH:SetWaypoint(CEL .. ": przed " .. (if USUN then "usunięciem" else "budową"))
if stary then
	stary:Destroy()
end
if USUN then
	CH:SetWaypoint(CEL .. ": usunięto")
	return "OK usunięto " .. CEL
end
local src = workspace:FindFirstChild(ZRODLO)
if not src then
	return "STOP: brak Workspace/" .. ZRODLO
end

local function stopien(f)
	local best, bi = math.huge, 1
	for i, x in FR do
		local e = math.abs(math.log(f / x))
		if e < best then
			best, bi = e, i
		end
	end
	return bi - 1
end
local function ramka(szer, wys)
	return "rbxassetid://" .. tostring(RAMKI[string.format("Ramka_u%d_v%d", stopien(KRESKA / szer), stopien(KRESKA / wys))])
end
local function odbiel(c, f)
	local function k(x)
		return math.clamp((x - f) / (1 - f), 0, 1)
	end
	return Color3.new(k(c.R), k(c.G), k(c.B))
end
local function pomijanaGrupa(p, korzen)
	local x = p.Parent
	while x and x ~= korzen do
		if POMIN_GRUPY[x.Name] then
			return true
		end
		x = x.Parent
	end
	return false
end

local kopia = src:Clone()
kopia.Name = CEL
kopia:SetAttribute("Wygenerowane", true)
kopia:SetAttribute("Zrodlo", "tools/studio/las_plaski_podglad.luau (kopia Workspace/LasPas: płaskie kolory, obrys w ścianach)")
kopia:SetAttribute("Zbudowano", os.date("%Y-%m-%dT%H:%M:%S"))
kopia:SetAttribute("Przesuniecie", DZ)
kopia:SetAttribute("Kreska", KRESKA)

local n, odbielone, plaskie, kontury, decale, pominiete = 0, 0, 0, 0, 0, 0
local wgWariantu = {}
for _, d in kopia:GetDescendants() do
	if d:IsA("Highlight") or d:IsA("Decal") or d:IsA("Texture") then
		d:Destroy()
	elseif d:IsA("BasePart") then
		n += 1
		if USUN_KONTUR and d.Name == "Kontur" then
			d:Destroy()
			kontury += 1
			continue
		end
		d.CFrame = d.CFrame + DZ
		local w = d.MaterialVariant
		if w ~= "" then
			local klucz = if string.sub(w, 1, #PREFIKS) == PREFIKS then string.sub(w, #PREFIKS + 1) else w
			local f = ROZJASNIJ[klucz]
			if f then
				d.Color = odbiel(d.Color, f)
				odbielone += 1
			end
			wgWariantu[klucz] = (wgWariantu[klucz] or 0) + 1
			d.MaterialVariant = ""
			d.Material = Enum.Material.SmoothPlastic
			plaskie += 1
		elseif not POMIN_MATERIALY[d.Material] and d.Material ~= Enum.Material.SmoothPlastic then
			d.Material = Enum.Material.SmoothPlastic
			plaskie += 1
		end
	end
end
kopia.Parent = workspace

-- obrys wpisany w ściany: ramka na każdej widocznej ścianie klocka (bez spodu), grubość ok. KRESKA studów
local i = 0
for _, p in kopia:GetDescendants() do
	if decale >= LIMIT_DECALI then
		break
	end
	if p:IsA("Part") and p.Shape == Enum.PartType.Block and p.Transparency < 0.3 and not POMIN_MATERIALY[p.Material]
		and p.Name ~= "Kontur" and math.max(p.Size.X, p.Size.Y, p.Size.Z) <= MAKS_BOK and not pomijanaGrupa(p, kopia) then
		local s = p.Size
		for _, w in {
			{ Enum.NormalId.Top, s.X, s.Z }, { Enum.NormalId.Front, s.X, s.Y }, { Enum.NormalId.Back, s.X, s.Y },
			{ Enum.NormalId.Left, s.Z, s.Y }, { Enum.NormalId.Right, s.Z, s.Y },
		} do
			if w[2] >= MIN_SCIANA and w[3] >= MIN_SCIANA then
				local dc = Instance.new("Decal")
				dc.Name = "ObrysKlocka"
				dc.Face = w[1]
				dc.Texture = ramka(w[2], w[3])
				dc.Parent = p
				decale += 1
			end
		end
	elseif p:IsA("BasePart") then
		pominiete += 1
	end
	i += 1
	if i % 1500 == 0 then
		task.wait()
	end
end
kopia:SetAttribute("Decali", decale)
CH:SetWaypoint(CEL .. ": zbudowano")
local lista = {}
for k, v in wgWariantu do
	table.insert(lista, k .. " " .. v)
end
table.sort(lista)
return string.format("OK %s: części %d (bez %d listew Kontur), kolor odbielony %d, materiał płaski %d, ramek obrysu %d (części bez ramki %d); warianty: %s",
	CEL, n - kontury, kontury, odbielone, plaskie, decale, pominiete, table.concat(lista, ", "))
