--[[
	MenuKolowe — menu kołowe wokół przycisku albo przedmiotu (Paweł 1.12.2026).
	Pierścień z grafiki (MenuPierscienKuznia / MenuPierscienPrzedmiot), na nim pola: ikona, napis i mały podpis.
	Podziałki między polami rysuje kod pod dokładnym kątem, więc jeden pierścień obsługuje 2, 3 i 5 pól.

	M.otworz({
		przy = GuiObject,            -- menu otwiera się wokół środka tego obiektu (albo pozycja = Vector2 na ekranie)
		pierscien = asset id,        -- grafika pierścienia
		srodek = asset id?,          -- obrazek w otworze pierścienia (np. ikona przedmiotu)
		skala = number?,             -- mnożnik wielkości pierścienia (menu przedmiotu jest mniejsze: 0.8)
		styl = "candy"?,             -- makieta 04 (Candy Sky): błękitny pierścień z kitu z gotowymi podziałkami na dwa pola
		                             --   (góra i dół), w polu ikona z lewej, napis i podpis z prawej; ze styl = "candy" I własnym
		                             --   `pierscien` (bez podziałek w grafice, np. KuzMenuPierscien) podziałki rysuje kod
		                             --   w barwach Candy, a pola mają ikonę nad napisem (dowolna liczba pól, playtest #15)
		rOtworu = number?,           -- promień otworu z obwódką (ułamek średnicy) dla własnego pierścienia Candy (domyślnie 0,25)
		pola = { { ikona, napis, podpis?, kolorPodpisu?, kat?, skalaIkony?, dx?, onClick } },  -- dx: przesunięcie ikony w poziomie (ułamek pola)
	})
	kat = środek pola w stopniach (0 = prawo, 90 = góra); bez kątów pola idą równo od góry zgodnie z zegarem.
	Wybór: kliknięcie albo dotknięcie pola; kliknięcie poza pierścieniem albo w otwór zamyka menu. Jedno menu naraz.
	Animacja: pierścień wykręca się i rośnie, pola wyskakują po kolei; pole pod kursorem rośnie i świeci.
]]
local Players = game:GetService("Players")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")
local GuiService = game:GetService("GuiService")
local RunService = game:GetService("RunService")

local L = require(script.Parent:WaitForChild("OknaLosowania"))
local Kit = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local Icons, new, label = L.Icons, L.new, L.label

local M = {}
M.Icons = Icons
M.Candy = Kit.Menu -- części menu w stylu Candy Sky: Pierscien, Rybka, Anuluj (tools/karta_candy_czesci.py)
local player = Players.LocalPlayer
local gui: ScreenGui? = nil
local otwarte: any = nil

-- pierścień w ułamkach średnicy grafiki: otwór do 0,19, pas do 0,45 (tools/kuznia_assets.py — pomiar otworu)
local R_OTWOR, R_PAS = 0.2, 0.455
local R_SRODEK_POLA = (R_OTWOR + R_PAS) / 2

local ZAPAS_TLA = 400 -- Karol 15.12, telefon: o tyle ściemnienie wychodzi poza obszar bezpieczny (do krawędzi ekranu)
local function warstwa(): ScreenGui
	if not gui or not gui.Parent then
		gui = new("ScreenGui", { Name = "MenuKolowe", ResetOnSpawn = false, IgnoreGuiInset = true, DisplayOrder = 60,
			ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, player:WaitForChild("PlayerGui"))
		-- Karol 15.12, telefon: układ w obszarze bezpiecznym, ale ściemnienie „Tlo” wychodzi poza niego (ZAPAS_TLA)
		pcall(function()
			(gui :: any).ClipToDeviceSafeArea = false
		end)
	end
	return gui :: ScreenGui
end

function M.zamknij()
	local o = otwarte
	if not o then
		return
	end
	otwarte = nil
	for _, c in ipairs(o.conns) do
		c:Disconnect()
	end
	TS:Create(o.root, TweenInfo.new(0.12), { BackgroundTransparency = 1 }):Play()
	local tw = TS:Create(o.sc, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0 })
	tw.Completed:Connect(function()
		o.root:Destroy()
	end)
	tw:Play()
end

-- krótki napis unoszący się nad miejscem menu (np. „+120” po sprzedaży)
function M.napis(pozycja: Vector2, tekst: string, kolor: Color3?)
	local t = label(warstwa(), tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(pozycja.X, pozycja.Y), Size = UDim2.fromOffset(420, 34),
		TextColor3 = kolor or L.GOLD, ZIndex = 20 }, 3)
	local st = t:FindFirstChildOfClass("UIStroke")
	TS:Create(t, TweenInfo.new(1.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.fromOffset(pozycja.X, pozycja.Y - 70), TextTransparency = 1 }):Play()
	if st then
		TS:Create(st, TweenInfo.new(1.6), { Transparency = 1 }):Play()
	end
	game:GetService("Debris"):AddItem(t, 1.7)
