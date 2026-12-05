--[[
	OknaLosowania — wspólne klocki okien kuźni i enchantera (Paweł 1.12.2026): napisy, przyciski, bęben losujący,
	animacja rzadkiego trafienia, karta wyniku i tabela szans pod przyciskiem „?”.
	Bęben tylko ODGRYWA wynik, który już wylosował dostawca danych (docelowo serwer Karola) — sam niczego nie losuje.
]]
local TS = game:GetService("TweenService")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")
local RS = game:GetService("ReplicatedStorage")

local Icons = require(RS:WaitForChild("Shared"):WaitForChild("SkillTreeIcons"))

local M = {}
M.INK = Color3.fromRGB(20, 14, 18)
M.GOLD = Color3.fromRGB(255, 226, 96)
M.FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
M.Icons = Icons
local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local POP = TweenInfo.new(0.36, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
M.QUICK, M.POP = QUICK, POP
local SND = { tick = 106984966606682, charge = 94077390731779, boom = 94978851787238, shine = 130378474223829,
	fanfare = 9045751375, hit = 9113959343 }

function M.new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in pairs(props) do
		(o :: any)[k] = v
	end
	o.Parent = parent
	return o
end
local new = M.new

function M.label(parent: Instance?, s: string, props: { [string]: any }, stroke: number?): TextLabel
	local t = new("TextLabel", { BackgroundTransparency = 1, FontFace = M.FONT, Text = s, TextColor3 = Color3.new(1, 1, 1),
		TextScaled = true, Active = false }, nil)
	for k, v in pairs(props) do
		(t :: any)[k] = v
	end
	new("UIStroke", { Color = M.INK, Thickness = stroke or 2.5, LineJoinMode = Enum.LineJoinMode.Round }, t)
	t.Parent = parent
	return t
end
local label = M.label

function M.pressable(b: GuiButton): UIScale
	local sc = new("UIScale", {}, b)
	b.MouseEnter:Connect(function()
		TS:Create(sc, QUICK, { Scale = 1.05 }):Play()
	end)
	b.MouseLeave:Connect(function()
		TS:Create(sc, QUICK, { Scale = 1 }):Play()
	end)
	b.MouseButton1Down:Connect(function()
		TS:Create(sc, QUICK, { Scale = 0.95 }):Play()
	end)
	b.MouseButton1Up:Connect(function()
		TS:Create(sc, QUICK, { Scale = 1.05 }):Play()
	end)
	return sc
end

function M.sound(name: string, volume: number, speed: number?)
	local s = new("Sound", { SoundId = "rbxassetid://" .. SND[name], Volume = volume, PlaybackSpeed = speed or 1 }, SoundService)
	s:Play()
	Debris:AddItem(s, 6)
end

-- płyta 9-polowa z grafiki (panel) albo — gdy grafiki brak — ciemny zaokrąglony prostokąt
-- image: asset id albo { image = asset id, slice = Rect } — każda płyta ma własne pole środka (różne rozmiary grafik)
function M.plyta(parent: Instance?, image: any, props: { [string]: any }): GuiObject
	local p
	local slice: Rect? = nil
	if type(image) == "table" then
		slice, image = image.slice, image.image
	end
	if image and image ~= "" then
		p = new("ImageLabel", { BackgroundTransparency = 1, Image = image, ScaleType = Enum.ScaleType.Slice,
			SliceCenter = slice or Rect.new(90, 90, 422, 422), SliceScale = 0.3, Active = true }, nil)
	else
		p = new("Frame", { BackgroundColor3 = Color3.fromRGB(26, 22, 40), BorderSizePixel = 0, Active = true }, nil)
		new("UICorner", { CornerRadius = UDim.new(0.08, 0) }, p)
		new("UIStroke", { Color = M.INK, Thickness = 4 }, p)
	end
	for k, v in pairs(props) do
		(p :: any)[k] = v
	end
	p.Parent = parent
	return p
end

------------------------------------------------------------ scenka w świecie (animacja kowala / maga — Karol)
-- Na czas scenki okno znika, a bęben kręci się z boku ekranu, żeby nie zasłaniać animacji (Paweł 1.12.2026).
-- Sygnał dla skryptu scenki: ReplicatedStorage.ScenkaLosowania (BindableEvent, po stronie klienta):
--   Fire("start", "kuznia" | "enchanter", { czas = sekundy kręcenia bębna, rodzaj = … })  — okno właśnie zniknęło
--   Fire("koniec", "kuznia" | "enchanter")                                                — gracz zamknął kartę wyniku
-- Bęben ma jedno pole i stoi na dole ekranu. Położenie można zmienić atrybutami tego obiektu:
-- BebenStrona = "dol" | "gora" | "prawa" | "lewa" (domyślnie dół), BebenWysokosc = ułamek wysokości ekranu (domyślnie 0.16).
local sygnalScenki = RS:FindFirstChild("ScenkaLosowania")
if not sygnalScenki then
	sygnalScenki = new("BindableEvent", { Name = "ScenkaLosowania" }, RS)
end
M.CZAS_BEBNA = 3.3

-- Kamera kinowa (KinoLosowania, Paweł 5.12.2026): etapy "start" / "wynik" (bęben stanął) / "koniec"; pole dane.gui
-- (okno, które ma zostać widoczne) nie idzie dalej w sygnale.
local okKino, Kino = pcall(function()
	return require(script.Parent:WaitForChild("KinoLosowania", 10)) :: any
end)
function M.scenka(etap: string, rodzaj: string, dane: any?)
	if okKino and type(Kino) == "table" and type(Kino[etap]) == "function" then
		local ok, blad = pcall(Kino[etap], rodzaj, dane)
		if not ok then
			warn("[KinoLosowania] " .. tostring(blad))
		end
	end
	local dalej = dane
	if type(dane) == "table" and dane.gui ~= nil then
		dalej = table.clone(dane)
		dalej.gui = nil
	end
	(sygnalScenki :: BindableEvent):Fire(etap, rodzaj, dalej)
end

------------------------------------------------------------ bęben
-- pola = { { tekst, kolor, ikona?, plyta? } }; wynik = indeks pola, na którym bęben staje (podaje go dostawca danych).
--   plyta = grafika kafla rzadkości (LosPlyta<Rzadkość>); bez niej pole jest kolorowym prostokątem.
-- ramka = { image, okno = { x0, y0, x1, y1 } w ułamkach grafiki, proporcje } albo nil (rama rysowana kodem)
-- opcje.rzedy = ile pól widać naraz (domyślnie 1 — mały bęben, który nie zasłania animacji w świecie);
-- opcje.scenka = true: bez przyciemnienia, bęben przy krawędzi ekranu (atrybuty BebenStrona, BebenWysokosc).
function M.beben(warstwa: GuiObject, ramka: any, pola: { any }, wynik: number, onDone: () -> (), opcje: any?)
	local scenka = opcje ~= nil and opcje.scenka == true
	local R: number = opcje and opcje.rzedy or 1
	local dim = new("TextButton", { Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0),
		BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 40 }, warstwa)
	local holder = new("Frame", { BackgroundTransparency = 1, ZIndex = 41 }, dim)
	if scenka then
		local strona = sygnalScenki:GetAttribute("BebenStrona")
		local wys = sygnalScenki:GetAttribute("BebenWysokosc")
		local h = typeof(wys) == "number" and wys or (R == 1 and 0.16 or 0.56)
		if strona == "lewa" or strona == "prawa" then
			local lewa = strona == "lewa"
			holder.AnchorPoint, holder.Position = Vector2.new(lewa and 0 or 1, 0.5), UDim2.fromScale(lewa and 0.015 or 0.985, 0.5)
		elseif strona == "gora" then
			holder.AnchorPoint, holder.Position = Vector2.new(0.5, 0), UDim2.fromScale(0.5, 0.06)
		else -- domyślnie dół ekranu, nad paskiem umiejętności
			holder.AnchorPoint, holder.Position = Vector2.new(0.5, 1), UDim2.fromScale(0.5, 0.86)
		end
		holder.Size = UDim2.fromScale(0.7, h)
	else
		TS:Create(dim, TweenInfo.new(0.2), { BackgroundTransparency = 0.4 }):Play()
		holder.AnchorPoint, holder.Position, holder.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.7, R == 1 and 0.3 or 0.8)
	end
	local prop = ramka and ramka.proporcje or (R == 1 and 2.5 or 0.78)
	new("UIAspectRatioConstraint", { AspectRatio = prop }, holder)
	local hsc = new("UIScale", { Scale = 0.6 }, holder)
	TS:Create(hsc, POP, { Scale = 1 }):Play()
	local ox0, oy0, ox1, oy1 = 0.06, 0.1, 0.94, 0.9
	if ramka then
		new("ImageLabel", { BackgroundTransparency = 1, Image = ramka.image, ScaleType = Enum.ScaleType.Stretch, Size = UDim2.fromScale(1, 1), ZIndex = 41 }, holder)
		ox0, oy0, ox1, oy1 = table.unpack(ramka.okno)
	else
		local bg = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromRGB(34, 28, 30), BorderSizePixel = 0, ZIndex = 41 }, holder)
		new("UICorner", { CornerRadius = UDim.new(0.12, 0) }, bg)
		new("UIStroke", { Color = Color3.fromRGB(232, 178, 62), Thickness = 5 }, bg)
	end
	local clip = new("Frame", { ClipsDescendants = true, Position = UDim2.fromScale(ox0, oy0), Size = UDim2.fromScale(ox1 - ox0, oy1 - oy0),
		BackgroundColor3 = Color3.fromRGB(12, 10, 16), BorderSizePixel = 0, ZIndex = 42 }, holder)
	local strip = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 42 }, clip)
	local cells = {}
	local plyty = {}
	for i, p in ipairs(pola) do
		local c
		if p.plyta then
			-- kafel rzadkości na całą szerokość okna, z trzech wycinków tej samej grafiki (824 × 329 px): lewy koniec
			-- z klejnotem i prawy koniec trzymają proporcje, rozciąga się tylko środek. Środek zaczyna się dokładnie pod
			-- końcem (pętla bębna liczy to z rzeczywistych wymiarów pola) — inaczej między nimi widać ciemną szczelinę.
			c = new("Frame", { BackgroundTransparency = 1, ZIndex = 42 }, nil)
			local srodekPlyty = new("ImageLabel", { BackgroundTransparency = 1, Image = p.plyta, ImageRectOffset = Vector2.new(150, 0),
				ImageRectSize = Vector2.new(524, 329), ScaleType = Enum.ScaleType.Stretch, Position = UDim2.fromScale(0.1, 0), Size = UDim2.fromScale(0.8, 1),
				ZIndex = 42 }, c)
			local lewy = new("ImageLabel", { BackgroundTransparency = 1, Image = p.plyta, ImageRectOffset = Vector2.new(0, 0), ImageRectSize = Vector2.new(170, 329),
				ScaleType = Enum.ScaleType.Stretch, Size = UDim2.fromScale(1, 1), ZIndex = 42 }, c)
			new("UIAspectRatioConstraint", { AspectRatio = 170 / 329, DominantAxis = Enum.DominantAxis.Height, AspectType = Enum.AspectType.ScaleWithParentSize }, lewy)
			local prawy = new("ImageLabel", { BackgroundTransparency = 1, Image = p.plyta, ImageRectOffset = Vector2.new(654, 0), ImageRectSize = Vector2.new(170, 329),
				ScaleType = Enum.ScaleType.Stretch, AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromScale(1, 1), ZIndex = 42 }, c)
			new("UIAspectRatioConstraint", { AspectRatio = 170 / 329, DominantAxis = Enum.DominantAxis.Height, AspectType = Enum.AspectType.ScaleWithParentSize }, prawy)
			table.insert(plyty, { pole = c, srodek = srodekPlyty })
		else
			c = new("Frame", { BackgroundColor3 = p.kolor, BorderSizePixel = 0, ZIndex = 42 }, nil)
			new("UICorner", { CornerRadius = UDim.new(0.16, 0) }, c)
			new("UIStroke", { Color = M.INK, Thickness = 3 }, c)
			new("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(170, 170, 170)) }, c)
		end
		c.AnchorPoint, c.Position, c.Size = Vector2.new(0.5, 0), UDim2.new(0.5, 0, (i - 1) / R, 3), UDim2.new(0.98, 0, 1 / R, -6)
		c.Parent = strip
		-- kafel z grafiki ma klejnot po lewej: ikona i napis stoją za nim
		local x0 = p.plyta and 0.15 or 0.06
		-- napis stoi na środku kafla: pole napisu ma równe marginesy z obu stron (z ikoną — szersze, żeby na nią nie wchodził)
		local margines = p.plyta and 0.14 or 0.08
		if p.ikona then
			new("ImageLabel", { BackgroundTransparency = 1, Image = p.ikona, ScaleType = Enum.ScaleType.Fit, Position = UDim2.fromScale(x0, 0.15),
				Size = UDim2.fromScale(0.16, 0.7), ZIndex = 43 }, c)
			margines = x0 + 0.17
		end
		label(c, p.tekst, { Position = UDim2.fromScale(margines, 0.28), Size = UDim2.fromScale(1 - 2 * margines, 0.44), ZIndex = 43 }, 3)
		cells[i] = c
	end
	if R > 1 then -- jasna ramka środkowego rzędu
		local mid = new("Frame", { Position = UDim2.fromScale(0, (R - 1) / 2 / R), Size = UDim2.fromScale(1, 1 / R), BackgroundTransparency = 1, ZIndex = 44 }, clip)
		new("UIStroke", { Color = M.GOLD, Thickness = 4 }, mid)
	end

	local T = M.CZAS_BEBNA
	local c0 = (R + 1) / 2 -- numer rzędu, w którym stoi wynik
	local yStart, yEnd = (c0 - 1) / R, (c0 - wynik) / R
	local t0 = os.clock()
	local last = 1
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local u = math.clamp((os.clock() - t0) / T, 0, 1)
		local e = 1 - (1 - u) ^ 4
		for _, pl in ipairs(plyty) do
			local rozmiar = pl.pole.AbsoluteSize
			if rozmiar.X > 0 then
				-- koniec kafla ma 170/329 wysokości pola; środek wchodzi pod oba końce o 12% ich szerokości
				local koniec = math.min(0.45, rozmiar.Y * 170 / 329 / rozmiar.X) * 0.88
				pl.srodek.Position, pl.srodek.Size = UDim2.fromScale(koniec, 0), UDim2.fromScale(1 - 2 * koniec, 1)
			end
		end
		local y = yStart + (yEnd - yStart) * e
		strip.Position = UDim2.fromScale(0, y)
		local idx = math.clamp(math.floor(c0 - y * R + 0.5), 1, #pola)
		if idx ~= last then
			last = idx
			M.sound("tick", 0.3, 0.8 + 0.5 * u)
		end
		if u >= 1 then
			conn:Disconnect()
			local sc = new("UIScale", { Scale = 1.2 }, cells[wynik])
			TS:Create(sc, POP, { Scale = 1 }):Play()
			M.sound("shine", 0.5, 1.1)
			task.delay(0.75, function()
				onDone()
				TS:Create(hsc, TweenInfo.new(0.15), { Scale = 0.7 }):Play()
				TS:Create(dim, TweenInfo.new(0.15), { BackgroundTransparency = 1 }):Play()
				Debris:AddItem(dim, 0.2)
			end)
		end
	end)
end

-- pola bębna: `n` losowych z listy `pula` (wagi = szanse, żeby bęben wyglądał uczciwie), wynik na trzecim od końca
function M.polaBebna(pula: { any }, szanse: { [string]: number }, wynikId: string, n: number): ({ any }, number)
	local rng = Random.new()
	local pola = {}
	local poId = {}
	for _, p in ipairs(pula) do
		poId[p.id] = p
	end
	-- wagi pól na taśmie: szansa, ale nie mniej niż 4% — rzadkie pola też przelatują, żeby było na co czekać
	-- (to tylko wygląd taśmy; wynik podaje dostawca danych)
	local suma = 0
	for _, p in ipairs(pula) do
		suma += math.max(szanse[p.id] or 0, 0.04)
	end
	for i = 1, n do
		local x, acc, pick = rng:NextNumber() * suma, 0, pula[#pula]
		for _, p in ipairs(pula) do
			acc += math.max(szanse[p.id] or 0, 0.04)
			if x <= acc then
				pick = p
				break
			end
		end
		pola[i] = pick
	end
	local wynik = n - 2
	pola[wynik] = poId[wynikId]
	return pola, wynik
end

------------------------------------------------------------ rzadkie trafienie
-- stopien: 3 = Epic, 4 = Legendary, 5 = Unique (niższe: tylko krótki błysk)
-- lekko = true (scenka): słabszy błysk, żeby nie zasłonić animacji w świecie
function M.rzadkieTrafienie(warstwa: GuiObject, kolor: Color3, napis: string, stopien: number, lekko: boolean?)
	local fl = new("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = kolor, BackgroundTransparency = (lekko and 0.72) or (stopien >= 3 and 0.25 or 0.7),
		BorderSizePixel = 0, ZIndex = 60 }, warstwa)
	local tw = TS:Create(fl, TweenInfo.new(stopien >= 4 and 0.9 or 0.5), { BackgroundTransparency = 1 })
	tw.Completed:Connect(function()
		fl:Destroy()
	end)
	tw:Play()
	if stopien < 3 then
		return
	end
	M.sound("boom", 0.3 + 0.08 * stopien, 1.4 - 0.1 * stopien)
	if stopien >= 4 then
		task.delay(0.15, function()
			M.sound("fanfare", 0.35, stopien >= 5 and 1 or 1.15)
		end)
	end
	local ile = ({ [3] = 18, [4] = 30, [5] = 44 })[stopien] or 18
	for i = 1, ile do
		local a = (i / ile) * math.pi * 2 + math.random() * 0.4
		local r = 0.22 + math.random() * 0.3
		local s = 0.03 + math.random() * 0.045
		local o = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.HexSpark or "", AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(s, s), SizeConstraint = Enum.SizeConstraint.RelativeXX,
			ImageColor3 = (i % 3 == 0) and Color3.new(1, 1, 1) or kolor, Rotation = math.random(0, 90), ZIndex = 61 }, warstwa)
		local t = TS:Create(o, TweenInfo.new(0.8 + math.random() * 0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
			{ Position = UDim2.fromScale(0.5 + math.cos(a) * r, 0.5 + math.sin(a) * r * 1.3), ImageTransparency = 1, Rotation = o.Rotation + 180 })
		t.Completed:Connect(function()
			o:Destroy()
		end)
		t:Play()
	end
	local big = label(warstwa, napis, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.16), Size = UDim2.fromScale(0.6, 0.14),
		TextColor3 = kolor, ZIndex = 62 }, 5)
	local bsc = new("UIScale", { Scale = 0.2 }, big)
	TS:Create(bsc, POP, { Scale = 1 }):Play()
	if stopien >= 4 then
		TS:Create(big, TweenInfo.new(0.12, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 6, true), { Rotation = 4 }):Play()
	end
	task.delay(1.9, function()
		local st = big:FindFirstChildOfClass("UIStroke")
		TS:Create(big, TweenInfo.new(0.4), { TextTransparency = 1 }):Play()
		if st then
			TS:Create(st, TweenInfo.new(0.4), { Transparency = 1 }):Play()
		end
		Debris:AddItem(big, 0.5)
	end)
