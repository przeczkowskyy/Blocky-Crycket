--[[
	OknoEnchanteraClient — okno enchantera (propozycja Pawła 1.12.2026, pytanie 145): zaklinanie przedmiotów.
	Projekt: B&C/Produkcja/Prompt dla agenta Karola — kuźnia i enchanter (2026-12-01).md.

	- Lewa strona: przedmioty gracza w ramkach rzadkości (w atrapie: egzemplarze wykute w oknie kuźni w tej sesji).
	- Środek: stół arkaniczny z kręgiem runicznym — jedyny slot. Kliknięcie przedmiotu kładzie go na stół.
	- ENCHANT: krąg pulsuje, bęben losuje zaklęcie, mocniejsza animacja przy rzadkim zaklęciu, karta wyniku.
	- „?”: prawdziwe szanse każdego zaklęcia przy szczęściu gracza (statystyka Luck z premią drzewka).
	- DANE TO ATRAPA (src/client/KuzniaAtrapa.luau). Okno zamyka tylko X. Otwieranie: HUDButtonPressed „Enchanter”
	  (w Studio także klawisz L).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")
local RunService = game:GetService("RunService")

local L = require(script.Parent:WaitForChild("OknaLosowania"))
local Dane = require(RS:WaitForChild("Shared"):WaitForChild("KuzniaDane"))
-- dostawca: PRAWDZIWY serwer enchantera (ReplicatedStorage/Enchanter, swiat/kuznia), a gdy go nie ma — atrapa (Paweł 2.12)
local Atrapa = require(script.Parent:WaitForChild("KuzniaAtrapa"))
local Serwer = require(script.Parent:WaitForChild("KuzniaSerwer")) :: any
local Dostawca: any = if Serwer.dostepny() then Serwer.enchanter else Atrapa
task.spawn(function()
	if Dostawca == Atrapa and Serwer.dostepny(60) then
		Dostawca = Serwer.enchanter
	end
end)
local Menu = require(script.Parent:WaitForChild("MenuKolowe"))
local Icons, new, label = L.Icons, L.new, L.label

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("OknoEnchantera")
local PLYTA_SLICE = Rect.new(110, 110, 914, 178)
local PLYTA = { image = Icons.EnchanterPlyta, slice = PLYTA_SLICE }
local BEBEN = { image = Icons.EnchanterBeben1 or "", okno = { 0.0938, 0.3251, 0.9053, 0.7937 }, proporcje = 1024 / 446 }

gui.Enabled = false
gui:ClearAllChildren()
new("Frame", { Name = "Backdrop", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.45,
	BorderSizePixel = 0, Active = true }, gui)
local win = new("ImageLabel", { Name = "Okno", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.94, 0.92),
	BackgroundTransparency = 1, Image = Icons.EnchanterOkno or "", ScaleType = Enum.ScaleType.Fit, Active = true }, gui)
new("UIAspectRatioConstraint", { AspectRatio = 1024 / 581 }, win)
local winScale = new("UIScale", {}, win)
-- warstwa scenki: na czas animacji maga okno znika, a bęben i karta wyniku rysują się tutaj
local scena = new("Frame", { Name = "Scena", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 10 }, gui)
local function pokazOkno(widac: boolean)
	win.Visible = widac
	gui.Backdrop.Visible = widac
end
label(win, "ENCHANTER", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.135), Size = UDim2.fromScale(0.16, 0.06), TextColor3 = L.GOLD, ZIndex = 3 }, 3)
local closeButton = new("ImageButton", { Name = "CloseButton", BackgroundTransparency = 1, Image = Icons.EnchanterX or "", ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.925, 0.17), Size = UDim2.fromScale(0.05, 0.085), ZIndex = 5 }, win)
L.pressable(closeButton)
local inner = new("Frame", { Name = "Wnetrze", BackgroundTransparency = 1, Position = UDim2.fromScale(0.09, 0.215), Size = UDim2.fromScale(0.82, 0.635) }, win)

local left = L.plyta(inner, PLYTA, { Name = "Lewy", Position = UDim2.fromScale(0, 0), Size = UDim2.fromScale(0.36, 1) })
if left:IsA("ImageLabel") then
	left.SliceCenter = PLYTA_SLICE
