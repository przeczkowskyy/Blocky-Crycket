--!strict
--[[
	ObrysyOkien — lekkie ciemne obrysy okien i paneli w oknach (Paweł 21.12.2026: „dodanie ciemnych outlinów okien
	lekkich, żeby były odróżniane … tak żeby okna się nie zlewały”). Wzór: panele ekranu wyboru klasy i rasy, które mają
	już granatowy obrys.

	Jedno miejsce dla wszystkich okien, bez zmian w ich skryptach i bez nowych grafik:
	  • płyty okien (płyta Candy Sky z banerem, płyta drzewka, płyta petów, płyta ekwipunku) — obrys zewnętrznego
	    brzegu i jasnych pól wpieczonych w płytę (prostokąty zmierzone z grafik płyt, w ułamkach płyty);
	  • jasne panele z części Candy Sky (panel Indexu i kuźni, karta, okienko, fiolet, wiersze questów i statystyk,
	    karty sklepu …) — UICorner o promieniu rogu grafiki + UIStroke;
	  • karty podpowiedzi (przedmiot, heks drzewka, umiejętność; Paweł 22.12.2026: „outliny … nawet na takie karty
	    podpowiedzi”) — ta sama rama Kit.Karta, obrys na zewnątrz i nie cieńszy niż 2,5 px ekranu, bo karta leży na jasnym
	    oknie, a kreska wpieczona w ramę ma po zmniejszeniu ok. 1 px;
	  • panele z ramek (Frame) z jasnoniebieskim obrysem — obrys przyciemniony do granatu.
	Obrysy chudną razem z oknem (UIScale panelu, D-257). Z HUD tylko pola szuflady questów; ekran wyboru klasy bez zmian.
	Cofnięcie: usunąć ten skrypt (StarterPlayerScripts.Client.ObrysyOkienClient).
]]
local Players = game:GetService("Players")
local pg = Players.LocalPlayer:WaitForChild("PlayerGui")

local KOLOR = Color3.fromHex("1C2D57") -- granat jak obrys paneli wyboru klasy
local PRZEZR = 0.08
local GRUBY, SREDNI, CIENKI = 5, 3.5, 2.5 -- px projektu (okno ok. 0,6 na komputerze, 0,32–0,37 na telefonie)
local POMIJANE = { ClassSelect = true, Awans = true }

-- płyty okien: obraz pierwszego kafla → szerokość i wysokość płyty w px oraz ramki { x, y, w, h, róg, grubość }; pierwsza
-- ramka to brzeg płyty (bez banera): leży POD kaflami i obrys idzie na zewnątrz, więc baner wpieczony w płytę go zasłania
-- (pomiar 21.12.2026 z assets/processed: CandyOkna/OknoPlyta, CandyDrzewko/DrzOkno, CandyKit/CandyOkno, CandyEq/EqOkno)
type Ramka = { number }
local PLYTA_CANDY = { 1726, 1000, { { 0, 51, 1726, 949, 48, GRUBY }, { 54, 148, 1621, 796, 31, SREDNI } } }
local PLYTY: { [string]: { any } } = {
	["rbxassetid://94782618573775"] = PLYTA_CANDY, -- Index, kuźnia, enchanter, questy, sklep, opcje
	["rbxassetid://121459153696156"] = PLYTA_CANDY, -- drzewko umiejętności
	["rbxassetid://94256376160938"] = { 1740, 1000, { { 0, 51, 1727, 949, 48, GRUBY }, { 54, 148, 1622, 796, 31, SREDNI } } }, -- pety
	["rbxassetid://110823383699361"] = { 1520, 872, { { 11, 47, 1497, 808, 44, GRUBY }, { 61, 136, 621, 479, 31, SREDNI },
		{ 711, 136, 761, 678, 31, SREDNI }, { 60, 632, 620, 182, 31, SREDNI } } }, -- ekwipunek
}

