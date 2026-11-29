-- Poglądowe ciemne obrysy mapy, NPC i stworzeń — tylko w bieżącej rozgrywce i tylko u gracza (Paweł 29.11: „dodaj
-- mi poglądowo ciemne obrysy na mapę w tej sesji oraz na stworzenia, NPC”). Nic nie jest zapisywane w miejscu ani
-- w plikach Karola: obrysy (Highlight) powstają po stronie klienta i znikają po zatrzymaniu Play.
--   Uruchomienie w trakcie Play: python tools/studio_mcp.py luau tools/studio/obrysy_podglad.luau --dm Client
--   Wyłączenie w tej samej rozgrywce: atrybut gracza ObrysyPodglad = false.
-- Limit silnika: naraz rysuje się najwyżej 31 Highlightów. Dlatego obrysy dostaje tylko ok. 24 najbliższych kamerze
-- obiektów (budynki, drzewa, skały, NPC, potwory, pety), a lista odświeża się co pół sekundy, gdy gracz idzie dalej.
-- Obrysy sali wyboru klasy i planszy mistrza gier są na ten czas wyłączane, gdy kamera jest od nich daleko.
local Players = game:GetService("Players")
local player = Players.LocalPlayer
local TUSZ = Color3.fromRGB(46, 32, 34)
local LIMIT = 31
local ZASIEG = 170
local POMIN = { Teren = true, Tlo = true, Niewidzialne = true, Chmury = true, Kulisy = true, Przejscia = true, Punkty = true,
	Sciezka = true, Start = true, Efekty = true, Zdalne = true, Sygnaly = true, Moduly = true }
local ZRODLA = { "MiasteczkoBazar", "MiasteczkoBazarGra", "NpcLokalni", "LasPas", "LasPasGra", "BagnoPas", "BagnoPasGra",
	"DzunglaPas", "DzunglaPasGra", "PetyProba", "KowalProba", "JajkaBiomowPodglad", "JajkoKorowePodglad", "TestPostaci" }
local OBCE = { "WyborKlasy", "MistrzGierPlansza3D" } -- ich obrysy wyłączamy, gdy kamera jest daleko

-- poprzednie uruchomienie w tej rozgrywce kończy się samo (inny numer przebiegu)
local przebieg = (player:GetAttribute("ObrysyPrzebieg") or 0) + 1
player:SetAttribute("ObrysyPrzebieg", przebieg)
for _, d in ipairs(workspace:GetDescendants()) do
	if d:IsA("Highlight") and d.Name == "ObrysPodglad" then
		d:Destroy()
	end
end
player:SetAttribute("ObrysyPodglad", true)
local kandydaci: { Model } = {}
local function zbierz()
	kandydaci = {}
	local function przejdz(o: Instance, glebokosc: number)
		for _, c in ipairs(o:GetChildren()) do
			if not POMIN[c.Name] then
				if c:IsA("Model") and c ~= player.Character then
					local ok, _, s = pcall(function()
						return c:GetBoundingBox()
					end)
					local m = ok and math.max(s.X, s.Y, s.Z) or 0
					if m >= 1.5 and m <= 120 then
						table.insert(kandydaci, c)
					elseif m > 120 and glebokosc < 4 then
						przejdz(c, glebokosc + 1) -- za duży (np. cały pas): obrysy na jego częściach
					end
				elseif c:IsA("Folder") and glebokosc < 4 then
					przejdz(c, glebokosc + 1)
				end
			end
		end
	end
	for _, n in ipairs(ZRODLA) do
		local f = workspace:FindFirstChild(n)
		if f then
			przejdz(f, 0)
		end
	end
end

local nasze: { [Model]: Highlight } = {}
local wylaczoneObce: { [Highlight]: boolean } = {}
local function sprzataj()
	for _, h in pairs(nasze) do
		h:Destroy()
	end
	nasze = {}
	for h in pairs(wylaczoneObce) do
		if h.Parent then
			h.Enabled = true
		end
	end
	wylaczoneObce = {}
end

local licznikZbierania = 0
task.spawn(function()
	while player:GetAttribute("ObrysyPodglad") ~= false and player:GetAttribute("ObrysyPrzebieg") == przebieg do
		licznikZbierania -= 1
		if licznikZbierania <= 0 then
			zbierz()
			licznikZbierania = 6 -- co ok. 3 s nowe potwory i pety
		end
		local kam = workspace.CurrentCamera.CFrame.Position
		-- obce obrysy daleko od kamery: wyłączone na czas podglądu
		for _, n in ipairs(OBCE) do
			local f = workspace:FindFirstChild(n, true)
			if f then
				local ok, cf = pcall(function()
					return (f :: any):GetPivot()
				end)
				local daleko = not ok or (cf.Position - kam).Magnitude > 60 -- plansza mistrza: tylko przy stole
				for _, d in ipairs(f:GetDescendants()) do
					if d:IsA("Highlight") then
						if daleko and d.Enabled then
							d.Enabled = false
							wylaczoneObce[d] = true
						elseif not daleko and wylaczoneObce[d] then
							d.Enabled = true
							wylaczoneObce[d] = nil
						end
					end
				end
			end
		end
		-- ile miejsc zostało w limicie
		local inne = 0
		for _, d in ipairs(workspace:GetDescendants()) do
			if d:IsA("Highlight") and d.Enabled and d.Name ~= "ObrysPodglad" then
				inne += 1
			end
		end
		local miejsc = math.max(0, LIMIT - 1 - inne)
		-- najbliższe obiekty
		local lista = {}
		for _, m in ipairs(kandydaci) do
			if m.Parent and not m:FindFirstChildOfClass("Highlight") or (m.Parent and nasze[m]) then
				local ok, cf, s = pcall(function()
					return m:GetBoundingBox()
				end)
				if ok then
					local d = (cf.Position - kam).Magnitude - s.Magnitude / 2
					-- stworzenia i NPC mają pierwszeństwo przed drzewami i płotami (potwory krain stoją w *PasGra/Widoki)
					local p = m.Parent
					if p and (p.Name == "Widoki" or p.Name == "PetyLokalne" or p.Name == "NpcLokalni" or p.Name == "TestPostaci") then
						d -= 80
					end
					if d < ZASIEG then
						table.insert(lista, { m = m, d = d })
					end
				end
			end
		end
		table.sort(lista, function(a, b)
			return a.d < b.d
		end)
		local wybrane: { [Model]: boolean } = {}
		for i = 1, math.min(miejsc, #lista) do -- „inne” nie liczy naszych, więc miejsc to cały przydział dla nas
			wybrane[lista[i].m] = true
		end
		for m, h in pairs(nasze) do
			if not wybrane[m] or not m.Parent then
				h:Destroy()
				nasze[m] = nil
			end
		end
		for m in pairs(wybrane) do
			if not nasze[m] then
				local h = Instance.new("Highlight")
				h.Name = "ObrysPodglad"
				h.FillTransparency, h.OutlineTransparency, h.OutlineColor = 1, 0.15, TUSZ
				h.DepthMode = Enum.HighlightDepthMode.Occluded
				h.Parent = m
				nasze[m] = h
			end
		end
		task.wait(0.5)
	end
	sprzataj()
end)
return "Obrysy poglądowe włączone (kandydatów: " .. #kandydaci .. "); wyłączenie: atrybut gracza ObrysyPodglad = false"