end

------------------------------------------------------------ ramka przedmiotu w kolorze rzadkości
-- Ozdobna ramka z grafiki (LosRamka<Rzadkość>) z ikoną przedmiotu w środku; bez grafiki — kolorowy kafel.
-- Wnętrze ramki w ułamkach grafiki: tools/kuznia_assets.py → layout.json (LosRamka).
M.RAMKA_WNETRZE = { 0.1602, 0.2051, 0.8398, 0.8555 }
function M.ramkaPrzedmiotu(parent: Instance?, rzadkosc: string?, kolor: Color3, ikona: string?, props: { [string]: any }): GuiObject
	local img = rzadkosc and Icons["LosRamka" .. rzadkosc]
	local f
	local wn = { 0.08, 0.08, 0.92, 0.92 }
	if img then
		f = new("ImageLabel", { BackgroundTransparency = 1, Image = img, ScaleType = Enum.ScaleType.Fit }, nil)
		wn = M.RAMKA_WNETRZE
	else
		f = new("Frame", { BackgroundColor3 = kolor, BorderSizePixel = 0 }, nil)
		new("UICorner", { CornerRadius = UDim.new(0.14, 0) }, f)
		new("UIStroke", { Color = M.INK, Thickness = 3 }, f)
		new("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(120, 120, 130)) }, f)
	end
	for k, v in pairs(props) do
		(f :: any)[k] = v
	end
	f.Parent = parent
	new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, Image = ikona or "", ScaleType = Enum.ScaleType.Fit,
		Position = UDim2.fromScale(wn[1] + 0.02, wn[2] + 0.02), Size = UDim2.fromScale(wn[3] - wn[1] - 0.04, wn[4] - wn[2] - 0.04),
		ZIndex = (props.ZIndex or 1) + 1 }, f)
	return f