-- jasne części paneli: obraz → { szerokość, wysokość, promień rogu } w px obrazu zapisanego w Roblox;
-- czwarta liczba = karta nad oknem: obrys na zewnątrz, co najmniej tyle px ekranu
local PANELE: { [string]: { number } } = {
	["rbxassetid://75055299153127"] = { 640, 208, 44 }, -- Okna.Indeks.Panel (Index, opcje, sklep)
	["rbxassetid://71001416299166"] = { 640, 209, 41 }, -- Okna.Indeks.PanelZloty
	["rbxassetid://92587440763169"] = { 320, 692, 44 }, -- Kuznia.Panel
	["rbxassetid://126739336699113"] = { 512, 353, 48 }, -- Kuznia.Fiolet (stół enchantera i sakwy)
	["rbxassetid://134370801036091"] = { 512, 532, 51 }, -- Kuznia.Karta (biała karta)
	["rbxassetid://94495014986125"] = { 512, 795, 68 }, -- Kuznia.Okienko
	["rbxassetid://126569177597235"] = { 512, 226, 27 }, -- Kuznia.InfoKarta
	["rbxassetid://125736290300300"] = { 330, 552, 34 }, -- Questy.Panel
	["rbxassetid://117667431527032"] = { 640, 218, 34 }, -- Okna.Sklep.Karta
	["rbxassetid://128639849575076"] = { 256, 243, 38 }, -- Okna.Sklep.RamkaIkony
	["rbxassetid://78283084550214"] = { 686, 120, 58 }, -- Kuznia.Wiersz (wiersz statystyki)
	["rbxassetid://96353702680230"] = { 686, 120, 58 }, -- Kuznia.WierszZloty
	["rbxassetid://140490342502125"] = { 512, 568, 52, 2.5 }, -- Karta.Rama (podpowiedzi: przedmiot, heks, umiejętność)
}

-- panele sklejone z kawałków (CandyMale.plytka), które mają dostać JEDEN obrys na całość: obraz → róg w px projektu
local KAWALKI: { [string]: number } = {
	["rbxassetid://114994036111675"] = 22, -- Questy.Wiersz (wiersz tablicy questów)
}

local function ustawPolozenie(s: UIStroke)
	pcall(function()
		(s :: any).BorderStrokePosition = (Enum :: any).BorderStrokePosition.Inner
	end)
end

local function obrys(rodzic: Instance, grubosc: number, naZewnatrz: boolean?): UIStroke
	local s = Instance.new("UIStroke")
	s.Name = "ObrysOkna"
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Color = KOLOR
	s.Transparency = PRZEZR
	s.Thickness = grubosc
	if not naZewnatrz then
		ustawPolozenie(s)
	end
	s.Parent = rodzic
	return s
end

-- iloczyn UIScale przodków (z animacją otwierania) — rozmiar elementu w px projektu = AbsoluteSize / skala
local function skala(o: Instance): number
	local k = 1
	local p: Instance? = o
	while p and not p:IsA("ScreenGui") do
		local u = p:FindFirstChildOfClass("UIScale")
		if u then
			k *= u.Scale
		end
		p = p.Parent
	end
	return if k > 0.001 then k else 1
end

local function plyta(kafel: ImageLabel, dane: { any })
	local pojemnik = kafel.Parent
	if not pojemnik or pojemnik:GetAttribute("ObrysPlyty") then
		return
	end
	pojemnik:SetAttribute("ObrysPlyty", true)
	-- kafle i dzieci okna mają ZIndex co najmniej 1: brzeg płyty z ZIndex 0 leży pod nimi
	kafel.ZIndex = math.max(kafel.ZIndex, 1)
	local PW, PH = dane[1], dane[2]
	-- ramki liczone od pierwszego kafla (lewa górna ćwiartka płyty), nie od pojemnika: na telefonie drzewko ma panel
	-- większy niż płyta i kafle przesunięte, więc obrys idzie za kaflami (także gdy układ zmieni się po obrocie ekranu)
	local ramki: { { any } } = {}
	for i, r in ipairs(dane[3] :: { Ramka }) do
		local f = Instance.new("Frame")
		f.Name = "ObrysPlyty" .. i
		f.BackgroundTransparency = 1
		f.Active = false
		f.ZIndex = if i == 1 then kafel.ZIndex - 1 else kafel.ZIndex
		local c = Instance.new("UICorner")
		c.CornerRadius = UDim.new(0, r[5])
		c.Parent = f
		obrys(f, r[6], i == 1)
		f.Parent = pojemnik
		table.insert(ramki, { f, r })
	end
	local function ustaw()
		local b, k = kafel.Position, kafel.Size
		local sx, sy = k.X, k.Y
		for _, para in ipairs(ramki) do
			local f, r = para[1], para[2]
			local fx, fy, fw, fh = 2 * r[1] / PW, 2 * r[2] / PH, 2 * r[3] / PW, 2 * r[4] / PH
			f.Position = UDim2.new(b.X.Scale + sx.Scale * fx, b.X.Offset + sx.Offset * fx, b.Y.Scale + sy.Scale * fy, b.Y.Offset + sy.Offset * fy)
			f.Size = UDim2.new(sx.Scale * fw, sx.Offset * fw, sy.Scale * fh, sy.Offset * fh)
		end
	end
	kafel:GetPropertyChangedSignal("Position"):Connect(ustaw)
	kafel:GetPropertyChangedSignal("Size"):Connect(ustaw)
	ustaw()
