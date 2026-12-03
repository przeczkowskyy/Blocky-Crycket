--[[
	OknoUlepszania — strona UPGRADE w oknie kuźni (Paweł i Karol 3.12.2026, propozycja): ulepszanie wykutych
	egzemplarzy na wzór „upgradera” — wybór mnożnika ×2 / ×4 / ×8 / ×16 z szansą i kosztem w Rybkach, koło szans
	z kręcącą się wskazówką. Wynik losuje SERWER kuźni (swiat/kuznia: „ulepszenie” i „ulepsz”); okno tylko go odgrywa:
	„los” 0..1 z serwera to kąt zatrzymania wskazówki (0 = godzina 12, zgodnie z ruchem wskazówek), a kolorowy wycinek
	koła to [0, szansa] — trafienie w wycinek = sukces. Sukces mnoży statystyki egzemplarza, porażka go niszczy.
	Gniazdo ochrony (przedmiot, który chroni przed zniszczeniem) — do ustalenia z Karolem, dziś „SOON”.

	Układ: lewy panel — przedmioty gracza (ramki rzadkości, „×N” przy ulepszonych); prawy — podest z wybranym
	przedmiotem, gniazdo ochrony, statystyki teraz → po ulepszeniu, cztery przyciski mnożników (szansa i koszt pod
	każdym), przycisk UPGRADE. Po UPGRADE nad oknem wyskakuje koło szans (warstwa scenki).
	Wycinek koła rysują dwie połówki białego pierścienia (KuzniaPierscien) w niełobróconych ramkach przycinających
	z ostrym UIGradient (Roblox nie przycina obróconych elementów) — dlatego wycinek zaczyna się zawsze na godzinie 12.

	M.zbuduj(ctx) → { odswiez = fn, wejdz = fn }
	ctx = { strona, scena, L, Dane, Icons, plyta, dostawca = fn, ekwipunek, podpowiedz, say = fn, zajete = fn(bool?) }
]]
local TS = game:GetService("TweenService")

local M = {}

local KOLORY_MNOZNIKA = {
	[2] = Color3.fromRGB(96, 214, 110),
	[4] = Color3.fromRGB(86, 168, 255),
	[8] = Color3.fromRGB(198, 116, 255),
	[16] = Color3.fromRGB(255, 196, 64),
}
local GUZIKI = { [2] = "KuzniaGuzikX2", [4] = "KuzniaGuzikX4", [8] = "KuzniaGuzikX8", [16] = "KuzniaGuzikX16" }
local CZAS_KRECENIA = 3.6
-- pasek szans w torze tarczy, ułamki boku tarczy (zmierzone z grafiki: assets/processed/Kuznia/layout_ulepszacz2.json,
-- tools/kuznia_ulepszacz2_assets.py) — obrazek paska ma te same promienie, tu potrzebne do końcówek i znacznika
local PASEK_WEW, PASEK_ZEW = 0.1869, 0.3599

