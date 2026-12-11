--!strict
--[[
	ObrysKlockowClient — cienka ciemna kreska na krawędziach każdego klocka w krainach (sesja główna 29.11.2026, Paweł:
	„żeby tekstury miały taki kreskowy charakter, żeby miały delikatny, ciemny obrys na krańcach każda… na stałe,
	nie silnikiem”; Karol: „zrób wszystko co konieczne”).

	Jak: na każdą widoczną ścianę klocka (Part, kształt Block; bez spodu) kładzie Decal z przezroczystą ramką
	(assets/processed/ObrysCienki/Cienka_u*_v*.png z tools/ramki_obrysu.py, wgrane 30.11; wcześniej grubsze
	assets/processed/Obrys/Ramka_u*_v*.png). Decal rozciąga się na całą ścianę, więc grubość kreski zależy od rozmiaru
	ściany — dlatego jest 6 × 6 ramek o różnej grubości w poziomie (u) i pionie (v), a skrypt wybiera tę, która daje
	ok. KRESKA studów. Od 30.11 krainy są w stylu płaskim (sam kolor, bez tekstur; swiat/biomy/styl_lowpoly.json,
	tryb „plaski”) — ta ramka jest ich jedynym obrysem. Highlight odpada (limit 31 w silniku, foldery map), SelectionBox też
	(rysuje tylne krawędzie jak drut).

	Tylko lokalnie u gracza i tylko w promieniu PROMIEN od kamery (siatka komórek, odświeżanie co ODSTEP s,
	najwyżej BUDZET ścian na krok), bo krainy mają po ok. 5–6 tys. części, a gra ma włączony streaming.
	Wyłącznik: atrybut workspace „ObrysKlockow” = false (np. w ustawieniach grafiki) — kreski znikają.
	Pomija: grunt i ścieżkę (Teren, Sciezka), znaczniki (Punkty, Piny), listwy konturu („Kontur”), postacie
	(przodek z Humanoidem), części przezroczyste ≥ 0,3, Neon/Glass/ForceField, kule, walce, kliny i bryły > 40 st.
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

-- 11.12.2026: Las w stylu Candy Sky (Paweł: „Bez ciemnych obwódek”, swiat/biomy/styl_candy.py) — bez ramek; Bagno
-- i Dżungla tracą je po swoim etapie, a gdy lista będzie pusta, ten skrypt do usunięcia
local KONTENERY = { "BagnoPas", "DzunglaPas" }
local POMIN_GRUPY = { Teren = true, Sciezka = true, Punkty = true, Piny = true }
local POMIN_MATERIALY = { [Enum.Material.Neon] = true, [Enum.Material.Glass] = true, [Enum.Material.ForceField] = true }
local KRESKA = 0.06 -- studów (30.11: Paweł — „znacznie cieńsze obrysy takie jak np na modelu gracza”; było 0,13)
local PROMIEN = 110 -- 29.11: próba w Play przy 200 dała ok. 7400 decali; 30.11 kreska 0,06 — dalej niż ok. 100 st jest cieńsza niż pół piksela
local ZAPAS = 30 -- histereza: kreski znikają dopiero za PROMIEN + ZAPAS
local KOMORKA = 32
local ODSTEP = 0.4
local BUDZET = 500
local MAKS_BOK = 40

-- cienkie ramki (tools/ramki_obrysu.py → assets/processed/ObrysCienki, wgrane 30.11.2026); klucz u<i>_v<j>
local RAMKI: { [string]: number } = {
	["u0_v0"] = 106303028987554, ["u0_v1"] = 79390360067344, ["u0_v2"] = 80271489866713,
	["u0_v3"] = 132368498554461, ["u0_v4"] = 118094066696775, ["u0_v5"] = 86000906854843,
	["u1_v0"] = 104308950121183, ["u1_v1"] = 138623288288073, ["u1_v2"] = 92333292738157,
	["u1_v3"] = 98949607216015, ["u1_v4"] = 134142776547021, ["u1_v5"] = 103877156773614,
	["u2_v0"] = 137368628989149, ["u2_v1"] = 109555921973019, ["u2_v2"] = 70422744587073,
	["u2_v3"] = 93891259799583, ["u2_v4"] = 114992815795268, ["u2_v5"] = 109946812911754,
	["u3_v0"] = 82868910093241, ["u3_v1"] = 80900218111714, ["u3_v2"] = 98306391091740,
	["u3_v3"] = 89852555814062, ["u3_v4"] = 123924330419377, ["u3_v5"] = 133714951588719,
	["u4_v0"] = 82953351756542, ["u4_v1"] = 91229309014399, ["u4_v2"] = 122945447398060,
	["u4_v3"] = 137309452695952, ["u4_v4"] = 137680990424609, ["u4_v5"] = 79486826795222,
	["u5_v0"] = 103550021036148, ["u5_v1"] = 98944659778957, ["u5_v2"] = 130839709376767,
	["u5_v3"] = 80895372290119, ["u5_v4"] = 80533993435121, ["u5_v5"] = 128294829182205,
}
local FR = { 0.0015, 0.0035, 0.008, 0.019, 0.044, 0.1 } -- ułamek boku ramki na kreskę (jak FR w tools/ramki_obrysu.py)

local function stopien(f: number): number
	local best, bi = math.huge, 1
	for i, x in FR do
		local e = math.abs(math.log(f / x))
		if e < best then
			best, bi = e, i
		end
	end
	return bi - 1
end

local function ramka(szer: number, wys: number): string
	return "rbxassetid://" .. tostring(RAMKI[string.format("u%d_v%d", stopien(KRESKA / szer), stopien(KRESKA / wys))])
end

type Wpis = { czesc: Part, sciany: { { any } }, kom: number, kreski: { Decal }? }

local wpisy: { [Part]: Wpis } = {}
local komorki: { [number]: { [Part]: boolean } } = {}
local aktywne: { [Part]: boolean } = {}

-- część schowana w trakcie gry (np. skrzydła bramy po otwarciu: KlientPasa i nakładka bram krain chowają je przez
-- LocalTransparencyModifier) — Decal nie dziedziczy przezroczystości części, więc bez tego ramki wisiały w otwartej
-- bramie jak druty (Paweł 30.11: „żeby nie było tych kresek po otwarciu się bramy”)
local function schowana(p: Part): boolean
	return p.Transparency >= 0.3 or p.LocalTransparencyModifier >= 0.3
end

local function klucz(p: Vector3): number
	return math.floor(p.X / KOMORKA) * 65536 + math.floor(p.Z / KOMORKA)
end

local function nadaje(p: Instance, kontener: Instance): boolean
	if not p:IsA("Part") or p.Shape ~= Enum.PartType.Block then
		return false
	end
	if p.Transparency >= 0.3 or POMIN_MATERIALY[p.Material] or p.Name == "Kontur" then
		return false
	end
	local s = p.Size
	if math.max(s.X, s.Y, s.Z) > MAKS_BOK then
		return false
	end
	local x: Instance? = p.Parent
	while x and x ~= kontener do
		if POMIN_GRUPY[x.Name] or x:FindFirstChildOfClass("Humanoid") then
			return false
		end
		if x.Parent == kontener and POMIN_GRUPY[x.Name] then
			return false
		end
		x = x.Parent
	end
	return true
end

local function dodaj(p: Part)
	if wpisy[p] then
		return
	end
	local s = p.Size
	local sciany = {}
	for _, w in {
		{ Enum.NormalId.Top, s.X, s.Z }, { Enum.NormalId.Front, s.X, s.Y }, { Enum.NormalId.Back, s.X, s.Y },
		{ Enum.NormalId.Left, s.Z, s.Y }, { Enum.NormalId.Right, s.Z, s.Y },
	} do
		if w[2] >= 0.6 and w[3] >= 0.6 then
			table.insert(sciany, { w[1], ramka(w[2], w[3]) })
		end
	end
	if #sciany == 0 then
		return
	end
	local k = klucz(p.Position)
	wpisy[p] = { czesc = p, sciany = sciany, kom = k, kreski = nil }
	komorki[k] = komorki[k] or {}
	komorki[k][p] = true
end

local function zgas(p: Part)
	local w = wpisy[p]
	if w and w.kreski then
		for _, d in w.kreski do
			d:Destroy()
		end
		w.kreski = nil
	end
	aktywne[p] = nil
end

local function usun(p: Instance)
	local w = wpisy[p :: Part]
	if not w then
		return
	end
	zgas(p :: Part)
	local c = komorki[w.kom]
	if c then
		c[p :: Part] = nil
	end
	wpisy[p :: Part] = nil
end

local function zapal(p: Part): number
	local w = wpisy[p]
	if not w or w.kreski then
		return 0
	end
	local lista = {}
	for _, sc in w.sciany do
		local d = Instance.new("Decal")
		d.Name = "ObrysKlocka"
		d.Face = sc[1] :: Enum.NormalId
		d.Texture = sc[2] :: string
		d.Parent = p
		table.insert(lista, d)
	end
	w.kreski = lista
	aktywne[p] = true
	return #lista
end

local function podepnij(kontener: Instance)
	for _, d in kontener:GetDescendants() do
		if nadaje(d, kontener) then
			dodaj(d :: Part)
		end
	end
	kontener.DescendantAdded:Connect(function(d)
		if nadaje(d, kontener) then
			dodaj(d :: Part)
		end
	end)
	kontener.DescendantRemoving:Connect(usun)
end

for _, n in KONTENERY do
	task.spawn(function()
		local k = workspace:WaitForChild(n, 120)
		if k then
			podepnij(k)
		end
	end)
end

local function wlaczone(): boolean
	return workspace:GetAttribute("ObrysKlockow") ~= false
end

-- pętla: kreski w promieniu od kamery, z histerezą i budżetem na krok
local kamera = workspace.CurrentCamera
local _ = Players.LocalPlayer
while true do
	task.wait(ODSTEP)
	kamera = workspace.CurrentCamera
	if not kamera then
		continue
	end
	if not wlaczone() then
		for p in aktywne do
			zgas(p)
		end
		continue
	end
	local poz = kamera.CFrame.Position
	local k0 = klucz(poz)
	local zasieg = math.ceil(PROMIEN / KOMORKA)
	local budzet = BUDZET
	-- zapal blisko
	for dx = -zasieg, zasieg do
		for dz = -zasieg, zasieg do
			local c = komorki[k0 + dx * 65536 + dz]
			if c then
				for p in c do
					if not aktywne[p] and p.Parent and not schowana(p) and (p.Position - poz).Magnitude <= PROMIEN then
						budzet -= zapal(p)
						if budzet <= 0 then
							break
						end
					end
				end
			end
			if budzet <= 0 then
				break
			end
		end
		if budzet <= 0 then
			break
		end
	end
	-- zgaś daleko
	local granica = PROMIEN + ZAPAS
	for p in aktywne do
		if not p.Parent or schowana(p) or (p.Position - poz).Magnitude > granica then
			zgas(p)
		end
	end
	if RunService:IsStudio() then
		workspace:SetAttribute("ObrysKlockowAktywne", (function()
			local n = 0
			for _ in aktywne do
				n += 1
			end
			return n
		end)())
	end
end