end
label(left, "YOUR WEAPONS", { Position = UDim2.fromScale(0.15, 0.04), Size = UDim2.fromScale(0.7, 0.075), TextColor3 = L.GOLD, ZIndex = 2 }, 3)
local lista = new("ScrollingFrame", { Name = "Przedmioty", BackgroundTransparency = 1, BorderSizePixel = 0, Position = UDim2.fromScale(0.06, 0.14),
	Size = UDim2.fromScale(0.88, 0.8), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 6,
	ScrollBarImageColor3 = Color3.fromRGB(120, 230, 255) }, left)
local siatka = new("UIGridLayout", { CellPadding = UDim2.fromOffset(6, 6), SortOrder = Enum.SortOrder.LayoutOrder }, lista)
new("UIPadding", { PaddingLeft = UDim.new(0, 5), PaddingRight = UDim.new(0, 5), PaddingTop = UDim.new(0, 5), PaddingBottom = UDim.new(0, 5) }, lista)
local pusto = label(left, "FORGE A WEAPON FIRST", { Position = UDim2.fromScale(0.1, 0.42), Size = UDim2.fromScale(0.8, 0.1), TextColor3 = Color3.fromRGB(170, 170, 200),
	TextWrapped = true, ZIndex = 2 }, 2)

-- środek: stół arkaniczny z kręgiem runicznym
local area = new("Frame", { Name = "Stol", BackgroundTransparency = 1, Position = UDim2.fromScale(0.38, 0), Size = UDim2.fromScale(0.62, 1) }, inner)
local stol = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.EnchanterStol or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.38), Size = UDim2.fromScale(0.9, 0.56), ZIndex = 2 }, area)
new("UIAspectRatioConstraint", { AspectRatio = 1024 / 365 }, stol)
local slot = new("ImageButton", { Name = "Slot", BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.36), Size = UDim2.fromScale(0.2, 0.6), ZIndex = 3 }, stol)
new("UIAspectRatioConstraint", { AspectRatio = 1 }, slot)
local slotScale = new("UIScale", {}, slot)
local slotHint = label(stol, "PUT A WEAPON HERE", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.36), Size = UDim2.fromScale(0.3, 0.12),
	TextColor3 = Color3.fromRGB(150, 235, 255), ZIndex = 3 }, 2)
local nazwaLbl = label(area, "", { Position = UDim2.fromScale(0.1, 0.63), Size = UDim2.fromScale(0.8, 0.06), ZIndex = 2 }, 3)
local zaklecieLbl = label(area, "", { Position = UDim2.fromScale(0.1, 0.695), Size = UDim2.fromScale(0.8, 0.05), TextColor3 = Color3.fromRGB(190, 240, 255), ZIndex = 2 }, 2)
local szczescieLbl = label(area, "", { Position = UDim2.fromScale(0.03, 0.03), Size = UDim2.fromScale(0.3, 0.05), TextXAlignment = Enum.TextXAlignment.Left,
	TextColor3 = Color3.fromRGB(140, 240, 110), ZIndex = 2 }, 2)
local guzik = new("ImageButton", { Name = "Enchant", BackgroundTransparency = 1, Image = Icons.EnchanterGuzikOff or "", ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.46, 0.97), Size = UDim2.fromScale(0.44, 0.19), ZIndex = 2 }, area)
local guzikLbl = label(guzik, "ENCHANT", { Position = UDim2.fromScale(0.36, 0.33), Size = UDim2.fromScale(0.5, 0.34), ZIndex = 3 }, 3)
L.pressable(guzik)
local pytajnik = new("ImageButton", { Name = "Pytajnik", BackgroundTransparency = 1, Image = Icons.EnchanterPytajnik or "", ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.78, 0.95), Size = UDim2.fromScale(0.1, 0.15), ZIndex = 2 }, area)
L.pressable(pytajnik)
-- księga: lista wszystkich zaklęć z rzadkością, tierami i szansą
local ksiega = new("ImageButton", { Name = "Lista", BackgroundTransparency = 1, Image = Icons.EnchanterKsiega or "", ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.9, 0.95), Size = UDim2.fromScale(0.1, 0.15), ZIndex = 2 }, area)
L.pressable(ksiega)