end

local panel: (GuiObject, { number }) -> ()
panel = function(o: GuiObject, dane: { number })
	if o:GetAttribute("ObrysPanelu") then
		return
	end
	o:SetAttribute("ObrysPanelu", true)
	-- 22.12.2026: UICorner na obrazie 9-slice zaokrągla każdy z dziewięciu kawałków osobno, więc w panelu robiły się
	-- dziury w kształcie gwiazdek (karty, wiersze Indexu). Taki obraz dostaje obrys na osobnej, pustej ramce w środku.
	local cel: GuiObject = o
	if (o :: any).ScaleType == Enum.ScaleType.Slice and not o:FindFirstChildOfClass("UICorner") then
		if o:FindFirstChildWhichIsA("UILayout") or o:FindFirstChildOfClass("UIPadding") then
			o:SetAttribute("ObrysPanelu", "pominiety") -- ramka w środku przesunęłaby układ dzieci
			return
		end
		local f = Instance.new("Frame")
		f.Name = "ObrysPanelu"
		f.BackgroundTransparency = 1
		f.Active = false
		f.Size = UDim2.fromScale(1, 1)
		local g = o:FindFirstAncestorWhichIsA("LayerCollector")
		f.ZIndex = if g and g.ZIndexBehavior == Enum.ZIndexBehavior.Global then o.ZIndex else 0
		f.Parent = o
		-- okno, które czyści dzieci panelu przy odświeżeniu, nie może zabrać obrysu na stałe
		f.Destroying:Connect(function()
			task.defer(function()
				if o.Parent then
					o:SetAttribute("ObrysPanelu", nil)
					panel(o, dane)
				end
			end)
		end)
		cel = f
	end
	local rog = cel:FindFirstChildOfClass("UICorner")
	local wlasny = rog == nil
	if wlasny then
		rog = Instance.new("UICorner")
		rog.Name = "ObrysRog"
		rog.Parent = cel
	end
	local naEkranie = dane[4]
	local s = obrys(cel, SREDNI, naEkranie ~= nil)
	local function dopasuj()
		local k = skala(o)
		local w, h = o.AbsoluteSize.X / k, o.AbsoluteSize.Y / k
		if w < 2 or h < 2 then
			return
		end
		s.Thickness = if naEkranie then math.clamp(naEkranie / k, SREDNI, 7) elseif math.min(w, h) < 140 then CIENKI else SREDNI
		if wlasny and rog then
			local im = o :: any
			local r = if im.ScaleType == Enum.ScaleType.Slice then dane[3] * im.SliceScale else dane[3] * math.min(w / dane[1], h / dane[2])
			rog.CornerRadius = UDim.new(0, math.floor(math.min(r, w / 2, h / 2)))
		end
	end
	o:GetPropertyChangedSignal("AbsoluteSize"):Connect(dopasuj)
	dopasuj()
end