end

------------------------------------------------------------ karta wyniku
-- Wiersz statystyki: napis w kolorze statystyki, odstęp i ikonka ZA napisem; cała grupa wyśrodkowana. Pozycje liczone
-- z TextBounds jako ułamek szerokości wiersza — UIScale karty skaluje oba tak samo, więc animacja niczego nie psuje.
local function wierszKarty(parent: GuiObject, l: any, y: number, h: number, z: number)
	if type(l) == "string" then
		local t = label(parent, l, { Position = UDim2.fromScale(0.13, y), Size = UDim2.fromScale(0.74, h), TextWrapped = true,
			TextColor3 = Color3.fromRGB(190, 240, 255), ZIndex = z }, 2)
		new("UITextSizeConstraint", { MaxTextSize = 30 }, t)
		return
	end
	local row = new("Frame", { BackgroundTransparency = 1, Position = UDim2.fromScale(0.13, y), Size = UDim2.fromScale(0.74, h), ZIndex = z }, parent)
	local SZER_NAPISU = l.obraz and 0.86 or 1
	local t = label(row, l.tekst, { Size = UDim2.fromScale(SZER_NAPISU, 1), TextColor3 = l.kolor or Color3.fromRGB(190, 240, 255), ZIndex = z }, 2)
	if not l.obraz then
		return
	end
	local ik = new("ImageLabel", { BackgroundTransparency = 1, Image = l.obraz, ImageRectOffset = l.wycinek or Vector2.zero,
		ImageRectSize = l.rozmiar or Vector2.zero, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0, 0.5),
		Size = UDim2.fromScale(1.25, 1.25), SizeConstraint = Enum.SizeConstraint.RelativeYY, ZIndex = z + 1 }, row)
	local ODSTEP = 0.03
	local function ustaw()
		local W = row.AbsoluteSize.X
		if W <= 0 then
			return
		end
		local tw = t.TextBounds.X / W
		local iw = ik.AbsoluteSize.X / W
		local start = 0.5 - (tw + ODSTEP + iw) / 2
		t.Position = UDim2.fromScale(start - SZER_NAPISU / 2 + tw / 2, 0)
		ik.Position = UDim2.fromScale(start + tw + ODSTEP, 0.5)
	end
	t:GetPropertyChangedSignal("TextBounds"):Connect(ustaw)
	row:GetPropertyChangedSignal("AbsoluteSize"):Connect(ustaw)
	ustaw()