end

local function srodekObiektu(o: GuiObject): Vector2
	local p = o.AbsolutePosition + o.AbsoluteSize / 2
	local sg = o:FindFirstAncestorOfClass("ScreenGui")
	if sg and not sg.IgnoreGuiInset then
		p += GuiService:GetGuiInset() -- okno liczy pozycje od dołu paska Roblox, menu od góry ekranu
	end
	return p
end

function M.otworz(opts: any): Vector2
	M.zamknij()
	local g = warstwa()
	local ekran = g.AbsoluteSize
	-- styl „candy” z własnym pierścieniem (opts.pierscien, bez podziałek w grafice — np. menu ARMOR kuźni, playtest #15):
	-- podziałki rysuje kod w barwach Candy (biała kreska z granatowym obrysem), pola jak w zwykłym menu (ikona nad napisem)
	local candyWlasny = opts.styl == "candy" and opts.pierscien ~= nil
	local candy = opts.styl == "candy" and Kit.Menu ~= nil and not candyWlasny
	-- promienie w ułamkach średnicy: pierścień Candy ma szerszy otwór i pas do samej krawędzi
	local rOtwor = if candy then Kit.Menu.ROtworu elseif candyWlasny then (opts.rOtworu or 0.25) else R_OTWOR
	local rPas = if candy or candyWlasny then 0.488 else R_PAS
	local rSrodek = (rOtwor + rPas) / 2
	local pierscien = if candy then Kit.Menu.Pierscien else (opts.pierscien or "")
	-- własny pierścień Candy ma wąski pas (ok. 0,24 średnicy), więc rysujemy go większym, żeby ikona i napis miały miejsce
	local R = math.clamp(ekran.Y * (if candyWlasny then 0.26 else 0.21), 105, if candyWlasny then 230 else 190) * (opts.skala or 1)
	local pos: Vector2 = opts.pozycja or srodekObiektu(opts.przy)
	local cx = math.clamp(pos.X, R + 6, math.max(R + 6, ekran.X - R - 6))
	local cy = math.clamp(pos.Y, R + 6, math.max(R + 6, ekran.Y - R - 6))
	local srodek = Vector2.new(cx, cy)

	-- Karol 15.12, telefon: tło sięga krawędzi ekranu (pod wcięcie) — wychodzi o ZAPAS_TLA poza obszar bezpieczny,
	-- więc pierścień (pozycja w obszarze bezpiecznym) przesuwa się w nim o tyle samo
	local root = new("TextButton", { Name = "Tlo", Text = "", AutoButtonColor = false, Position = UDim2.fromOffset(-ZAPAS_TLA, -ZAPAS_TLA),
		Size = UDim2.new(1, 2 * ZAPAS_TLA, 1, 2 * ZAPAS_TLA), BackgroundColor3 = Color3.new(0, 0, 0),
		BackgroundTransparency = 1, BorderSizePixel = 0 }, g)
	root:SetAttribute("BezDzwieku", true)
	TS:Create(root, TweenInfo.new(0.15), { BackgroundTransparency = 0.55 }):Play()
	local ring = new("ImageLabel", { Name = "Pierscien", BackgroundTransparency = 1, Image = pierscien, ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(cx + ZAPAS_TLA, cy + ZAPAS_TLA), Size = UDim2.fromOffset(R * 2, R * 2), Rotation = -45, ZIndex = 2 }, root)
	if pierscien == "" then -- bez grafiki: ciemne koło
		ring.BackgroundTransparency, ring.BackgroundColor3 = 0, Color3.fromRGB(28, 26, 40)
		new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, ring)
		new("UIStroke", { Color = L.GOLD, Thickness = 4 }, ring)
	end
	local sc = new("UIScale", { Scale = 0 }, ring)
	TS:Create(sc, TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	TS:Create(ring, TweenInfo.new(0.32, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Rotation = 0 }):Play()
	if opts.srodek and opts.srodek ~= "" then
		new("ImageLabel", { BackgroundTransparency = 1, Image = opts.srodek, ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(rOtwor * (if candy then 1.3 else 1.5), rOtwor * (if candy then 1.3 else 1.5)), ZIndex = 3 }, ring)
	end

	local pola = opts.pola
	local n = #pola
	local katy = {}
	for i, p in ipairs(pola) do
		katy[i] = p.kat or (90 - (i - 1) * 360 / n)
	end
	-- podziałki: w połowie między sąsiednimi polami (po posortowaniu kątów)
	local sort = table.clone(katy)
	table.sort(sort)
	for i = 1, n do
		local a, b = sort[i], sort[i % n + 1]
		local roznica = (b - a) % 360
		if n == 1 or candy then -- pierścień Candy ma podziałki w grafice
			break
		end
		local kat = math.rad(a + (roznica == 0 and 360 or roznica) / 2)
		if candyWlasny then
			-- biała kreska z granatowym obrysem przez cały pas pierścienia (jak podziałki makiety 04)
			local dl = rPas - rOtwor - 0.012
			local rs = rOtwor + 0.004 + dl / 2
			local d = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(26, 44, 88), AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5 + math.cos(kat) * rs, 0.5 - math.sin(kat) * rs),
				Size = UDim2.new(dl, 0, 0, math.max(6, math.round(R * 0.045))), Rotation = -math.deg(kat), ZIndex = 3 }, ring)
			new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, d)
			local b = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = Color3.new(1, 1, 1), AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -4, 0.42, 0), ZIndex = 4 }, d)
			new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, b)
			continue
		end
		local d = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = L.INK, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5 + math.cos(kat) * R_SRODEK_POLA, 0.5 - math.sin(kat) * R_SRODEK_POLA),
			Size = UDim2.new(R_PAS - R_OTWOR - 0.01, 0, 0, 5), Rotation = -math.deg(kat), ZIndex = 3 }, ring)
		new("Frame", { BorderSizePixel = 0, BackgroundColor3 = Color3.fromRGB(255, 226, 150), BackgroundTransparency = 0.45, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 0, 0, 1), ZIndex = 4 }, d)
	end
	-- pola: poświata, ikona, napis, podpis
	local ui = {}
	local bok = math.clamp(0.36 - n * 0.018, 0.25, 0.32)
	for i, p in ipairs(pola) do
		local kat = math.rad(katy[i])
		local h = new("Frame", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5 + math.cos(kat) * rSrodek, 0.5 - math.sin(kat) * rSrodek),
			Size = if candy then UDim2.fromScale(0.5, 0.2) else UDim2.fromScale(bok, bok), ZIndex = 5 }, ring)
		local hs = new("UIScale", { Scale = 0 }, h)
		TS:Create(hs, TweenInfo.new(0.26, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0, false, 0.08 + i * 0.045), { Scale = 1 }):Play()
		if candy then
			-- makieta 04: ikona z lewej, napis (i żółty podpis pod nim) z prawej, całość wyśrodkowana w polu
			local D = R * 2
			local glow = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.HexGlow or "", ImageColor3 = Color3.fromRGB(255, 255, 255), ImageTransparency = 1,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.1, 2.2), ZIndex = 5 }, h)
			local rzad = new("Frame", { BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 6 }, h)
			new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
				VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, math.round(D * 0.022)), SortOrder = Enum.SortOrder.LayoutOrder }, rzad)
			local bokIkony = math.round(D * 0.17 * (p.skalaIkony or 1))
			new("ImageLabel", { BackgroundTransparency = 1, Image = p.ikona or "", ScaleType = Enum.ScaleType.Fit, LayoutOrder = 1,
				Size = UDim2.fromOffset(bokIkony, bokIkony), ZIndex = 6 }, rzad)
			local wysNapisu, wysPodpisu = math.round(D * 0.082), math.round(D * 0.07)
			local kolumna = new("Frame", { BackgroundTransparency = 1, AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = 2,
				Size = UDim2.fromOffset(0, wysNapisu + (if p.podpis then wysPodpisu else 0)), ZIndex = 6 }, rzad)
			new("UIListLayout", { FillDirection = Enum.FillDirection.Vertical, HorizontalAlignment = Enum.HorizontalAlignment.Left,
				SortOrder = Enum.SortOrder.LayoutOrder }, kolumna)
			label(kolumna, p.napis, { TextScaled = false, TextSize = wysNapisu, AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = 1,
				Size = UDim2.fromOffset(0, wysNapisu), ZIndex = 7 }, math.max(1.5, D * 0.009))
			if p.podpis then
				label(kolumna, p.podpis, { TextScaled = false, TextSize = wysPodpisu, AutomaticSize = Enum.AutomaticSize.X, LayoutOrder = 2,
					Size = UDim2.fromOffset(0, wysPodpisu), TextColor3 = p.kolorPodpisu or Color3.fromRGB(255, 221, 90), ZIndex = 7 }, math.max(1.5, D * 0.008))
			end
			ui[i] = { hs = hs, glow = glow }
			continue
		end
		if candyWlasny then
			-- pole mieści się w pasie pierścienia (playtest #15): ikona w górnych 58%, napis pod nią, oba wyśrodkowane w polu
			local pas = rPas - rOtwor
			h.Size = UDim2.fromScale(math.min(bok, pas * 1.25), pas * 0.92)
			local glow = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.HexGlow or "", ImageColor3 = Color3.new(1, 1, 1), ImageTransparency = 1,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.5, 1.5), ZIndex = 5 }, h)
			local si = p.skalaIkony or 1
			new("ImageLabel", { BackgroundTransparency = 1, Image = p.ikona or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5 + (p.dx or 0), 0.34), Size = UDim2.fromScale(0.95 * si, 0.66 * si), ZIndex = 6 }, h)
			label(h, p.napis, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.69), Size = UDim2.fromScale(1.05, 0.25), ZIndex = 7 }, math.max(2, R * 0.016))
			ui[i] = { hs = hs, glow = glow }
			continue
		end
		local glow = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.HexGlow or "",
			ImageColor3 = if candyWlasny then Color3.new(1, 1, 1) else Color3.fromRGB(255, 226, 120), ImageTransparency = 1,
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1.7, 1.7), ZIndex = 5 }, h)
		-- skalaIkony: wysokie ikony (np. różdżka) rysujemy mniejsze, żeby nie wchodziły na napis ani na otwór pierścienia
		local si = p.skalaIkony or 1
		new("ImageLabel", { BackgroundTransparency = 1, Image = p.ikona or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, (p.podpis and -0.08 or 0) + 0.31), Size = UDim2.fromScale(0.72 * si, 0.62 * si), ZIndex = 6 }, h)
		label(h, p.napis, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, p.podpis and 0.54 or 0.64), Size = UDim2.fromScale(1.25, 0.26), ZIndex = 7 }, 2.5)
		if p.podpis then
			label(h, p.podpis, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.8), Size = UDim2.fromScale(1.25, 0.22),
				TextColor3 = p.kolorPodpisu or Color3.fromRGB(255, 200, 110), ZIndex = 7 }, 2)
		end
		ui[i] = { hs = hs, glow = glow }
	end

	-- które pole jest pod punktem ekranu (nil = poza pasem pierścienia)
	local function poleW(punkt: Vector2): number?
		local v = punkt - srodek
		local d = v.Magnitude / (R * 2)
		if d < rOtwor * 0.9 or d > 0.52 then
			return nil
		end
		local kat = math.deg(math.atan2(-v.Y, v.X))
		local best, bestD = nil, 1e9
		for i, a in ipairs(katy) do
			local r = math.abs((kat - a + 180) % 360 - 180)
			if r < bestD then
				best, bestD = i, r
			end
		end
		return best
	end
	local function punkt(input: InputObject?): Vector2
		if input and input.UserInputType == Enum.UserInputType.Touch then
			return Vector2.new(input.Position.X, input.Position.Y) + GuiService:GetGuiInset()
		end
		return UIS:GetMouseLocation()
	end

	local o = { root = root, sc = sc, conns = {} }
	local podswietlone: number? = nil
	table.insert(o.conns, RunService.RenderStepped:Connect(function()
		if not UIS.MouseEnabled then
			return
		end
		local i = poleW(UIS:GetMouseLocation())
		if i ~= podswietlone then
			if podswietlone and ui[podswietlone] then
				TS:Create(ui[podswietlone].hs, L.QUICK, { Scale = 1 }):Play()
				TS:Create(ui[podswietlone].glow, L.QUICK, { ImageTransparency = 1 }):Play()
			end
			podswietlone = i
			if i then
				TS:Create(ui[i].hs, L.QUICK, { Scale = 1.16 }):Play()
				TS:Create(ui[i].glow, L.QUICK, { ImageTransparency = if candy then 0.6 else 0.45 }):Play()
				L.sound("tick", 0.2, 1.3)
			end
		end
	end))
	root.Activated:Connect(function(input)
		if otwarte ~= o then
			return
		end
		local i = poleW(punkt(input))
		M.zamknij()
		if i and pola[i].onClick then
			L.sound("tick", 0.4, 1)
			pola[i].onClick(srodek)
		end
	end)
	otwarte = o
	L.sound("tick", 0.35, 0.8)
	return srodek
end

return M