-- kawałek → pojemnik „Tlo” → panel: pusta ramka nad kawałkami, pod treścią panelu
local function panelZKawalkow(kawalek: Instance, rog: number)
	local tlo = kawalek.Parent
	local o = tlo and tlo.Parent
	if not o or not o:IsA("GuiObject") or o:GetAttribute("ObrysPanelu") then
		return
	end
	o:SetAttribute("ObrysPanelu", true)
	local f = Instance.new("Frame")
	f.Name = "ObrysPanelu"
	f.BackgroundTransparency = 1
	f.Active = false
	f.Size = UDim2.fromScale(1, 1)
	f.ZIndex = o.ZIndex
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, rog)
	c.Parent = f
	obrys(f, CIENKI)
	f.Parent = o
end

-- jasnoniebieski obrys ramki-panelu (np. 83B1D5, 96BEE6, 96C4E8) → granat
local function jasnyNiebieski(c: Color3): boolean
	return c.B > 0.78 and c.G > 0.6 and c.R < 0.72 and (0.3 * c.R + 0.59 * c.G + 0.11 * c.B) > 0.6
end

local function ramka(s: UIStroke)
	local p = s.Parent
	if not p or not p:IsA("GuiObject") or p:IsA("TextLabel") or p:IsA("TextButton") or p:IsA("TextBox") then
		return
	end
	-- tryb Contextual na ramce (nie napisie) też obrysowuje brzeg — tak są zbudowane panele okna petów
	if s.Name == "ObrysOkna" or not jasnyNiebieski(s.Color) then
		return
	end
	local function sprawdz()
		local k = skala(p)
		local w, h = p.AbsoluteSize.X / k, p.AbsoluteSize.Y / k
		if w >= 120 and h >= 40 and s:GetAttribute("ObrysRamki") == nil then
			s:SetAttribute("ObrysRamki", true)
			s.Color = KOLOR
			s.Transparency = math.min(s.Transparency, PRZEZR)
			s.Thickness = math.max(s.Thickness, 3)
		end
	end
	sprawdz()
	if s:GetAttribute("ObrysRamki") == nil then
		local pol: RBXScriptConnection? = nil
		pol = p:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
			sprawdz()
			if s:GetAttribute("ObrysRamki") ~= nil and pol then
				pol:Disconnect()
			end
		end)
	end
end

local function zbadaj(d: Instance)
	if d:IsA("ImageLabel") or d:IsA("ImageButton") then
		local obraz = (d :: any).Image
		local pl = PLYTY[obraz]
		if pl and d:IsA("ImageLabel") then
			plyta(d, pl)
			return
		end
		-- Karol 22.12 (zadanie: ramki w walce): panel sklejony z kawałków grafiki (ImageRect: ramki walki z CandyWalki,
		-- CandyMale) — obrys każdego kawałka z osobna rysował kratkę na ramce, więc kawałki pomijamy
		if KAWALKI[obraz] then
			panelZKawalkow(d, KAWALKI[obraz])
			return
		end
		local pa = if (d :: any).ImageRectSize == Vector2.zero then PANELE[obraz] else nil
		if pa then
			panel(d :: GuiObject, pa)
		end
	elseif d:IsA("UIStroke") then
		ramka(d)
	end
end

local function okno(g: Instance)
	if not g:IsA("ScreenGui") then
		return
	end
	if g.Name == "HUD" then -- z HUD tylko szuflada questów (jasne pola na jasnym panelu)
		local function pole(d: Instance)
			if d:IsA("UIStroke") and d:FindFirstAncestor("QuestDrawer") then
				ramka(d)
			end
		end
		g.DescendantAdded:Connect(function(d)
			task.defer(pole, d)
		end)
		for _, d in ipairs(g:GetDescendants()) do
			pole(d)
		end
		return
	end
	if POMIJANE[g.Name] then
		return
	end
	g.DescendantAdded:Connect(function(d)
		task.defer(zbadaj, d) -- właściwości (Image, kolor obrysu) bywają ustawiane tuż po dodaniu
	end)
	for _, d in ipairs(g:GetDescendants()) do
		zbadaj(d)
	end
end

pg.ChildAdded:Connect(okno)
for _, g in ipairs(pg:GetChildren()) do
	okno(g)
end