end

-- dane = { ikona, nazwa, podtytul, kolor, rzadkosc, nowy?, linie = { string | { tekst, kolor?, obraz?, wycinek?, rozmiar? } } }
-- Układ w ułamkach karty, wszystko wewnątrz ramy płyty (Paweł 1.12: „żeby wszystko mieściło się w ramkach”):
-- ramka przedmiotu 0,04–0,45 · nazwa 0,46–0,53 · rzadkość 0,54–0,59 · statystyki 0,61–0,82 · OK 0,84–0,925.
function M.karta(warstwa: GuiObject, plytaImg: any, dane: any, onClose: (() -> ())?)
	local dim = new("TextButton", { Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0),
		BackgroundTransparency = 0.45, BorderSizePixel = 0, ZIndex = 50 }, warstwa)
	local card = M.plyta(dim, plytaImg, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.36, 0.74), ZIndex = 51 })
	new("UIAspectRatioConstraint", { AspectRatio = 0.82 }, card)
	local sc = new("UIScale", { Scale = 0.5 }, card)
	TS:Create(sc, POP, { Scale = 1 }):Play()
	-- przedmiot „wypada” w ozdobnej ramce swojej rzadkości: ramka wjeżdża z obrotem i rośnie
	local tile = M.ramkaPrzedmiotu(card, dane.rzadkosc, dane.kolor, dane.ikona, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.04),
		Size = UDim2.fromScale(0.52, 0.41), ZIndex = 52 })
	new("UIAspectRatioConstraint", { AspectRatio = 1 }, tile)
	local tsc = new("UIScale", { Scale = 0.3 }, tile)
	tile.Rotation = -25
	TS:Create(tsc, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	TS:Create(tile, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Rotation = 0 }):Play()
	if dane.nowy then -- nowy przedmiot w katalogu: czerwona plakietka na rogu ramki zamiast linijki nad przyciskiem
		local znak = new("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.75, 0.075), Size = UDim2.fromScale(0.2, 0.055),
			BackgroundColor3 = Color3.fromRGB(232, 62, 62), BorderSizePixel = 0, Rotation = 12, ZIndex = 55 }, card)
		new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, znak)
		new("UIStroke", { Color = M.INK, Thickness = 2.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, znak)
		label(znak, "NEW!", { Position = UDim2.fromScale(0.12, 0.14), Size = UDim2.fromScale(0.76, 0.72), ZIndex = 56 }, 2)
		local zs = new("UIScale", { Scale = 0 }, znak)
		TS:Create(zs, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.45), { Scale = 1 }):Play()
	end
	label(card, dane.nazwa, { Position = UDim2.fromScale(0.13, 0.46), Size = UDim2.fromScale(0.74, 0.07), ZIndex = 52 }, 3)
	label(card, dane.podtytul, { Position = UDim2.fromScale(0.22, 0.54), Size = UDim2.fromScale(0.56, 0.05), TextColor3 = dane.kolor, ZIndex = 52 }, 3)
	local n = #dane.linie
	local OBSZAR = 0.21
	local h = if n == 1 and type(dane.linie[1]) == "string" then 0.1 else math.min(0.042, OBSZAR / math.max(n, 1))
	local gora = 0.61 + (n == 1 and 0 or (OBSZAR - n * h) / 4) -- przy kilku wierszach lekko w dół, ale zawsze nad OK
	for i, l in ipairs(dane.linie) do
		wierszKarty(card, l, gora + (i - 1) * h + h * 0.07, h * 0.86, 52)
	end
	local ok = new("TextButton", { Name = "Ok", Text = "", AutoButtonColor = false, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.925),
		Size = UDim2.fromScale(0.38, 0.085), BackgroundColor3 = Color3.fromRGB(72, 196, 92), BorderSizePixel = 0, ZIndex = 52 }, card)
	new("UICorner", { CornerRadius = UDim.new(0.3, 0) }, ok)
	new("UIStroke", { Color = M.INK, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, ok)
	label(ok, "OK", { Position = UDim2.fromScale(0.2, 0.15), Size = UDim2.fromScale(0.6, 0.7), ZIndex = 53 }, 3)
	M.pressable(ok)
	local function zamknij()
		dim:Destroy()
		if onClose then
			onClose()
		end
	end
	ok.Activated:Connect(zamknij)
end

------------------------------------------------------------ tabela szans („?”)
-- wiersze = { { tekst, procent (ułamek) albo nil dla nagłówka / opisu, kolor } }
function M.tabelaSzans(warstwa: GuiObject, plytaImg: any, tytul: string, wiersze: { any })
	local dim = new("TextButton", { Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(0, 0, 0),
		BackgroundTransparency = 0.45, BorderSizePixel = 0, ZIndex = 50 }, warstwa)
	local card = M.plyta(dim, plytaImg, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52), Size = UDim2.fromScale(0.42, 0.8), ZIndex = 51 })
	card.Active = false -- kliknięcie w dowolne miejsce (także w tabelę) zamyka
	local sc = new("UIScale", { Scale = 0.6 }, card)
	TS:Create(sc, POP, { Scale = 1 }):Play()
	label(card, tytul, { Position = UDim2.fromScale(0.08, 0.05), Size = UDim2.fromScale(0.84, 0.08), TextColor3 = M.GOLD, ZIndex = 52 }, 3)
	local list = new("ScrollingFrame", { Position = UDim2.fromScale(0.08, 0.15), Size = UDim2.fromScale(0.84, 0.72), BackgroundTransparency = 1, BorderSizePixel = 0,
		CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 6, ZIndex = 52 }, card)
	new("UIListLayout", { Padding = UDim.new(0, 4), SortOrder = Enum.SortOrder.LayoutOrder }, list)
	for i, w in ipairs(wiersze) do
		local row = new("Frame", { Size = UDim2.new(1, -8, 0, 0), BackgroundTransparency = w.procent and 0.55 or 1, BackgroundColor3 = Color3.new(0, 0, 0),
			BorderSizePixel = 0, LayoutOrder = i, ZIndex = 52 }, list)
		new("UIAspectRatioConstraint", { AspectRatio = 11, AspectType = Enum.AspectType.ScaleWithParentSize, DominantAxis = Enum.DominantAxis.Width }, row)
		new("UICorner", { CornerRadius = UDim.new(0.3, 0) }, row)
		label(row, w.tekst, { Position = UDim2.fromScale(0.03, 0.14), Size = UDim2.fromScale(w.procent and 0.62 or 0.94, 0.72),
			TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = w.kolor or Color3.new(1, 1, 1), ZIndex = 53 }, 2)
		if w.procent then
			local p = w.procent * 100
			label(row, string.format(p >= 10 and "%.1f%%" or (p >= 0.1 and "%.2f%%" or "%.3f%%"), p), { Position = UDim2.fromScale(0.66, 0.14),
				Size = UDim2.fromScale(0.31, 0.72), TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = w.kolor or Color3.new(1, 1, 1), ZIndex = 53 }, 2)
		end
	end
	label(card, "TAP ANYWHERE TO CLOSE", { Position = UDim2.fromScale(0.2, 0.9), Size = UDim2.fromScale(0.6, 0.045), TextColor3 = Color3.fromRGB(170, 170, 190), ZIndex = 52 }, 2)
	dim.Activated:Connect(function()
		dim:Destroy()
	end)
end

return M
