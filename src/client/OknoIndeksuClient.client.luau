--!strict
--[[
	OknoIndeksuClient — okno Index (kolekcja) pod przyciskiem „Index” w HUD (Paweł 26.11).
	GUI: src/gui/OknoIndeksu.model.json (tools/okno_indeksu_build_gui.py, grafika tools/okno_indeksu_ui.py).

	Zakładka PETS: wszystkie pety do zdobycia, pogrupowane według krain (las, Bagno, Dżungla — kraina jajka, dane Karola
	przez src/server/Indeks.server.luau). Zdobyte: podobizna 3D w kolorach i ramka w kolorze rzadkości; niezdobyte:
	czarna sylwetka i „???”. Najechanie pokazuje rzadkość i umiejętność.
	Zakładka ITEMS: przedmioty z katalogu Karola (Shared.IndeksPrzedmioty) TYLKO dla klasy gracza (atrybut Class),
	pogrupowane według krain/stopni (Starter, Forest, Swamp, Jungle), z ikoną (Shared.IkonyPrzedmiotow) i poziomem.
	Pod nimi zbroje gładkie krain (Shared.ZbrojeGladkieIndeks, Paweł 4.12): zestaw po zestawie — zwykłe, epickie,
	legendarne, na końcu Unique; klik w kafelek przymierza część na kocie gracza (atrybut StrojKotaProba).

	Zakładki krain (Paweł 5.12): pasek FOREST / SWAMP / JUNGLE (+ UNIQUE w ITEMS) nad listą — każda pokazuje tylko
	pety i przedmioty swojej krainy (przedmioty startowe są w Forest, zestawy Unique bez krainy w UNIQUE).

	Otwieranie: przycisk „Index” (ReplicatedStorage.HUDButtonPressed). Zamykanie: X, tło, Esc, znów „Index”
	albo inny przycisk HUD.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("OknoIndeksu") :: ScreenGui
local panel = gui:WaitForChild("Panel") :: Frame
local lista = panel:WaitForChild("List") :: ScrollingFrame
local postep = panel:WaitForChild("Progress") :: TextLabel
local podpis = panel:WaitForChild("Hint") :: TextLabel
local tabPets = panel:WaitForChild("TabPets") :: ImageButton
local tabItems = panel:WaitForChild("TabItems") :: ImageButton
local art = gui:WaitForChild("Art")
local OBRAZ_AKTYWNA = (art:WaitForChild("TabActive") :: StringValue).Value
local OBRAZ_ZWYKLA = (art:WaitForChild("TabIdle") :: StringValue).Value

local Shared = RS:WaitForChild("Shared")
local Przedmioty = require(Shared:WaitForChild("IndeksPrzedmioty")) :: any
local okIk, Ikony = pcall(function()
	return require(Shared:WaitForChild("IkonyPrzedmiotow"))
end)
if not okIk or type(Ikony) ~= "table" then
	Ikony = {}
end

local Podpowiedz = require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu"))

local CIEMNY = Color3.fromHex("4A2E1A")
local KREMOWY = Color3.fromHex("FCE3B0")
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local FONT_MALY = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Bold)
local NAZWY_STOPNI = { start = "STARTER", las = "FOREST", bagno = "SWAMP", dzungla = "JUNGLE" }
local KOLOR_STOPNIA = { start = "B8C2CC", las = "6BD66B", bagno = "4FB3FF", dzungla = "FFC23D" }
local SLOTY = { Weapon = "Weapon", OffHand = "Off-hand", Helmet = "Helmet", Chest = "Chest", Gloves = "Gloves",
	Belt = "Belt", Boots = "Boots" }
local KOLEJNOSC_SLOTOW = { Weapon = 1, OffHand = 2, Helmet = 3, Chest = 4, Gloves = 5, Belt = 6, Boots = 7 }

local otwarte = false
local zakladka = "pets"
local kraina = "las" -- wybrana zakładka krainy (las / bagno / dzungla / unique)
local KRAINY_PASKA = {
	{ id = "las", nazwa = "FOREST" },
	{ id = "bagno", nazwa = "SWAMP" },
	{ id = "dzungla", nazwa = "JUNGLE" },
	{ id = "unique", nazwa = "UNIQUE", tylkoItems = true },
}

-- Paweł 5.12: lewa ramka pierwszej kolumny była ucięta (obrys kafelka wychodzi poza listę, a lista nie miała lewego
-- marginesu) — margines z lewej i z góry, żeby obrysy kafelków i nagłówków mieściły się w polu przewijania
do
	local p = lista:FindFirstChildOfClass("UIPadding")
	if not p then
		p = Instance.new("UIPadding")
		p.Parent = lista
	end
	local pad = p :: UIPadding
	pad.PaddingLeft = UDim.new(0, 6)
	pad.PaddingTop = UDim.new(0, 5)
	pad.PaddingRight = UDim.new(0, 14)
end

-- pasek zakładek krain nad listą (lista zjeżdża niżej o wysokość paska)
local pasekKrain = Instance.new("Frame")
pasekKrain.Name = "RealmTabs"
pasekKrain.BackgroundTransparency = 1
pasekKrain.Position = UDim2.new(0.075, 0, 0.2193, 0)
pasekKrain.Size = UDim2.new(0.8412, 0, 0.056, 0)
pasekKrain.ZIndex = 6
do
	local l = Instance.new("UIListLayout")
	l.FillDirection = Enum.FillDirection.Horizontal
	l.Padding = UDim.new(0.015, 0)
	l.SortOrder = Enum.SortOrder.LayoutOrder
	l.VerticalAlignment = Enum.VerticalAlignment.Center
	l.Parent = pasekKrain
end
pasekKrain.Parent = panel
lista.Position = UDim2.new(0.075, 0, 0.2853, 0)
lista.Size = UDim2.new(0.8412, 0, 0.5393, 0)
local przyciskiKrain: { [string]: TextButton } = {}
local danePetow: any = nil

------------------------------------------------------------------ drobne elementy
local function etykieta(rodzic: Instance, tekst: string, rozmiar: UDim2, poz: UDim2, kolor: Color3, maks: number,
	font: Font?, obrys: number?): TextLabel
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Size, t.Position = rozmiar, poz
	t.Text = tekst
	t.TextColor3 = kolor
	t.FontFace = font or FONT
	t.TextScaled = true
	t.ZIndex = 8
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = maks
	c.Parent = t
	if obrys then
		local s = Instance.new("UIStroke")
		s.Thickness = obrys
		s.Color = Color3.fromHex("1A1008")
		s.Parent = t
	end
	t.Parent = rodzic
	return t
end

local function naglowek(tekst: string, kolor: string, kolejnosc: number, dopisek: string?)
	local f = Instance.new("Frame")
	f.Name = "Section_" .. tekst
	f.Size = UDim2.new(1, 0, 0, 38)
	f.BackgroundColor3 = Color3.fromHex("8A5A32")
	f.LayoutOrder = kolejnosc
	f.ZIndex = 6
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, 10)
	c.Parent = f
	local s = Instance.new("UIStroke")
	s.Thickness = 2
	s.Color = Color3.fromHex("3A2010")
	s.Parent = f
	local pasek = Instance.new("Frame")
	pasek.Size = UDim2.new(0, 10, 1, -10)
	pasek.Position = UDim2.new(0, 6, 0, 5)
	pasek.BackgroundColor3 = Color3.fromHex(kolor)
	pasek.ZIndex = 7
	local pc = Instance.new("UICorner")
	pc.CornerRadius = UDim.new(0, 4)
	pc.Parent = pasek
	pasek.Parent = f
	local t = etykieta(f, tekst, UDim2.new(0.6, 0, 0.78, 0), UDim2.new(0, 24, 0.11, 0), KREMOWY, 26, FONT, 2)
	t.TextXAlignment = Enum.TextXAlignment.Left
	if dopisek then
		local d = etykieta(f, dopisek, UDim2.new(0.38, -12, 0.6, 0), UDim2.new(0.62, 0, 0.2, 0), KREMOWY, 18, FONT_MALY)
		d.TextXAlignment = Enum.TextXAlignment.Right
	end
	f.Parent = lista