function M.zbuduj(ctx: any): any
	local L, Dane, Icons = ctx.L, ctx.Dane, ctx.Icons
	local new, label = L.new, L.label
	local strona: GuiObject = ctx.strona
	local scena: GuiObject = ctx.scena

	local function panel(x: number, w: number): GuiObject
		return L.plyta(strona, ctx.plyta, { Position = UDim2.fromScale(x, 0), Size = UDim2.fromScale(w, 1) })
	end
	local lewy, prawy = panel(0, 0.335), panel(0.345, 0.655)
	lewy.Name, prawy.Name = "Przedmioty", "Ulepszanie"

	------------------------------------------------------------ lewy panel: przedmioty gracza
	label(lewy, "YOUR ITEMS", { Position = UDim2.fromScale(0.1, 0.05), Size = UDim2.fromScale(0.8, 0.08), TextColor3 = L.GOLD, ZIndex = 3 }, 2.5)
	local lista = new("ScrollingFrame", { Name = "Lista", Position = UDim2.fromScale(0.08, 0.15), Size = UDim2.fromScale(0.84, 0.78),
		BackgroundTransparency = 1, BorderSizePixel = 0, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y,
		ScrollBarThickness = 6, ZIndex = 3 }, lewy)
	local siatka = new("UIGridLayout", { CellPadding = UDim2.fromOffset(6, 6), CellSize = UDim2.fromOffset(60, 60),
		SortOrder = Enum.SortOrder.LayoutOrder }, lista)
	local pusto = label(lewy, "FORGE ITEMS FIRST", { Position = UDim2.fromScale(0.1, 0.45), Size = UDim2.fromScale(0.8, 0.07),
		TextColor3 = Color3.fromRGB(190, 190, 200), ZIndex = 3, Visible = false }, 2)

	------------------------------------------------------------ prawy panel: podest, ochrona, statystyki, mnożniki
	-- poświata za przedmiotem (miękkie koło barwione w grze) i podest; przedmiot stoi na górnej płycie podestu
	local poswiata = new("ImageLabel", { Name = "Poswiata", BackgroundTransparency = 1, Image = Icons.KuzniaPoswiata or "",
		ImageColor3 = Color3.fromRGB(255, 176, 70), ImageTransparency = 0.45, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.27, 0.27), Size = UDim2.fromScale(0.4, 0.62), ZIndex = 2 }, prawy)
	new("UIAspectRatioConstraint", { AspectRatio = 1 }, poswiata)
	TS:Create(poswiata, TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { ImageTransparency = 0.2 }):Play()
	local podest = new("ImageLabel", { Name = "Podest", BackgroundTransparency = 1, Image = Icons.KuzniaOltarz or Icons.KuzniaPodest or "",
		ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.27, 0.45), Size = UDim2.fromScale(0.36, 0.28),
		ZIndex = 3 }, prawy)
	local slot = new("Frame", { Name = "Slot", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.27, 0.25), Size = UDim2.fromScale(0.2, 0.32), ZIndex = 4 }, prawy)
	new("UIAspectRatioConstraint", { AspectRatio = 1 }, slot)
	local slotHint = label(prawy, "PICK AN ITEM", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.27, 0.22),
		Size = UDim2.fromScale(0.26, 0.06), TextColor3 = Color3.fromRGB(200, 200, 210), ZIndex = 5 }, 2)
	-- gniazdo ochrony: przedmiot, który chroni przed zniszczeniem przy porażce — do ustalenia z Karolem
	local ochrona = new("ImageButton", { Name = "Ochrona", BackgroundTransparency = 1, Image = Icons.KuzniaGniazdoOchrony or Icons.KuzniaGniazdo or "",
		ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.29), Size = UDim2.fromScale(0.11, 0.18),
		ImageTransparency = 0.25, ZIndex = 4 }, prawy)
	new("UIAspectRatioConstraint", { AspectRatio = 1 }, ochrona)
	label(ochrona, "SOON", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.45), Size = UDim2.fromScale(0.8, 0.28),
		TextColor3 = Color3.fromRGB(150, 230, 255), ZIndex = 5 }, 2)
	label(prawy, "PROTECTION", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.39), Size = UDim2.fromScale(0.16, 0.045),
		TextColor3 = Color3.fromRGB(150, 230, 255), ZIndex = 4 }, 2)
	L.pressable(ochrona)
	ochrona.Activated:Connect(function()
		ctx.say("Protection stone — coming soon")
	end)
	-- statystyki: nazwa, teraz → po ulepszeniu
	local nazwaLbl = label(prawy, "", { Position = UDim2.fromScale(0.6, 0.08), Size = UDim2.fromScale(0.36, 0.07), TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 4 }, 2.5)
	local poziomLbl = label(prawy, "", { Position = UDim2.fromScale(0.6, 0.155), Size = UDim2.fromScale(0.36, 0.045), TextXAlignment = Enum.TextXAlignment.Left,
		TextColor3 = L.GOLD, ZIndex = 4 }, 2)
	local statyBox = new("Frame", { Name = "Staty", BackgroundTransparency = 1, Position = UDim2.fromScale(0.6, 0.215), Size = UDim2.fromScale(0.37, 0.3),
		ZIndex = 4 }, prawy)
	new("UIListLayout", { Padding = UDim.new(0.02, 0), SortOrder = Enum.SortOrder.LayoutOrder }, statyBox)

	-- mnożniki: przycisk z „×N”, pod nim szansa i koszt
	local guziki: { [number]: any } = {}
	local wybranyMnoznik: number? = nil
	for i, m in ipairs({ 2, 4, 8, 16 }) do
		local x = 0.1 + (i - 1) * 0.135
		local b = new("ImageButton", { Name = "X" .. m, BackgroundTransparency = 1, Image = Icons[GUZIKI[m]] or "", ScaleType = Enum.ScaleType.Fit,
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(x, 0.66), Size = UDim2.fromScale(0.11, 0.17), ZIndex = 4 }, prawy)
		new("UIAspectRatioConstraint", { AspectRatio = 1 }, b)
		if (Icons[GUZIKI[m]] or "") == "" then -- bez grafiki: kolorowe kółko
			b.BackgroundTransparency, b.BackgroundColor3 = 0, KOLORY_MNOZNIKA[m]
			new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, b)
			new("UIStroke", { Color = L.INK, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, b)
		end
		label(b, "x" .. m, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.7, 0.4), ZIndex = 5 }, 3)
		new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, b) -- okrągłe zaznaczenie wokół okrągłego przycisku
		local zaznacz = new("UIStroke", { Color = Color3.new(1, 1, 1), Thickness = 0, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, b)
		local szansa = label(prawy, "", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(x, 0.755), Size = UDim2.fromScale(0.12, 0.05),
			TextColor3 = KOLORY_MNOZNIKA[m], ZIndex = 4 }, 2)
		local koszt = label(prawy, "", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(x, 0.81), Size = UDim2.fromScale(0.12, 0.04),
			TextColor3 = Color3.fromRGB(255, 214, 90), ZIndex = 4 }, 2)
		local sc = L.pressable(b)
		guziki[m] = { b = b, szansa = szansa, koszt = koszt, zaznacz = zaznacz, sc = sc }
	end
	-- UPGRADE
	local upBtn = new("ImageButton", { Name = "Upgrade", BackgroundTransparency = 1, Image = Icons.KuzniaUlepszOff or Icons.KuzniaForgeOff or "", ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.78, 0.7), Size = UDim2.fromScale(0.36, 0.2), ZIndex = 4 }, prawy)
	local upLbl = label(upBtn, "UPGRADE", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.585, 0.5), Size = UDim2.fromScale(0.62, 0.4),
		TextColor3 = Color3.fromRGB(190, 190, 190), ZIndex = 5 }, 3)
	L.pressable(upBtn)
	local opisLbl = label(prawy, "PICK AN ITEM AND A MULTIPLIER", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.9),
		Size = UDim2.fromScale(0.9, 0.05), TextColor3 = Color3.fromRGB(200, 200, 210), ZIndex = 4 }, 2)

	------------------------------------------------------------ stan strony
	local przedmioty: { any } = {}
	local wybrany: any = nil
	local plany: { [number]: any } = {}

	local function liniaStat(id: string, nazwa: string, teraz: any, potem: any, kolej: number)
		local wy = ctx.podpowiedz and ctx.podpowiedz.wygladStatystyki(id)
		local kolor = if wy then Color3.fromHex(wy.hex) else Color3.fromRGB(190, 240, 255)
		local t = label(statyBox, nazwa .. "  " .. tostring(teraz) .. (if potem ~= nil then "  >  " .. tostring(potem) else ""),
			{ Size = UDim2.fromScale(1, 0.16), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = kolor, LayoutOrder = kolej, ZIndex = 4 }, 2)
		return t
	end

	local function rysujWybrany()
		for _, c in ipairs(slot:GetChildren()) do
			if c:IsA("GuiObject") then
				c:Destroy()
			end
		end
		for _, c in ipairs(statyBox:GetChildren()) do
			if c:IsA("GuiObject") then
				c:Destroy()
			end
		end
		slotHint.Visible = wybrany == nil
		nazwaLbl.Text = if wybrany then string.upper(wybrany.nazwa or "?") else ""
		local r = wybrany and Dane.RzadkoscPoId[wybrany.rzadkosc]
		nazwaLbl.TextColor3 = if r then r.kolor else Color3.new(1, 1, 1)
		poziomLbl.Text = if wybrany then string.format("UPGRADES: %d   ·   TOTAL x%d", wybrany.ulepszen or 0, wybrany.mnoznik or 1) else ""
		if wybrany then
			local f = L.ramkaPrzedmiotu(slot, wybrany.rzadkosc, r and r.kolor or Color3.new(1, 1, 1), wybrany.ikona, { Size = UDim2.fromScale(1, 1), ZIndex = 5 })
			local sc = new("UIScale", { Scale = 0.6 }, f)
			TS:Create(sc, L.POP, { Scale = 1 }):Play()
			for i, s in ipairs(wybrany.statystyki or {}) do
				local potem = if wybranyMnoznik and type(s.liczba) == "number" then s.liczba * wybranyMnoznik else nil
				if s.id == "tarcza" and potem then
					potem = tostring(math.floor(potem * 100 + 0.5)) .. "%"
				end
				liniaStat(s.id, s.nazwa, s.wartosc, potem, i)
			end
			if #(wybrany.statystyki or {}) == 0 then
				label(statyBox, "No bonus stats", { Size = UDim2.fromScale(1, 0.16), TextXAlignment = Enum.TextXAlignment.Left,
					TextColor3 = Color3.fromRGB(180, 180, 190), ZIndex = 4 }, 2)
			end
		end
		for m, g in pairs(guziki) do
			local p = plany[m]
			local dost = wybrany ~= nil and p ~= nil and p.dostepny
			g.b.ImageTransparency = if dost then 0 else 0.55
			g.szansa.Text = if dost then string.format(p.szansa >= 0.1 and "%.0f%%" or "%.1f%%", p.szansa * 100) elseif wybrany and p and p.powod == "limit_ulepszen" then "MAX" else ""
			g.koszt.Text = if dost then tostring(p.koszt) .. " FISH" else ""
			g.zaznacz.Thickness = if wybranyMnoznik == m then 4 else 0
			g.zaznacz.Color = KOLORY_MNOZNIKA[m]
		end
		local gotowe = wybrany ~= nil and wybranyMnoznik ~= nil and plany[wybranyMnoznik] and plany[wybranyMnoznik].dostepny
		upBtn.Image = (if gotowe then Icons.KuzniaUlepsz or Icons.KuzniaForge else Icons.KuzniaUlepszOff or Icons.KuzniaForgeOff) or ""
		upLbl.TextColor3 = if gotowe then Color3.new(1, 1, 1) else Color3.fromRGB(190, 190, 190)
		if gotowe then
			local p = plany[wybranyMnoznik :: number]
			opisLbl.Text = string.format("x%d  ·  %s CHANCE  ·  FAIL = ITEM DESTROYED", wybranyMnoznik :: number,
				string.format(p.szansa >= 0.1 and "%.0f%%" or "%.1f%%", p.szansa * 100))
			opisLbl.TextColor3 = Color3.fromRGB(255, 170, 150)
		else
			opisLbl.Text = if wybrany then "PICK A MULTIPLIER" else "PICK AN ITEM AND A MULTIPLIER"
			opisLbl.TextColor3 = Color3.fromRGB(200, 200, 210)
		end
	end

	local function wczytajPlany()
		plany = {}
		local D = ctx.dostawca()
		if not wybrany or not D.ulepszenie then
			return
		end
		local w = D.ulepszenie(wybrany.uid)
		if not w.ok then
			ctx.say(w.tekst or "Cannot load upgrade")
			return
		end
		for _, p in ipairs(w.plany or {}) do
			plany[p.mnoznik] = p
		end
		if w.przedmiot then
			wybrany = w.przedmiot
		end
	end

	local function rysujListe()
		for _, c in ipairs(lista:GetChildren()) do
			if c:IsA("GuiObject") then
				c:Destroy()
			end
		end
		local a = (lista.AbsoluteWindowSize.X - 6 * 3 - 10) / 4
		if a > 0 then
			siatka.CellSize = UDim2.fromOffset(a, a)
		end
		pusto.Visible = #przedmioty == 0
		for i, p in ipairs(przedmioty) do
			local r = Dane.RzadkoscPoId[p.rzadkosc]
			local b = new("TextButton", { Text = "", AutoButtonColor = false, BackgroundTransparency = 1, LayoutOrder = i }, lista)
			L.ramkaPrzedmiotu(b, p.rzadkosc, r and r.kolor or Color3.new(1, 1, 1), p.ikona, { Size = UDim2.fromScale(1, 1), ZIndex = 4 })
			if (p.mnoznik or 1) > 1 then
				label(b, "x" .. p.mnoznik, { AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(0.98, 0.98), Size = UDim2.fromScale(0.5, 0.3),
					TextColor3 = L.GOLD, ZIndex = 6 }, 2)
			end
			if wybrany and p.uid == wybrany.uid then
				local s = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 7 }, b)
				new("UICorner", { CornerRadius = UDim.new(0.16, 0) }, s)
				new("UIStroke", { Color = Color3.fromRGB(255, 200, 90), Thickness = 4 }, s)
			end
			L.pressable(b)
			b.Activated:Connect(function()
				if ctx.zajete() then
					return
				end
				wybrany = p
				L.sound("tick", 0.3, 1.2)
				wczytajPlany()
				rysujListe()
				rysujWybrany()
			end)
		end
	end

	local function odswiez()
		local D = ctx.dostawca()
		local st = D.stan()
		przedmioty = st.przedmioty or {}
		-- wybrany mógł zniknąć (zniszczony) albo się zmienić (ulepszony) — szukamy go po uid
		if wybrany then
			local nowy = nil
			for _, p in ipairs(przedmioty) do
				if p.uid == wybrany.uid then
					nowy = p
				end
			end
			wybrany = nowy
		end
		wczytajPlany()
		rysujListe()
		rysujWybrany()
	end

	for m, g in pairs(guziki) do
		g.b.Activated:Connect(function()
			if ctx.zajete() or not wybrany then
				return
			end
			local p = plany[m]
			if not p or not p.dostepny then
				return ctx.say(if p and p.powod == "limit_ulepszen" then "This item is maxed for this multiplier" else "Not available")
			end
			wybranyMnoznik = m
			L.sound("tick", 0.3, 0.9 + m / 20)
			rysujWybrany()
		end)
	end

	------------------------------------------------------------ koło szans (warstwa scenki)
	local function kolo(szansa: number, mnoznik: number, los: number, sukces: boolean, przedmiot: any?, poKoncu: () -> ())
		-- koło rysuje się na stronie ulepszania (wnętrze okna przycina zawartość): nie wychodzi poza okno ani na tytuł
		local dim = new("TextButton", { Name = "KoloSzans", Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1),
			BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.3, BorderSizePixel = 0, ZIndex = 60 }, strona)
		new("UICorner", { CornerRadius = UDim.new(0.03, 0) }, dim)
		local kolor = KOLORY_MNOZNIKA[mnoznik] or Color3.fromRGB(96, 214, 110)
		local blask = new("ImageLabel", { Name = "Blask", BackgroundTransparency = 1, Image = Icons.KuzniaPoswiata or "", ImageColor3 = kolor,
			ImageTransparency = 0.55, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.2, 1.2),
			ZIndex = 60 }, dim)
		new("UIAspectRatioConstraint", { AspectRatio = 1 }, blask)
		local tarcza = new("ImageLabel", { Name = "Kolo", BackgroundTransparency = 1, Image = Icons.KuzniaKoloTarcza or Icons.KuzniaTarczaKola or "",
			ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.9),
			ZIndex = 61 }, dim)
		new("UIAspectRatioConstraint", { AspectRatio = 1 }, tarcza)
		if tarcza.Image == "" then
			tarcza.BackgroundTransparency, tarcza.BackgroundColor3 = 0, Color3.fromRGB(40, 34, 30)
			new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, tarcza)
		end
		local skala = new("UIScale", { Scale = 0.5 }, tarcza)
		TS:Create(skala, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		-- wycinek szansy: [0°, szansa × 360°] od godziny 12 — dwie połówki paska z ostrym gradientem przezroczystości
		-- (obrócony element GUI nie umie przycinać, więc obraca się gradient, nie obrazek); na pasku biały połysk
		local wycinek = new("Frame", { Name = "Wycinek", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(1, 1), ZIndex = 62 }, tarcza)
		local wycSkala = new("UIScale", {}, wycinek)
		local kat = math.clamp(szansa, 0, 1) * 360
		local paski = {}
		-- pasek z lawy (prośba Pawła 3.12.2026) ma własne kolory i połysk; bez niego: biały pasek barwiony kolorem mnożnika
		local lawa = Icons.KuzniaKoloLawa
		local warstwy = if lawa then { lawa } else { Icons.KuzniaKoloPasek or Icons.KuzniaPierscien or "", Icons.KuzniaKoloPolysk or "" }
		for strona_ = 1, 2 do
			local prawa = strona_ == 1
			local clip = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, Position = UDim2.fromScale(if prawa then 0.5 else 0, 0),
				Size = UDim2.fromScale(0.5, 1), ZIndex = 62 }, wycinek)
			for warstwa, obraz in ipairs(warstwy) do
				if obraz ~= "" then
					local img = new("ImageLabel", { BackgroundTransparency = 1, Image = obraz, ImageColor3 = if warstwa == 1 and not lawa then kolor else Color3.new(1, 1, 1),
						Position = UDim2.fromScale(if prawa then -1 else 0, 0), Size = UDim2.fromScale(2, 1), ZIndex = 61 + warstwa }, clip)
					new("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.499, 0),
						NumberSequenceKeypoint.new(0.501, 1), NumberSequenceKeypoint.new(1, 1) }),
						Rotation = if prawa then math.clamp(kat, 0, 180) else math.clamp(kat, 180, 360) }, img)
					if warstwa == 1 then
						table.insert(paski, img)
					end
				end
			end
		end
		-- ciemne końcówki wycinka (obrys paska na początku i na końcu łuku)
		for _, stopnie in ipairs({ 0, kat }) do
			local ramie = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Rotation = stopnie, ZIndex = 64 }, wycinek)
			new("Frame", { BackgroundColor3 = Color3.fromRGB(18, 18, 18), BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0),
				Position = UDim2.fromScale(0.5, 0.5 - PASEK_ZEW), Size = UDim2.fromScale(0.011, PASEK_ZEW - PASEK_WEW), ZIndex = 64 }, ramie)
		end
		-- procent na środkowej płycie
		local procent = label(tarcza, string.format(szansa >= 0.1 and "%.0f%%" or "%.1f%%", szansa * 100), { AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.475), Size = UDim2.fromScale(0.3, 0.13), TextColor3 = kolor, ZIndex = 66 }, 3)
		local mnLbl = label(tarcza, "x" .. mnoznik, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.585), Size = UDim2.fromScale(0.2, 0.065),
			ZIndex = 66 }, 2.5)
		-- znacznik: obracany uchwyt na środku koła, grot stoi na obręczy i wskazuje do środka (czubek na pasku)
		local uchwyt = new("Frame", { Name = "Wskazowka", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(1, 1), ZIndex = 65 }, tarcza)
		local igla = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.KuzniaZnacznik or "", ScaleType = Enum.ScaleType.Fit,
			AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.5 - PASEK_ZEW + 0.045), Size = UDim2.fromScale(0.15, 0.17), ZIndex = 65 }, uchwyt)
		if igla.Image == "" then
			igla.BackgroundTransparency, igla.BackgroundColor3, igla.Size = 0, Color3.fromRGB(230, 230, 240), UDim2.fromScale(0.03, 0.17)
		end
		-- kręcenie: kilka pełnych obrotów i zatrzymanie na kącie z serwera (los × 360°)
		local koniec = 360 * 5 + math.clamp(los, 0, 0.9999) * 360
		local kroki = 0
		local polaczenie = uchwyt:GetPropertyChangedSignal("Rotation"):Connect(function()
			local k = math.floor(uchwyt.Rotation / 15)
			if k ~= kroki then
				kroki = k
				L.sound("tick", 0.15, 1.4)
			end
		end)
		local tw = TS:Create(uchwyt, TweenInfo.new(CZAS_KRECENIA, Enum.EasingStyle.Quint, Enum.EasingDirection.Out), { Rotation = koniec })
		tw:Play()
		tw.Completed:Wait()
		polaczenie:Disconnect()
		-- wynik: przedmiot wskakuje na środkową płytę; przy sukcesie rośnie z falą i iskrami, przy porażce lawa stygnie,
		-- koło się trzęsie, a przedmiot czerwienieje i spada
		local Debris = game:GetService("Debris")
		local function drobiny(ile: number, barwa: Color3, wDol: boolean)
			for _ = 1, ile do
				local a = math.rad(math.random(0, 359))
				local d0, d1 = 0.1 + math.random() * 0.1, 0.36 + math.random() * 0.22
				local r = 0.012 + math.random() * 0.022
				local d = new("Frame", { BackgroundColor3 = barwa:Lerp(Color3.new(1, 1, 1), math.random() * 0.45), BorderSizePixel = 0,
					AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5 + math.sin(a) * d0, 0.5 - math.cos(a) * d0),
					Size = UDim2.fromScale(r, r), ZIndex = 68 }, tarcza)
				new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, d)
				local cel = if wDol then UDim2.fromScale(0.5 + math.sin(a) * d1 * 0.6, 0.62 + math.random() * 0.34)
					else UDim2.fromScale(0.5 + math.sin(a) * d1, 0.5 - math.cos(a) * d1)
				local czas = 0.5 + math.random() * 0.55
				TS:Create(d, TweenInfo.new(czas, Enum.EasingStyle.Quad, if wDol then Enum.EasingDirection.In else Enum.EasingDirection.Out),
					{ Position = cel, BackgroundTransparency = 1, Size = UDim2.fromScale(r * 0.35, r * 0.35) }):Play()
				Debris:AddItem(d, czas + 0.1)
			end
		end
		procent.Visible, mnLbl.Visible = false, false
		-- przedmiot w grupie: grupę da się barwić, obracać i wygaszać w całości
		local grupa = new("CanvasGroup", { Name = "Przedmiot", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.25, 0.25), ZIndex = 67 }, tarcza)
		local grupaSkala = new("UIScale", { Scale = 0.2 }, grupa)
		if przedmiot then
			local r = Dane.RzadkoscPoId[przedmiot.rzadkosc]
			L.ramkaPrzedmiotu(grupa, przedmiot.rzadkosc, r and r.kolor or Color3.new(1, 1, 1), przedmiot.ikona, { Size = UDim2.fromScale(1, 1), ZIndex = 67 })
		end
		TS:Create(grupaSkala, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		if sukces then
			L.sound("fanfare", 0.5, 1)
			L.sound("shine", 0.4, 1.1)
			-- pasek „unosi się”, fala w kolorze mnożnika rozchodzi się od środka, iskry lawy lecą na boki
			TS:Create(wycSkala, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1.07 }):Play()
			TS:Create(blask, TweenInfo.new(0.25), { ImageTransparency = 0.05 }):Play()
			if not lawa then
				for _, img in ipairs(paski) do
					img.ImageColor3 = kolor:Lerp(Color3.new(1, 1, 1), 0.25)
				end
			end
			for i = 0, 1 do
				local fala = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.KuzniaPoswiata or "", ImageColor3 = if i == 0 then kolor else Color3.fromRGB(255, 190, 80),
					ImageTransparency = 0.15, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.3, 0.3), ZIndex = 66 }, tarcza)
				TS:Create(fala, TweenInfo.new(0.7 + i * 0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
					{ Size = UDim2.fromScale(1.7, 1.7), ImageTransparency = 1 }):Play()
				Debris:AddItem(fala, 1.1)
			end
			drobiny(30, Color3.fromRGB(255, 150, 40), false)
			L.rzadkieTrafienie(scena, kolor, "UPGRADED x" .. mnoznik .. "!", if mnoznik >= 8 then 3 else 2, true)
			-- koło podskakuje, przedmiot rośnie i pulsuje, pod nim wyskakuje „×N”
			TS:Create(skala, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Scale = 1.06 }):Play()
			task.delay(0.14, function()
				TS:Create(skala, TweenInfo.new(0.4, Enum.EasingStyle.Bounce, Enum.EasingDirection.Out), { Scale = 1 }):Play()
			end)
			task.wait(0.22)
			TS:Create(grupaSkala, TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 2, true), { Scale = 1.22 }):Play()
			local znak = label(tarcza, "x" .. mnoznik, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.62, 0.6), Size = UDim2.fromScale(0.2, 0.1),
				TextColor3 = kolor, Rotation = -8, ZIndex = 69 }, 3)
			local znakSkala = new("UIScale", { Scale = 0 }, znak)
			TS:Create(znakSkala, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
			task.delay(0.35, function()
				drobiny(16, kolor, false)
			end)
			task.wait(0.5)
		else
			-- znacznik odbija się jak od ściany i wraca; czerwony błysk
			L.sound("hit", 0.6, 0.7)
			local r0 = uchwyt.Rotation
			TS:Create(uchwyt, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Rotation = r0 - 14 }):Play()
			task.delay(0.12, function()
				TS:Create(uchwyt, TweenInfo.new(0.5, Enum.EasingStyle.Elastic, Enum.EasingDirection.Out), { Rotation = r0 }):Play()
			end)
			local blysk = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(255, 50, 40), BackgroundTransparency = 0.5,
				BorderSizePixel = 0, ZIndex = 59 }, scena)
			TS:Create(blysk, TweenInfo.new(0.6), { BackgroundTransparency = 1 }):Play()
			Debris:AddItem(blysk, 0.7)
			-- lawa stygnie na ciemny kamień, poświata gaśnie, koło się trzęsie
			for _, img in ipairs(paski) do
				TS:Create(img, TweenInfo.new(0.5), { ImageColor3 = Color3.fromRGB(88, 78, 78) }):Play()
			end
			TS:Create(blask, TweenInfo.new(0.4), { ImageColor3 = Color3.fromRGB(255, 60, 40), ImageTransparency = 0.35 }):Play()
			TS:Create(tarcza, TweenInfo.new(0.5), { ImageColor3 = Color3.fromRGB(170, 150, 150) }):Play()
			TS:Create(grupa, TweenInfo.new(0.3), { GroupColor3 = Color3.fromRGB(255, 90, 70) }):Play()
			for i = 1, 9 do
				local sila = (10 - i) / 9 * 0.022
				tarcza.Position = UDim2.fromScale(0.5 + (math.random() - 0.5) * 2 * sila, 0.5 + (math.random() - 0.5) * 2 * sila)
				grupa.Rotation = (math.random() - 0.5) * 24 * (10 - i) / 9
				task.wait(0.04)
			end
			tarcza.Position = UDim2.fromScale(0.5, 0.5)
			-- przedmiot pęka i spada: kurczy się, obraca i gaśnie, sypie się popiół
			L.sound("boom", 0.35, 1.3)
			drobiny(24, Color3.fromRGB(70, 60, 60), true)
			drobiny(10, Color3.fromRGB(255, 80, 40), true)
			TS:Create(grupa, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
				{ Position = UDim2.fromScale(0.56, 1.02), Rotation = 55, GroupTransparency = 1 }):Play()
			TS:Create(grupaSkala, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0.55 }):Play()
			TS:Create(blask, TweenInfo.new(0.7), { ImageTransparency = 1 }):Play()
			task.wait(0.55)
			procent.Text, procent.TextColor3, procent.Visible = "DESTROYED", Color3.fromRGB(255, 90, 80), true
			procent.Size = UDim2.fromScale(0.32, 0.09)
			procent.Position = UDim2.fromScale(0.5, 0.5)
			local ps = new("UIScale", { Scale = 1.8 }, procent)
			TS:Create(ps, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 1 }):Play()
		end
		task.wait(1.3)
		dim:Destroy()
		poKoncu()
	end

	upBtn.Activated:Connect(function()
		if ctx.zajete() or not wybrany or not wybranyMnoznik then
			return
		end
		local p = plany[wybranyMnoznik :: number]
		if not p or not p.dostepny then
			return
		end
		local D = ctx.dostawca()
		if not D.ulepsz then
			return ctx.say("Upgrading needs the forge server")
		end
		ctx.zajete(true)
		local uid, m = wybrany.uid, wybranyMnoznik :: number
		local przed = wybrany
		local w = D.ulepsz(uid, m)
		if not w.ok then
			ctx.zajete(false)
			return ctx.say(w.tekst or "Cannot upgrade")
		end
		task.spawn(function()
			kolo(w.szansa or p.szansa, m, tonumber(w.los) or 0, w.sukces == true, przed, function()
				if w.sukces and w.przedmiot then
					wybrany = w.przedmiot
					if ctx.ekwipunek then
						ctx.ekwipunek.zKuzni(w.przedmiot)
					end
				else
					if ctx.ekwipunek and ctx.ekwipunek.usunWykuty then
						ctx.ekwipunek.usunWykuty(uid)
					end
					wybrany = nil
				end
				wybranyMnoznik = nil
				ctx.zajete(false)
				odswiez()
			end)
		end)
	end)

	return { odswiez = odswiez }
end

return M