local toast = label(win, "", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.905), Size = UDim2.fromScale(0.5, 0.05),
	TextColor3 = Color3.fromRGB(255, 150, 130), TextTransparency = 1, ZIndex = 30 }, 3)
local toastStroke = toast:FindFirstChildOfClass("UIStroke") :: UIStroke
toastStroke.Transparency = 1
local toastId = 0
local function say(s: string)
	toastId += 1
	local my = toastId
	toast.Text, toast.TextTransparency, toastStroke.Transparency = s, 0, 0
	task.delay(2, function()
		if my == toastId then
			TS:Create(toast, TweenInfo.new(0.4), { TextTransparency = 1 }):Play()
			TS:Create(toastStroke, TweenInfo.new(0.4), { Transparency = 1 }):Play()
		end
	end)
end

------------------------------------------------------------ stan i rysowanie
local wybrany: number? = nil
local zajete = false
local przedmioty: { any } = {}

local function rysuj()
	przedmioty = Dostawca.stan().przedmioty
	for _, c in ipairs(lista:GetChildren()) do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
	local bronie = 0
	for _, p in ipairs(przedmioty) do
		bronie += p.rodzaj == "Weapon" and 1 or 0
	end
	pusto.Visible = bronie == 0
	local a = (lista.AbsoluteWindowSize.X - 6 * 3 - 20) / 4
	if a > 0 then
		siatka.CellSize = UDim2.fromOffset(a, a)
	end
	for i, p in ipairs(przedmioty) do
		local r = Dane.RzadkoscPoId[p.rzadkosc]
		local b = new("TextButton", { Text = "", AutoButtonColor = false, BackgroundTransparency = 1, BorderSizePixel = 0, LayoutOrder = i,
			Visible = p.rodzaj == "Weapon" }, lista) -- zaklina się tylko broń (dane Karola: enchanter.tylkoBron)
		L.ramkaPrzedmiotu(b, p.rzadkosc, r.kolor, p.ikona, { Size = UDim2.fromScale(1, 1), ZIndex = 1 })
		if i == wybrany then
			local s = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 4 }, b)
			new("UICorner", { CornerRadius = UDim.new(0.16, 0) }, s)
			new("UIStroke", { Color = Color3.fromRGB(120, 235, 255), Thickness = 4 }, s)
		end
		if p.zaklecie then
			new("ImageLabel", { BackgroundTransparency = 1, Image = Icons[p.zaklecie.ikona] or "", ScaleType = Enum.ScaleType.Fit, Position = UDim2.fromScale(0.56, 0.56),
				Size = UDim2.fromScale(0.42, 0.42), ZIndex = 3 }, b)
		end
		b.Activated:Connect(function()
			if not zajete then
				wybrany = i
				L.sound("tick", 0.3, 1.2)
				rysuj()
			end
		end)
		-- menu kołowe przedmiotu: prawy przycisk myszy albo dłuższe przytrzymanie palcem
		local function menu()
			if zajete then
				return
			end
			Menu.otworz({ przy = b, pierscien = Icons.MenuPierscienPrzedmiot, srodek = p.ikona, skala = 0.8, pola = {
				{ ikona = Icons.MenuIkonaSprzedaj, napis = "SELL", podpis = (function()
					local cena = Dostawca.cenaSprzedazy(p)
					return if cena then "+" .. cena .. " FISH" else "SOON"
				end)(), kat = 150, onClick = function(gdzie)
					local w = Dostawca.sprzedaj(i)
					if w.ok then
						Menu.napis(gdzie, "+" .. w.rybki .. " FISH (PREVIEW)")
						wybrany = nil
						rysuj()
					end
				end },
				{ ikona = Icons.MenuIkonaEnchant, napis = "ENCHANT", kat = 30, skalaIkony = 1.25, onClick = function()
					wybrany = i
					rysuj()
				end },
				{ ikona = Icons.KuzniaX, napis = "CANCEL", kat = 270 },
			} })
		end
		b.MouseButton2Click:Connect(menu)
		local wcisniety: number? = nil
		b.MouseButton1Down:Connect(function()
			local t = os.clock()
			wcisniety = t
			task.delay(0.5, function()
				if wcisniety == t then
					wcisniety = nil
					menu()
				end
			end)
		end)
		b.MouseButton1Up:Connect(function()
			wcisniety = nil
		end)
		b.MouseLeave:Connect(function()
			wcisniety = nil
		end)
	end
	local p = wybrany and przedmioty[wybrany]
	slot.Image = p and (p.ikona or "") or ""
	slotHint.Visible = p == nil
	nazwaLbl.Text = p and string.upper(p.nazwa) or ""
	nazwaLbl.TextColor3 = p and Dane.RzadkoscPoId[p.rzadkosc].kolor or Color3.new(1, 1, 1)
	zaklecieLbl.Text = if not p then "" elseif p.zaklecie
		then (p.zaklecie.nazwa .. " " .. Dane.Tiery[p.tierZaklecia].nazwa .. ": " .. Dane.opisZaklecia(p.zaklecie, p.tierZaklecia) .. "  ·  A NEW ONE REPLACES IT")
		else "NO SPELL YET"
	szczescieLbl.Text = "WEAPONS ONLY"
	guzik.Image = (p and Icons.EnchanterGuzik or Icons.EnchanterGuzikOff) or ""
	guzikLbl.TextColor3 = p and Color3.new(1, 1, 1) or Color3.fromRGB(190, 190, 190)