end

local function siatka(kolejnosc: number): Frame
	local f = Instance.new("Frame")
	f.Name = "Grid"
	f.BackgroundTransparency = 1
	f.Size = UDim2.new(1, 0, 0, 0)
	f.AutomaticSize = Enum.AutomaticSize.Y
	f.LayoutOrder = kolejnosc
	local g = Instance.new("UIGridLayout")
	g.CellSize = UDim2.new(0.155, 0, 0, 0)
	g.CellPadding = UDim2.new(0.014, 0, 0, 10)
	g.SortOrder = Enum.SortOrder.LayoutOrder
	g.HorizontalAlignment = Enum.HorizontalAlignment.Left
	g.Parent = f
	local function wysokosc()
		local szer = f.AbsoluteSize.X * 0.155
		g.CellSize = UDim2.new(0.155, 0, 0, math.floor(szer * 1.18))
	end
	f:GetPropertyChangedSignal("AbsoluteSize"):Connect(wysokosc)
	task.defer(wysokosc)
	f.Parent = lista
	return f
end

local function kafelek(rodzic: Frame, kolejnosc: number, ramka: Color3, tlo: Color3): (ImageButton, Frame)
	local b = Instance.new("ImageButton")
	b.BackgroundColor3 = tlo
	b.AutoButtonColor = false
	b.LayoutOrder = kolejnosc
	b.ZIndex = 6
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.12, 0)
	c.Parent = b
	local s = Instance.new("UIStroke")
	s.Thickness = 3
	s.Color = ramka
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = b
	local okno = Instance.new("Frame")
	okno.Name = "Picture"
	okno.BackgroundTransparency = 1
	okno.Size = UDim2.new(0.86, 0, 0.66, 0)
	okno.Position = UDim2.new(0.07, 0, 0.05, 0)
	okno.ZIndex = 7
	okno.Parent = b
	b.Parent = rodzic
	return b, okno