end
lista:GetPropertyChangedSignal("AbsoluteWindowSize"):Connect(function()
	if gui.Enabled then
		rysuj()
	end
end)

slot.Activated:Connect(function()
	if not zajete then
		wybrany = nil
		rysuj()
	end
end)

------------------------------------------------------------ „?”: prawdziwe szanse zaklęć przy szczęściu gracza
pytajnik.Activated:Connect(function()
	local szanse = Dane.szanseZaklec()
	local wiersze = { { tekst = "WHICH SPELL", kolor = L.GOLD } }
	for _, z in ipairs(Dane.Zaklecia) do
		local r = Dane.RzadkoscPoId[z.rzadkosc]
		table.insert(wiersze, { tekst = z.nazwa .. "  (" .. r.nazwa .. ")", procent = szanse[z.id], kolor = r.kolor })
	end
	table.insert(wiersze, { tekst = "WHICH TIER OF THAT SPELL", kolor = L.GOLD })
	for _, t in ipairs(Dane.Tiery) do
		table.insert(wiersze, { tekst = "TIER " .. t.nazwa, procent = t.szansa })
	end
	table.insert(wiersze, { tekst = "LUCK DOES NOT CHANGE THESE ODDS (YET).", kolor = Color3.fromRGB(190, 190, 205) })
	L.tabelaSzans(win, PLYTA, "REAL ODDS", wiersze)
end)