end

------------------------------------------------------------------ podobizna peta
local function podobizna(rodzic: Frame, petId: string, mam: boolean)
	local v = Instance.new("ViewportFrame")
	v.BackgroundTransparency = 1
	v.Size = UDim2.fromScale(1, 1)
	v.Ambient = Color3.fromHex("C8C8C8")
	v.LightColor = Color3.new(1, 1, 1)
	v.ZIndex = 7
	if not mam then
		v.ImageColor3 = Color3.new(0, 0, 0) -- sylwetka niezdobytego peta
		v.ImageTransparency = 0.25
	end
	v.Parent = rodzic
	local k = workspace:FindFirstChild("PetyProba")
	local mod = k and k:FindFirstChild("Moduly")
	local rig = mod and mod:FindFirstChild("RigPetow")
	local dane = mod and mod:FindFirstChild("Rig_" .. petId, true)
	if not (rig and rig:IsA("ModuleScript") and dane and dane:IsA("ModuleScript")) then
		return
	end
	local ok, model = pcall(function()
		local R = require(rig) :: any
		return (R.zbuduj(require(dane), 1, "Indeks " .. petId))
	end)
	if not ok or typeof(model) ~= "Instance" then
		return
	end
	local m = model :: Model
	m.Parent = v
	local cf, rozmiar = m:GetBoundingBox()
	local przod, bok = m:GetPivot().LookVector, m:GetPivot().RightVector
	local cam = Instance.new("Camera")
	cam.FieldOfView = 30
	local odl = math.max(rozmiar.X, rozmiar.Y, rozmiar.Z) * 2.3
	cam.CFrame = CFrame.lookAt(cf.Position + (przod * 0.9 + bok * 0.45).Unit * odl + Vector3.new(0, rozmiar.Y * 0.2, 0), cf.Position)
	cam.Parent = v
	v.CurrentCamera = cam
end

------------------------------------------------------------------ rysowanie
local function wyczysc()
	for _, x in ipairs(lista:GetChildren()) do
		if x:IsA("GuiObject") then
			x:Destroy()
		end
	end
	lista.CanvasPosition = Vector2.zero
end

-- pusta zakładka krainy: jedno zdanie zamiast pustej listy
local function pustaKraina(tekst: string)
	local t = etykieta(lista, tekst, UDim2.new(1, 0, 0, 60), UDim2.new(), CIEMNY, 24, FONT_MALY)
	t.Name = "Empty"
	t.LayoutOrder = 1
end