------------------------------------------------------------ księga: lista zaklęć (panel i wiersze z grafiki)
ksiega.Activated:Connect(function()
	local dim = new("TextButton", { Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0),
		BackgroundTransparency = 0.45, BorderSizePixel = 0, ZIndex = 50 }, gui)
	local panel = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.EnchanterListaPanel or "", ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.7, 0.96), ZIndex = 51 }, dim)
	new("UIAspectRatioConstraint", { AspectRatio = 846 / 1024 }, panel)
	local sc = new("UIScale", { Scale = 0.6 }, panel)
	TS:Create(sc, L.POP, { Scale = 1 }):Play()
	label(panel, "SPELLS", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.058), Size = UDim2.fromScale(0.3, 0.045), TextColor3 = L.GOLD, ZIndex = 52 }, 3)
	local list = new("ScrollingFrame", { Position = UDim2.fromScale(0.185, 0.165), Size = UDim2.fromScale(0.63, 0.635), BackgroundTransparency = 1, BorderSizePixel = 0,
		CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 5, ScrollBarImageColor3 = Color3.fromRGB(120, 230, 255), ZIndex = 52 }, panel)
	new("UIListLayout", { Padding = UDim.new(0, 5), SortOrder = Enum.SortOrder.LayoutOrder }, list)
	local szanse = Dane.szanseZaklec()
	for i, z in ipairs(Dane.Zaklecia) do
		local r = Dane.RzadkoscPoId[z.rzadkosc]
		local row = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.EnchanterListaWiersz or "", ScaleType = Enum.ScaleType.Stretch,
			Size = UDim2.new(1, -8, 0, 0), LayoutOrder = Dane.StopienRzadkosci[z.rzadkosc] * 100 + i, ZIndex = 52 }, list)
		new("UIAspectRatioConstraint", { AspectRatio = 1024 / 231, AspectType = Enum.AspectType.ScaleWithParentSize, DominantAxis = Enum.DominantAxis.Width }, row)
		new("ImageLabel", { BackgroundTransparency = 1, Image = Icons[z.ikona] or "", ScaleType = Enum.ScaleType.Fit, Position = UDim2.fromScale(0.03, 0.22),
			Size = UDim2.fromScale(0.105, 0.56), ZIndex = 53 }, row)
		label(row, z.nazwa, { Position = UDim2.fromScale(0.17, 0.2), Size = UDim2.fromScale(0.36, 0.25), TextXAlignment = Enum.TextXAlignment.Left,
			TextColor3 = r.kolor, ZIndex = 53 }, 2.5)
		label(row, string.format("%s  %.1f%%", r.nazwa, szanse[z.id] * 100), { Position = UDim2.fromScale(0.55, 0.22), Size = UDim2.fromScale(0.38, 0.2),
			TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = r.kolor, ZIndex = 53 }, 2)
		label(row, "I / II / III:  " .. Dane.opisTierow(z), { Position = UDim2.fromScale(0.17, 0.54), Size = UDim2.fromScale(0.76, 0.2),
			TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Color3.fromRGB(215, 235, 255), ZIndex = 53 }, 2)
	end
	label(panel, "TAP ANYWHERE TO CLOSE", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.845), Size = UDim2.fromScale(0.5, 0.025),
		TextColor3 = Color3.fromRGB(170, 170, 200), ZIndex = 52 }, 2)
	dim.Activated:Connect(function()
		dim:Destroy()
	end)
end)

------------------------------------------------------------ ENCHANT
guzik.Activated:Connect(function()
	if zajete then
		return
	end
	if not wybrany then
		return say("Put a weapon on the table first")
	end
	local naLadzie = przedmioty[wybrany] -- model tego przedmiotu leży w kręgu maga w scence (D-238)
	local w = Dostawca.zaklnij(wybrany)
	if not w.ok then
		return say(w.tekst or "Cannot enchant")
	end
	-- EQ rysuje ikonkę zaklęcia z tego samego egzemplarza — niech przerysuje sloty (Paweł 1.12)
	local okE, Ekw = pcall(function()
		return require(script.Parent:WaitForChild("EkwipunekStan", 5)) :: any
	end)
	if okE and type(Ekw) == "table" and Ekw.zmieniono then
		Ekw.zmieniono()
	end
	zajete = true
	-- SCENKA: okno znika, w świecie gra animacja maga (Karol — sygnał ScenkaLosowania), mały bęben stoi u dołu ekranu
	pokazOkno(false)
	local koloryKul = {}
	for _, rz in { "Rare", "Epic", "Legendary" } do
		local r = Dane.RzadkoscPoId[rz]
		if r and typeof(r.kolor) == "Color3" then
			table.insert(koloryKul, r.kolor)
		end
	end
	L.scenka("start", "enchanter", { czas = L.CZAS_BEBNA, gui = gui, przedmiot = naLadzie and naLadzie.id,
		slot = naLadzie and naLadzie.slot, kolory = koloryKul })
	L.sound("charge", 0.3, 1.2) -- dźwięk zastępczy, dopóki nie ma animacji maga
	-- pola bębna: zaklęcia na kaflach swojej rzadkości; wagi taśmy = prawdziwe szanse
	-- Paweł 6.12 („wyskakuje na bębnie common, a daje animację epickiego spella”): serwer losuje RZADKOŚĆ zaklęcia osobno
	-- od jego rodzaju (to samo zaklęcie bywa Common i Epic), a taśma rysowała każde zaklęcie na kaflu rzadkości z listy
	-- okna. Pole taśmy to teraz para zaklęcie + rzadkość na kaflu TEJ rzadkości; wygrane pole ma rzadkość z wyniku.
	local zakPoId = {}
	for _, z in ipairs(Dane.Zaklecia) do
		zakPoId[z.id] = z
	end
	local function poleBebna(z: any, rz: string): any
		local r = Dane.RzadkoscPoId[rz]
		return { id = z.id .. "|" .. rz, tekst = z.nazwa, kolor = r.kolor, ikona = Icons[z.ikona], plyta = Icons["LosPlyta" .. rz] }
	end
	local pula, wagi = {}, {}
	for id, szansa in pairs(w.szanse or {}) do
		local z = zakPoId[id]
		if z then
			for rz, udzial in pairs(Dane.SzanseRzadkosciZaklec) do
				if Dane.RzadkoscPoId[rz] then
					local p = poleBebna(z, rz)
					table.insert(pula, p)
					wagi[p.id] = szansa * udzial
				end
			end
		end
	end
	local wygrane = poleBebna(zakPoId[w.zaklecie.id] or w.zaklecie, w.zaklecie.rzadkosc)
	if wagi[wygrane.id] == nil then
		table.insert(pula, wygrane)
		wagi[wygrane.id] = 0
	end
	table.sort(pula, function(a, b)
		return a.id < b.id
	end)
	local pola, wynik = L.polaBebna(pula, wagi, wygrane.id, 26)
	L.beben(scena, BEBEN.image ~= "" and BEBEN or nil, pola, wynik, function()
		local r = Dane.RzadkoscPoId[w.zaklecie.rzadkosc]
		local stopien = Dane.StopienRzadkosci[r.id]
		L.scenka("wynik", "enchanter", { kolor = r.kolor, mocna = stopien >= 3 })
		L.rzadkieTrafienie(scena, r.kolor, r.nazwa .. " SPELL!", stopien, true)
		-- karta po odsłonięciu przedmiotu w scenie maga (aura i obrót muszą być widoczne, D-238)
		task.delay(stopien >= 3 and 1.8 or 1.1, function()
			L.karta(scena, PLYTA, { ikona = Icons[w.zaklecie.ikona], nazwa = w.zaklecie.nazwa .. " " .. Dane.Tiery[w.tier].nazwa,
				podtytul = r.nazwa .. "  ·  TIER " .. Dane.Tiery[w.tier].nazwa, kolor = r.kolor, rzadkosc = r.id, linie = { Dane.opisZaklecia(w.zaklecie, w.tier) } }, function()
				L.scenka("koniec", "enchanter")
				zajete = false
				pokazOkno(true)
				rysuj()
			end)
		end)
	end, { scenka = true })
end)

------------------------------------------------------------ otwieranie i zamykanie (tylko X)
local function open()
	gui.Enabled = true
	winScale.Scale = 0.8
	TS:Create(winScale, L.POP, { Scale = 1 }):Play()
	rysuj()
end
local function close()
	if not zajete then
		gui.Enabled = false
	end
end
closeButton.Activated:Connect(close)
task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if e and e:IsA("BindableEvent") then
		e.Event:Connect(function(name)
			if name == "Enchanter" then
				if gui.Enabled then
					close()
				else
					open()
				end
			end
		end)
	end
end)
if RunService:IsStudio() then
	UIS.InputBegan:Connect(function(input, processed)
		if not processed and input.KeyCode == Enum.KeyCode.L then
			if gui.Enabled then
				close()
			else
				open()
			end
		end
	end)
end

-- E przy magu: pakiet bazaru woła ReplicatedStorage.OknoMiejsca („sklep_magiczny” — ShopClient przekazuje to jako
-- „enchanter”; docelowo pakiet Karola wyśle „enchanter” wprost) — otwieramy okno enchantera.
task.spawn(function()
	local okna = RS:WaitForChild("OknoMiejsca", 120)
	if okna and okna:IsA("BindableEvent") then
		okna.Event:Connect(function(id)
			if id == "enchanter" and not gui.Enabled then
				open()
			end
		end)
	end
end)