local function rysujPety()
	wyczysc()
	podpis.Text = "Hatch eggs in each land to collect pets"
	if not danePetow then
		postep.Text = "Loading..."
		return
	end
	if not danePetow.ok then
		postep.Text = danePetow.tekst or "Pets are not available yet"
		return
	end
	postep.Text = string.format("PETS COLLECTED %d / %d", danePetow.mam or 0, danePetow.wszystkich or 0)
	local n = 0
	for _, k in ipairs(danePetow.krainy) do
		if k.id ~= kraina then
			continue
		end
		local mam = 0
		for _, p in ipairs(k.pety) do
			if p.mam then
				mam += 1
			end
		end
		n += 1
		naglowek(k.nazwa, KOLOR_STOPNIA[k.id] or "6BD66B", n, string.format("%d / %d", mam, #k.pety))
		n += 1
		local g = siatka(n)
		for i, p in ipairs(k.pety) do
			local kolor = Color3.fromHex(p.kolor)
			local b, obraz = kafelek(g, i, if p.mam then kolor else Color3.fromHex("6A5040"),
				if p.mam then Color3.fromHex("FFF4DD") else Color3.fromHex("D9C3A0"))
			podobizna(obraz, p.id, p.mam)
			local nazwa = etykieta(b, if p.mam then p.nazwa else "???", UDim2.new(0.92, 0, 0.16, 0),
				UDim2.new(0.04, 0, 0.71, 0), CIEMNY, 16, FONT_MALY)
			nazwa.TextWrapped = true
			local r = etykieta(b, string.upper(p.rzadkoscNazwa), UDim2.new(0.92, 0, 0.11, 0), UDim2.new(0.04, 0, 0.86, 0),
				kolor, 13, FONT, 1)
			r.Name = "Rarity"
			b.MouseEnter:Connect(function()
				podpis.Text = (if p.mam then p.nazwa else "???") .. " — " .. p.rzadkoscNazwa .. ": " .. (p.skill or "")
			end)
		end
	end
	if n == 0 then
		pustaKraina("No pets in this land yet")
	end
end

local function klasaGracza(): string
	local k = player:GetAttribute("Class")
	return if type(k) == "string" and k ~= "" then k else "Warrior"
end

-- Paweł 29.11 („żeby tych starych itemów w ogóle nie było, tylko same te nowe”, „ikonki 2D, wycięte z referencji”):
-- gdy klasa gracza ma nowe zestawy w Shared.StrojeKota, zakładka ITEMS pokazuje TYLKO je — ikona 2D z arkusza, zestaw
-- po zestawie. Klik w kafelek = przymiarka na kocie gracza (atrybut gracza StrojKotaProba, tylko u tego gracza);
-- drugi klik zdejmuje. Klasa bez nowych zestawów (dziś Wojownik) widzi jeszcze stary katalog.
local okStroje, StrojeKota = pcall(function()
	return require(Shared:WaitForChild("StrojeKota", 5))
end)
local odswiezPrzedmioty: (() -> ())? = nil
local zachowajPrzewiniecie = false -- po przymiarce lista zostaje w tym samym miejscu

-- Paweł 4.12 („każda kraina po kolei dodawaj też do indeksu”): zbroje gładkie (wzory w ReplicatedStorage.ZbrojeKota,
-- ubiera je Shared.StrojeKotaSiatki) — zestawy klasy gracza według krain i rzadkości, pod zestawami Lasu. Przymiarka
-- tym samym atrybutem StrojKotaProba: część z nowej listy zastępuje część tego samego slotu z dowolnego modułu.
local okGladkie, Gladkie = pcall(function()
	return require(Shared:WaitForChild("ZbrojeGladkieIndeks", 5))
end)
local slotGladkiej: { [string]: string } = {}
if okGladkie and type(Gladkie) == "table" and type((Gladkie :: any).zestawy) == "table" then
	for _, z in ipairs((Gladkie :: any).zestawy) do
		for _, p in ipairs(z.przedmioty) do
			slotGladkiej[p.id] = p.slot
		end
	end
else
	okGladkie = false
end
local maStroje = okStroje and type(StrojeKota) == "table" and type((StrojeKota :: any).przedmioty) == "table"

local function slotPrzedmiotu(id: string): string?
	local d = if maStroje then (StrojeKota :: any).przedmioty[id] else nil
	return if d then d.slot else slotGladkiej[id]
end

-- id przedmiotów przymierzonych na kocie: znane modułowi StrojeKota (nazwa zestawu rozwinięta na części) i zbroje gładkie
local function noszone(): { string }
	local a = player:GetAttribute("StrojKotaProba")
	local w: { string } = {}
	if maStroje then
		for x in string.gmatch((StrojeKota :: any).znane(a), "[^,]+") do
			table.insert(w, x)
		end
	end
	if type(a) == "string" then
		for x in string.gmatch(a, "[^,%s]+") do
			if slotGladkiej[x] and not table.find(w, x) then
				table.insert(w, x)
			end
		end
	end
	return w
end

local function przymierz(id: string)
	local slot = slotPrzedmiotu(id)
	if not slot then
		return
	end
	local lista, bylo = {}, false
	for _, x in ipairs(noszone()) do
		if x == id then
			bylo = true
		elseif slotPrzedmiotu(x) ~= slot then
			table.insert(lista, x)
		end
	end
	if not bylo then
		table.insert(lista, id)
	end
	player:SetAttribute("StrojKotaProba", table.concat(lista, ","))
end

local function rysujNowePrzedmioty(klasa: string, nosi: { [string]: boolean }): (number, number)
	if not okStroje or type(StrojeKota) ~= "table" or type((StrojeKota :: any).kolejnoscZestawow) ~= "table" then
		return 0, 0
	end
	local S = StrojeKota :: any
	local n, razem = 0, 0
	for _, klucz in ipairs(S.kolejnoscZestawow) do
		local ids = S.zestawy[klucz]
		local pierwszy = ids and S.przedmioty[ids[1]]
		if pierwszy and S.klasaGry[pierwszy.klasa] == klasa then
			n += 1
			naglowek(string.upper(S.nazwyZestawow[klucz] or klucz) .. " SET", KOLOR_STOPNIA.las, n,
				if S.wyjatkowe[klucz] then "Special set" else "Forest · Lv 1–10")
			n += 1
			local g = siatka(n)
			for i, id in ipairs(ids) do
				local d = S.przedmioty[id]
				razem += 1
				local kolor = Color3.fromHex(if nosi[id] then "FFC23D" else KOLOR_STOPNIA.las)
				local b, obraz = kafelek(g, i, kolor, Color3.fromHex("FFF4DD"))
				if type(d.ikona) == "string" then
					local im = Instance.new("ImageLabel")
					im.BackgroundTransparency = 1
					im.Size = UDim2.fromScale(1, 1)
					im.ScaleType = Enum.ScaleType.Fit
					im.Image = d.ikona
					im.ZIndex = 7
					im.Parent = obraz
				end
				local nazwa = etykieta(b, d.nazwa or id, UDim2.new(0.92, 0, 0.16, 0), UDim2.new(0.04, 0, 0.71, 0), CIEMNY, 14, FONT_MALY)
				nazwa.TextWrapped = true
				etykieta(b, (SLOTY[d.slot] or d.slot) .. (if nosi[id] then " · ON CAT" else ""), UDim2.new(0.92, 0, 0.11, 0),
					UDim2.new(0.04, 0, 0.86, 0), Color3.fromHex(if nosi[id] then "B5722E" else "8A5A32"), 12, FONT_MALY)
				Podpowiedz.podepnij(b, function()
					return id, nil
				end)
				b.Activated:Connect(function()
					przymierz(id)
					zachowajPrzewiniecie = true
					if odswiezPrzedmioty then
						odswiezPrzedmioty()
					end
				end)
			end
		end
	end
	return n, razem
end

local NAZWY_KRAIN = { bagno = "Swamp · Lv 11–20", dzungla = "Jungle · Lv 21–30" }
-- rzadkość zestawu: nazwa i kolor ramki kafelka (zwykła bierze kolor krainy)
local RZADKOSCI: { [string]: { nazwa: string, kolor: string? } } = {
	common = { nazwa = "Common" },
	epic = { nazwa = "Epic", kolor = "B46BFF" },
	legendary = { nazwa = "Legendary", kolor = "FF8A3D" },
	unique = { nazwa = "Unique", kolor = "FF5FA8" },
}

-- zestawy zbroi gładkich klasy gracza, od kolejności `n` w dół listy; zwraca (kolejność, liczbę części)
local function rysujZbrojeGladkie(klasa: string, n: number, nosi: { [string]: boolean }): (number, number)
	local razem = 0
	if not okGladkie then
		return n, 0
	end
	for _, z in ipairs((Gladkie :: any).zestawy) do
		local wKrainie = if kraina == "unique" then (z.kraina == "" or z.rzadkosc == "unique") else z.kraina == kraina
		if z.klasa == klasa and wKrainie then
			local rz = RZADKOSCI[z.rzadkosc] or RZADKOSCI.common
			local kolorKrainy = KOLOR_STOPNIA[z.kraina] or "FF5FA8"
			local kraina = NAZWY_KRAIN[z.kraina]
			n += 1
			naglowek(string.upper(z.nazwa) .. " SET", kolorKrainy, n, if kraina then kraina .. " · " .. rz.nazwa else rz.nazwa)
			n += 1
			local g = siatka(n)
			g.Name = "Grid_" .. z.id
			for i, p in ipairs(z.przedmioty) do
				razem += 1
				local id: string = p.id
				local kolor = Color3.fromHex(if nosi[id] then "FFC23D" else (rz.kolor or kolorKrainy))
				local b, obraz = kafelek(g, i, kolor, Color3.fromHex("FFF4DD"))
				b.Name = "Item_" .. id
				local ikona = (Ikony :: any)[id]
				if type(ikona) == "string" and ikona ~= "" then
					local im = Instance.new("ImageLabel")
					im.BackgroundTransparency = 1
					im.Size = UDim2.fromScale(1, 1)
					im.ScaleType = Enum.ScaleType.Fit
					im.Image = ikona
					im.ZIndex = 7
					im.Parent = obraz
				else
					local t = etykieta(obraz, p.nazwa, UDim2.fromScale(1, 1), UDim2.fromScale(0, 0), CIEMNY, 18, FONT_MALY)
					t.TextWrapped = true
				end
				local nazwa = etykieta(b, p.nazwa, UDim2.new(0.92, 0, 0.16, 0), UDim2.new(0.04, 0, 0.71, 0), CIEMNY, 14, FONT_MALY)
				nazwa.TextWrapped = true
				etykieta(b, (SLOTY[p.slot] or p.slot) .. (if nosi[id] then " · ON CAT" else ""), UDim2.new(0.92, 0, 0.11, 0),
					UDim2.new(0.04, 0, 0.86, 0), Color3.fromHex(if nosi[id] then "B5722E" else "8A5A32"), 12, FONT_MALY)
				Podpowiedz.podepnij(b, function()
					return id, nil
				end)
				b.Activated:Connect(function()
					przymierz(id)
					zachowajPrzewiniecie = true
					if odswiezPrzedmioty then
						odswiezPrzedmioty()
					end
				end)
			end
		end
	end
	return n, razem
end

local function rysujPrzedmioty()
	local przewiniecie = if zachowajPrzewiniecie then lista.CanvasPosition else Vector2.zero
	zachowajPrzewiniecie = false
	wyczysc()
	local klasa = klasaGracza()
	local nosi: { [string]: boolean } = {}
	for _, x in ipairs(noszone()) do
		nosi[x] = true
	end
	local maNowe = false
	if okStroje and type(StrojeKota) == "table" and type((StrojeKota :: any).kolejnoscZestawow) == "table" then
		local S = StrojeKota :: any
		for _, klucz in ipairs(S.kolejnoscZestawow) do
			local ids = S.zestawy[klucz]
			local pierwszy = ids and S.przedmioty[ids[1]]
			if pierwszy and S.klasaGry[pierwszy.klasa] == klasa then
				maNowe = true
				break
			end
		end
	end
	local n, razem = 0, 0
	if maNowe and kraina == "las" then
		n, razem = rysujNowePrzedmioty(klasa, nosi)
	end
	if maNowe then
		-- klasa z nowymi zestawami Lasu: pod nimi zbroje gładkie krain, starego katalogu nie ma
		local _, gladkich = rysujZbrojeGladkie(klasa, n, nosi)
		if razem + gladkich == 0 then
			pustaKraina("No items for your class in this land yet")
		end
		podpis.Text = "New " .. string.upper(klasa) .. " sets — click an item to try it on your cat"
		postep.Text = string.format("%s ITEMS: %d", string.upper(klasa), razem + gladkich)
		lista.CanvasPosition = przewiniecie
		return
	end
	podpis.Text = "Items for your class: " .. string.upper(klasa)
	local wg: { [string]: { any } } = {}
	for _, p in ipairs(Przedmioty.przedmioty) do
		-- przedmioty startowe leżą w zakładce Forest (pierwsza kraina)
		local krainaP = if p.stopien == "start" then "las" else p.stopien
		if table.find(p.klasy, klasa) and not p.gladka and krainaP == kraina then
			wg[p.stopien] = wg[p.stopien] or {}
			table.insert(wg[p.stopien], p)
			razem += 1
		end
	end
	for _, s in ipairs(Przedmioty.stopnie) do
		local l = wg[s.id]
		if l and #l > 0 then
			table.sort(l, function(a, b)
				return (KOLEJNOSC_SLOTOW[a.slot] or 9) < (KOLEJNOSC_SLOTOW[b.slot] or 9)
			end)
			n += 1
			local poziomy = if s.poziom == s.poziomDo then "Lv " .. s.poziom else ("Lv " .. s.poziom .. "–" .. s.poziomDo)
			naglowek(NAZWY_STOPNI[s.id] or string.upper(s.nazwa), KOLOR_STOPNIA[s.id] or "B8C2CC", n, poziomy)
			n += 1
			local g = siatka(n)
			for i, p in ipairs(l) do
				local kolor = Color3.fromHex(KOLOR_STOPNIA[p.stopien] or "B8C2CC")
				local b, obraz = kafelek(g, i, kolor, Color3.fromHex("FFF4DD"))
				local ikona = (Ikony :: any)[p.id]
				if type(ikona) == "string" and ikona ~= "" then
					local im = Instance.new("ImageLabel")
					im.BackgroundTransparency = 1
					im.Size = UDim2.fromScale(1, 1)
					im.ScaleType = Enum.ScaleType.Fit
					im.Image = ikona
					im.ZIndex = 7
					im.Parent = obraz
				else
					local t = etykieta(obraz, p.nazwa, UDim2.fromScale(1, 1), UDim2.fromScale(0, 0), CIEMNY, 18, FONT_MALY)
					t.TextWrapped = true
				end
				local nazwa = etykieta(b, p.nazwa, UDim2.new(0.92, 0, 0.16, 0), UDim2.new(0.04, 0, 0.71, 0), CIEMNY, 14, FONT_MALY)
				nazwa.TextWrapped = true
				etykieta(b, (SLOTY[p.slot] or p.slot) .. " · Lv " .. tostring(p.poziom), UDim2.new(0.92, 0, 0.11, 0),
					UDim2.new(0.04, 0, 0.86, 0), Color3.fromHex("8A5A32"), 12, FONT_MALY)
				Podpowiedz.podepnij(b, function()
					return p.id, { cena = if p.cena and p.cena > 0 then p.cena else nil }
				end)
			end
		end
	end
	local _, gladkich = rysujZbrojeGladkie(klasa, n, nosi)
	if razem + gladkich == 0 then
		pustaKraina("No items for your class in this land yet")
	end
	if gladkich > 0 then
		podpis.Text = "Items for your class: " .. string.upper(klasa) .. " — click an armor piece to try it on your cat"
	end
	postep.Text = string.format("%s ITEMS: %d", string.upper(klasa), razem + gladkich)
	lista.CanvasPosition = przewiniecie
end

odswiezPrzedmioty = rysujPrzedmioty

-- czy klasa gracza ma zestawy Unique (bez krainy) — wtedy w ITEMS jest zakładka UNIQUE
local function maUnique(): boolean
	if not okGladkie then
		return false
	end
	local klasa = klasaGracza()
	for _, z in ipairs((Gladkie :: any).zestawy) do
		if z.klasa == klasa and (z.kraina == "" or z.rzadkosc == "unique") then
			return true
		end
	end
	return false
end

local rysuj: () -> ()

local function odswiezPasekKrain()
	local unique = zakladka == "items" and maUnique()
	if kraina == "unique" and not unique then
		kraina = "las"
	end
	for i, k in ipairs(KRAINY_PASKA) do
		local b = przyciskiKrain[k.id]
		if not b then
			local nb = Instance.new("TextButton")
			nb.Name = "Realm_" .. k.id
			nb.LayoutOrder = i
			nb.Size = UDim2.new(0.18, 0, 1, 0)
			nb.AutoButtonColor = false
			nb.Text = ""
			nb.ZIndex = 6
			local c = Instance.new("UICorner")
			c.CornerRadius = UDim.new(0.3, 0)
			c.Parent = nb
			local st = Instance.new("UIStroke")
			st.Name = "Obrys"
			st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
			st.Parent = nb
			local t = etykieta(nb, k.nazwa, UDim2.new(0.86, 0, 0.72, 0), UDim2.new(0.07, 0, 0.14, 0), KREMOWY, 22, FONT, 2)
			t.Name = "Label"
			nb.Activated:Connect(function()
				if kraina ~= k.id then
					kraina = k.id
					rysuj()
				end
			end)
			nb.Parent = pasekKrain
			przyciskiKrain[k.id] = nb
			b = nb
		end
		local przycisk = b :: TextButton
		local aktywna = kraina == k.id
		local kolor = Color3.fromHex(KOLOR_STOPNIA[k.id] or "FF5FA8")
		przycisk.Visible = not k.tylkoItems or unique
		przycisk.BackgroundColor3 = if aktywna then kolor else Color3.fromHex("8A5A32")
		local st = przycisk:FindFirstChild("Obrys") :: UIStroke
		st.Color = if aktywna then Color3.fromHex("FFF4DD") else Color3.fromHex("3A2010")
		st.Thickness = if aktywna then 3 else 2
		local l = przycisk:FindFirstChild("Label") :: TextLabel
		l.TextColor3 = if aktywna then Color3.new(1, 1, 1) else kolor
	end
end

function rysuj()
	odswiezPasekKrain()
	tabPets.Image = if zakladka == "pets" then OBRAZ_AKTYWNA else OBRAZ_ZWYKLA
	tabItems.Image = if zakladka == "items" then OBRAZ_AKTYWNA else OBRAZ_ZWYKLA
	if zakladka == "pets" then
		rysujPety()
	else
		rysujPrzedmioty()
	end
end

local function pobierzPety()
	local F = RS:FindFirstChild("OknoIndeksu") :: RemoteFunction?
	if not F then
		danePetow = { ok = false, tekst = "Pets are not available yet" }
		return
	end
	local ok, w = pcall(function()
		return (F :: RemoteFunction):InvokeServer("pety")
	end)
	if ok and type(w) == "table" and (w.ok or not danePetow) then
		danePetow = w
	end
end

------------------------------------------------------------------ zakładki, otwieranie i zamykanie
local function wybierz(z: string)
	if zakladka == z then
		return
	end
	zakladka = z
	rysuj()
end
tabPets.Activated:Connect(function()
	wybierz("pets")
end)
tabItems.Activated:Connect(function()
	wybierz("items")
end)

local function zamknij()
	if not otwarte then
		return
	end
	otwarte = false
	gui.Enabled = false
end

local function otworz()
	if otwarte then
		return
	end
	otwarte = true
	gui.Enabled = true
	rysuj()
	task.spawn(function()
		pobierzPety()
		if otwarte and zakladka == "pets" then
			rysuj()
		end
	end)
end

player:GetAttributeChangedSignal("Class"):Connect(function()
	if otwarte and zakladka == "items" then
		rysuj()
	end
end);

(panel:WaitForChild("CloseButton") :: ImageButton).Activated:Connect(zamknij);
(gui:WaitForChild("Backdrop") :: TextButton).Activated:Connect(zamknij)
UIS.InputBegan:Connect(function(wejscie, przetworzone)
	if otwarte and not przetworzone and wejscie.KeyCode == Enum.KeyCode.Escape then
		zamknij()
	end
end)

local hud = RS:WaitForChild("HUDButtonPressed", 120)
if hud and hud:IsA("BindableEvent") then
	hud.Event:Connect(function(nazwa)
		if nazwa == "Index" then
			if otwarte then
				zamknij()
			else
				otworz()
			end
		elseif otwarte then
			zamknij() -- inny przycisk HUD otwiera swoje okno
		end
	end)
end
