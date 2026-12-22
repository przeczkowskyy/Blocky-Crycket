--[[
	MapaDrzewka — tło mapy drzewka umiejętności ze ścieżkami klas (Karol 22.12.2026: „większe granice pomiędzy heksami,
	strzałki, linie, możliwości do wyboru, ścieżki, którymi możesz podążyć… nie musisz zakrywać heksów”).
	Rysuje pod heksami SkillTreeClient: tabliczki stref (START, ścieżki klasy, FIGHT, LOOT, EGGS…), linie z grotami między
	heksami, znak „PICK A PATH” przy rozwidleniu i napis NEEDS 5/5; do tego drobiazgi na heksie (podpis,
	plakietka poziomu, kłódka) i okienko otwarcia ścieżki. Gracz z obiema ścieżkami widzi na tabliczkach, która jest
	aktywna (IN USE), a na drugiej guzik USE THIS PATH (Karol 22.12 wieczorem: ścieżkę można zmieniać).

	Położenia, strefy i ścieżki: ReplicatedStorage.Shared.SkillTreeData (zones, ownedPaths, activePath). Miary w jednostkach
	mapy (kafel = 150).

	local M = require(script.Parent.MapaDrzewka)
	local granice = M.tlo(warstwa, ctx)      -- ctx: { data, kit, tab, klasa, levels, aktywna, HW, HH, R, FACE_CY, FACE_H, tel,
	                                         --        stac(node), uzyj(idSciezki) }
	M.podpis(g, node, ctx) · M.plakietka(g, poziom, maks, ctx) · M.klodka(g, ctx) · M.korona(g, ctx)
	M.wybor(rodzic, opcje) -> zamknij()      -- okienko „BECOME A …?”
]]
local TS = game:GetService("TweenService")
local TextService = game:GetService("TextService")
local RS = game:GetService("ReplicatedStorage")

local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any

local M = {}

-- Karol 22.12.2026: „stuknięcie” przycisku. Po przesuwaniu mapy palcem silnik potrafi nie wysłać Activated, choć
-- MouseButton1Down i MouseButton1Up przychodzą (próba dotyku na Galaxy A06), więc na telefonie liczy się też puszczenie
-- palca na tym samym przycisku; Activated zostaje dla myszy i pada. Jedno stuknięcie = jedno wywołanie.
function M.stukniecie(b: GuiButton, f: () -> ())
	local wcisniety, ostatnio = false, 0
	local function wywolaj()
		if os.clock() - ostatnio > 0.3 then
			ostatnio = os.clock()
			f()
		end
	end
	b.MouseButton1Down:Connect(function()
		wcisniety = true
	end)
	b.MouseButton1Up:Connect(function()
		if wcisniety then
			wcisniety = false
			wywolaj()
		end
	end)
	b.MouseLeave:Connect(function()
		wcisniety = false
	end)
	b.Activated:Connect(wywolaj)
end


local INK = Color3.fromRGB(20, 14, 18)
local GRANAT = Color3.fromRGB(38, 58, 100)
local BIALY = Color3.new(1, 1, 1)
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local FONT_MALY = Font.new("rbxasset://fonts/families/FredokaOne.json")
local ZOLTY = Color3.fromRGB(255, 206, 58)

-- kolor tabliczki: jasne tło, ciemna ramka i wstążka z tytułem (według kafla gałęzi albo ścieżki)
local KOLOR = {
	Czerwony = { Color3.fromRGB(255, 222, 214), Color3.fromRGB(206, 62, 48) },
	Niebieski = { Color3.fromRGB(214, 234, 255), Color3.fromRGB(36, 112, 208) },
	Fioletowy = { Color3.fromRGB(238, 222, 255), Color3.fromRGB(138, 70, 208) },
	Zielony = { Color3.fromRGB(220, 244, 212), Color3.fromRGB(46, 146, 62) },
	Zloty = { Color3.fromRGB(255, 240, 200), Color3.fromRGB(214, 134, 14) },
	Szary = { Color3.fromRGB(214, 220, 230), Color3.fromRGB(112, 122, 138) },
}
M.KOLOR = KOLOR
-- linie: otwarta droga żółta, do zdobycia jasna
local LINIA = { otwarta = ZOLTY, dalej = Color3.fromRGB(196, 208, 228) }
local GRUBA, OBRYS = 13, 3.5 -- grubość linii i jej ciemny brzeg
-- margines tabliczki od środków skrajnych heksów (szerokość × HW/2 + …)
local BOK, GORA, DOL = 34, 24, 36
-- emblematy klas z ekranu wyboru klasy
local EMBLEMAT = { Warrior = "rbxassetid://139564319618339", Scout = "rbxassetid://109498362598428", Mage = "rbxassetid://140297043932905" }

local function new(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in pairs(props) do
		(o :: any)[k] = v
	end
	o.Parent = parent
	return o
end

local function napis(parent: Instance, s: string, props: { [string]: any }, obrys: number?, maly: boolean?): TextLabel
	local t = new("TextLabel", { BackgroundTransparency = 1, FontFace = if maly then FONT_MALY else FONT, Text = s, TextColor3 = BIALY,
		TextXAlignment = Enum.TextXAlignment.Center, TextYAlignment = Enum.TextYAlignment.Center, Active = false }, nil)
	for k, v in pairs(props) do
		(t :: any)[k] = v
	end
	if obrys and obrys > 0 then
		new("UIStroke", { Color = INK, Thickness = obrys, LineJoinMode = Enum.LineJoinMode.Round }, t)
	end
	t.Parent = parent
	return t
end

local function szer(s: string, px: number, maly: boolean?): number
	return TextService:GetTextSize(s, px, if maly then Enum.Font.FredokaOne else Enum.Font.LuckiestGuy, Vector2.new(4000, 200)).X
end

-- prostokąt o zaokrąglonych rogach z ramką
local function plyta(parent: Instance, x: number, y: number, w: number, h: number, rog: number, tlo: Color3, ramka: Color3?, gruba: number?, z: number): any
	local f = new("Frame", { Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), BackgroundColor3 = tlo, BorderSizePixel = 0, ZIndex = z }, nil)
	new("UICorner", { CornerRadius = UDim.new(0, rog) }, f)
	if ramka then
		new("UIStroke", { Color = ramka, Thickness = gruba or 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f)
	end
	f.Parent = parent
	return f
end

------------------------------------------------------------ tabliczki stref
-- obie = gracz otworzył obie ścieżki klasy, więc tabliczka ścieżki mówi, czy jej stałe premie teraz działają
local function tabliczka(warstwa: Instance, ctx: any, s: any, obie: boolean)
	local HW, HH, R, FCY, tel = ctx.HW, ctx.HH, ctx.R, ctx.FACE_CY, ctx.tel
	local kol = KOLOR[s.tile] or KOLOR.Niebieski
	local czeka = obie and s.path ~= nil and s.path ~= ctx.aktywna and ctx.aktywna ~= ctx.data.BOTH
	local bok, gora, dol = HW / 2 + BOK, HH * FCY + GORA + s.gora, HH * (1 - FCY) + DOL
	local x0, y0 = s.x0 * R - bok, s.y0 * R - gora
	local w, h = s.x1 * R + bok - x0, s.y1 * R + dol - y0
	local cien = plyta(warstwa, x0, y0 + 8, w, h, 34, Color3.fromRGB(20, 40, 90), nil, nil, 1)
	cien.BackgroundTransparency = 0.78
	local p = plyta(warstwa, x0, y0, w, h, 34, kol[1], kol[2], 5, 2)
	p.Name = "Strefa" .. s.id
	p.BackgroundTransparency = 0.06
	if s.id == "Basics" and EMBLEMAT[ctx.klasa] then
		-- wolny narożnik strefy START: godło i nazwa klasy gracza
		local ex, ey = s.x0 * R - x0, -1.12 * 2.55 * R - y0
		new("ImageLabel", { Name = "Emblemat", BackgroundTransparency = 1, Image = EMBLEMAT[ctx.klasa], ScaleType = Enum.ScaleType.Fit,
			AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(ex, ey - 14), Size = UDim2.fromOffset(136, 136), ZIndex = 2 }, p)
		napis(p, string.upper(ctx.klasa), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(ex, ey + 66),
			Size = UDim2.fromOffset(190, 32), TextSize = 28, ZIndex = 3 }, 2.6)
	end
	if not s.title or s.title == "" then
		return x0, y0, x0 + w, y0 + h
	end
	local tw = szer(s.title, 30)
	local wst = plyta(p, 18, 12, tw + 34, 40, 20, kol[2], INK, 3, 3)
	wst.Name = "Tytul"
	napis(wst, s.title, { Size = UDim2.fromScale(1, 1), Position = UDim2.fromOffset(0, 1), TextSize = 30, ZIndex = 4 }, 2.2)
	if s.sub then
		local px = if tel then 24 else 20
		local a, b = string.match(s.sub, "^(.-,)%s*(.+)$")
		local linie = if czeka then { "BONUSES PAUSED,", "SKILLS STILL WORK" } else { a or s.sub, b }
		for i, t in ipairs(linie) do
			napis(p, t, { Name = "Opis" .. i, Position = UDim2.fromOffset(26, 56 + (i - 1) * (px + 2)), Size = UDim2.fromOffset(260, px + 4), TextSize = px,
				TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = kol[2], ZIndex = 3 }, nil, true)
		end
	end
	if obie and s.path then
		-- wolne miejsce pod heksem startowym ścieżki
		local gw, gh = if tel then 236 else 214, if tel then 58 else 48
		local px = if tel then 28 else 25
		if czeka then
			local b = Male.pigulka(p, "Zielona", { Name = "Uzyj" .. s.path, Position = UDim2.fromOffset(18, h - gh - 14), Size = UDim2.fromOffset(gw, gh), ZIndex = 4 }, "ImageButton")
			napis(b, "USE THIS PATH", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(1, 1), TextSize = px, ZIndex = 6 }, 2.6)
			M.stukniecie(b, function()
				ctx.uzyj(s.path)
			end)
		else
			local ch = plyta(p, 22, h - gh - 10, gw - 70, gh - 8, (gh - 8) / 2, ZOLTY, INK, 3.5, 4)
			ch.Name = "Aktywna"
			napis(ch, "IN USE", { Size = UDim2.fromScale(1, 1), Position = UDim2.fromOffset(0, 1), TextSize = px, TextColor3 = GRANAT, ZIndex = 5 })
		end
	end
	return x0, y0, x0 + w, y0 + h
end

------------------------------------------------------------ linie z grotami
local function odcinek(warstwa: Instance, a: Vector2, b: Vector2, gruba: number, kolor: Color3, z: number)
	local x0, y0 = math.min(a.X, b.X) - gruba / 2, math.min(a.Y, b.Y) - gruba / 2
	local f = new("Frame", { BorderSizePixel = 0, BackgroundColor3 = kolor, Position = UDim2.fromOffset(x0, y0),
		Size = UDim2.fromOffset(math.abs(a.X - b.X) + gruba, math.abs(a.Y - b.Y) + gruba), ZIndex = z }, nil)
	new("UICorner", { CornerRadius = UDim.new(0, gruba / 2) }, f)
	f.Parent = warstwa
end

-- droga od heksa `a` do `b`: poziomo, w pionie po pniu i znów poziomo; prosto w górę / w dół w tej samej kolumnie
local function droga(ctx: any, a: any, b: any): ({ Vector2 }, Vector2, number)
	local HW, HH, R, FCY = ctx.HW, ctx.HH, ctx.R, ctx.FACE_CY
	local ax, ay, bx, by = a.x * R, a.y * R, b.x * R, b.y * R
	local pol = ctx.FACE_H / 2
	if math.abs(ax - bx) < 1 then
		local podpis = HH * (1 - FCY) + (if ctx.tel then 36 else 30) -- pod podpisem heksa: strzałka nie wchodzi na napis
		if by > ay then
			return { Vector2.new(ax, ay + podpis), Vector2.new(bx, by - pol - 24) }, Vector2.new(bx, by - pol - 18), 1
		end
		return { Vector2.new(ax, ay - pol + 4), Vector2.new(bx, by + podpis + 22) }, Vector2.new(bx, by + podpis + 14), 3
	end
	local s = if bx > ax then 1 else -1
	local k0, k1 = ax + s * HW / 2, bx - s * HW / 2
	local pkt = { Vector2.new(k0 - s * 6, ay) }
	if math.abs(ay - by) > 1 then
		local mx = k0 + s * 52
		if ctx.tab == "Class" and b.fork then
			mx = (k0 + bx - HW / 2) / 2 -- środek szpary między tabliczką START a tabliczkami ścieżek
		elseif ctx.tab == "Player" then -- pień w szparze między HERO a tabliczką, dalej w połowie odstępu
			mx = if a.depth == 0 then k0 + s * 32 else (k0 + k1) / 2 - s * 8
		end
		table.insert(pkt, Vector2.new(mx, ay))
		table.insert(pkt, Vector2.new(mx, by))
	end
	table.insert(pkt, Vector2.new(k1 - s * 22, by))
	return pkt, Vector2.new(k1 - s * 17, by), if s > 0 then 0 else 2
end

-- grot linii; ruch = gracza stać na heks, do którego prowadzi, więc grot delikatnie się porusza
local function grotLinii(warstwa: Instance, ctx: any, g: Vector2, strona: number, kolor: Color3, z: number, ruch: boolean)
	local grot = new("ImageLabel", { Name = "Grot", BackgroundTransparency = 1, Image = ctx.kit.Groty or "", ImageColor3 = kolor,
		ImageRectOffset = Vector2.new(128 * strona, 0), ImageRectSize = Vector2.new(128, 128), AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(g.X, g.Y), Size = UDim2.fromOffset(48, 48), ZIndex = z }, warstwa)
	if ruch then
		local d = ({ [0] = Vector2.new(-9, 0), [1] = Vector2.new(0, -9), [2] = Vector2.new(9, 0), [3] = Vector2.new(0, 9) })[strona]
		TS:Create(grot, TweenInfo.new(0.55, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
			{ Position = UDim2.fromOffset(g.X + d.X, g.Y + d.Y) }):Play()
	end
end

-- TWO PATHS (D-325): klamra z prawych brzegów obu tabliczek ścieżek schodzi się w jednym heksie; ramię otwartej ścieżki żółte
local function klamra(warstwa: Instance, ctx: any, b: any, brzegi: { any })
	local moje = ctx.data.ownedPaths(ctx.levels, ctx.klasa)
	local bx, by = b.x * ctx.R, b.y * ctx.R
	local koniec = bx - ctx.HW / 2 - 22
	for _, t in ipairs(brzegi) do
		local otw = table.find(moje, t.path) ~= nil
		local kolor = if otw then LINIA.otwarta else LINIA.dalej
		local rodzaj = if otw then 3 else 2
		local mx = (t.x + bx - ctx.HW / 2) / 2 - 6
		local pkt = { Vector2.new(t.x + 9, t.y), Vector2.new(mx, t.y), Vector2.new(mx, by), Vector2.new(koniec, by) }
		for i = 1, #pkt - 1 do
			odcinek(warstwa, pkt[i], pkt[i + 1], GRUBA + 2 * OBRYS, INK, 2 + 2 * rodzaj)
			odcinek(warstwa, pkt[i], pkt[i + 1], GRUBA, kolor, 3 + 2 * rodzaj)
		end
	end
	local obie = #moje > 1
	grotLinii(warstwa, ctx, Vector2.new(koniec + 5, by), 0, if obie then LINIA.otwarta else LINIA.dalej, if obie then 13 else 12,
		obie and (ctx.levels[b.id] or 0) == 0 and ctx.stac ~= nil and ctx.stac(b))
end

-- opcje.stac(node) = gracza stać na ten heks teraz: jego grot delikatnie się porusza
local function linie(warstwa: Instance, ctx: any, wezly: { any }, poId: { [string]: any }, brzegi: { any })
	for _, b in ipairs(wezly) do
		local a = b.parent and poId[b.parent]
		if b.both then
			klamra(warstwa, ctx, b, brzegi)
		elseif a then
			local mam = ctx.levels[a.id] or 0
			local otw = mam >= (if b.full then a.max else 1)
			local rodzaj = if otw then 3 else 2 -- żółte na wierzchu (wspólny pień rozwidlenia zostaje żółty)
			local kolor = if otw then LINIA.otwarta else LINIA.dalej
			local pkt, g, strona = droga(ctx, a, b)
			for i = 1, #pkt - 1 do
				odcinek(warstwa, pkt[i], pkt[i + 1], GRUBA + 2 * OBRYS, INK, 2 + 2 * rodzaj)
				odcinek(warstwa, pkt[i], pkt[i + 1], GRUBA, kolor, 3 + 2 * rodzaj)
			end
			grotLinii(warstwa, ctx, g, strona, kolor, 10 + rodzaj, otw and (ctx.levels[b.id] or 0) == 0 and ctx.stac ~= nil and ctx.stac(b))
			if b.full then -- moc końcowa: dopiero po całym mistrzostwie
				local x = (pkt[1].X + pkt[#pkt].X) / 2 - 8
				local pelne = mam >= a.max
				local ch = plyta(warstwa, x - 70, pkt[1].Y - 20, 140, 40, 20, if pelne then ZOLTY else BIALY, INK, 3.5, 14)
				ch.Name = "Potrzeba"
				napis(ch, string.format("NEEDS %d/%d", a.max, a.max), { Size = UDim2.fromScale(1, 1), Position = UDim2.fromOffset(0, 1),
					TextSize = if ctx.tel then 23 else 21, TextColor3 = GRANAT, ZIndex = 15 })
			end
		end
	end
end

-- znak przy rozwidleniu ścieżek (dopóki gracz nie otworzył żadnej)
local function znak(warstwa: Instance, ctx: any, wezly: { any }, poId: { [string]: any })
	if ctx.tab ~= "Class" or ctx.aktywna then
		return
	end
	for _, b in ipairs(wezly) do
		local a = b.fork and b.parent and poId[b.parent]
		if a then
			local k0 = a.x * ctx.R + ctx.HW / 2
			local x, y = (k0 + b.x * ctx.R - ctx.HW / 2) / 2, a.y * ctx.R
			-- telefon: większa tabliczka i napisy (były 7 i 10 px), rośnie w prawo, żeby nie wejść na heks umiejętności
			local sz, wys = if ctx.tel then 184 else 138, if ctx.tel then 108 else 92
			local z = plyta(warstwa, x - 69, y - wys / 2, sz, wys, 22, ZOLTY, INK, 5, 16)
			z.Name = "Znak"
			napis(z, "PICK A PATH", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.35), Size = UDim2.new(1, -6, 0, 34), TextSize = if ctx.tel then 28 else 22,
				ZIndex = 17 }, 2.6)
			napis(z, "GET BOTH LATER", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.685), Size = UDim2.new(1, -6, 0, 28), TextSize = if ctx.tel then 23 else 16,
				TextColor3 = GRANAT, ZIndex = 17 }, nil, true)
			return
		end
	end
end

-- cały spód mapy; zwraca granice w jednostkach mapy { minX, maxX, minY, maxY } (tabliczki i skrajne heksy)
function M.tlo(warstwa: Instance, ctx: any): any
	local Data = ctx.data
	local g = { minX = math.huge, maxX = -math.huge, minY = math.huge, maxY = -math.huge }
	local function rozszerz(x0: number, y0: number, x1: number, y1: number)
		g.minX, g.minY = math.min(g.minX, x0), math.min(g.minY, y0)
		g.maxX, g.maxY = math.max(g.maxX, x1), math.max(g.maxY, y1)
	end
	local obie = #Data.ownedPaths(ctx.levels, ctx.klasa) > 1
	local brzegi = {} -- prawe brzegi tabliczek ścieżek (klamra do TWO PATHS)
	for _, s in ipairs(Data.zones(ctx.tab, ctx.klasa)) do
		local x0, y0, x1, y1 = tabliczka(warstwa, ctx, s, obie)
		rozszerz(x0, y0, x1, y1)
		if s.path then
			table.insert(brzegi, { path = s.path, x = x1, y = (y0 + y1) / 2 })
		end
	end
	local wezly, poId = {}, {}
	for _, id in ipairs(Data.Order[ctx.tab] or {}) do
		local n = Data.Nodes[id]
		if not n.hidden and Data.forClass(n, ctx.klasa) then
			local w = Data.forPlayer(n, ctx.klasa)
			table.insert(wezly, w)
			poId[id] = w
			local x, y = n.x * ctx.R, n.y * ctx.R
			rozszerz(x - ctx.HW / 2, y - ctx.HH / 2, x + ctx.HW / 2, y + ctx.HH / 2)
		end
	end
	linie(warstwa, ctx, wezly, poId, brzegi)
	znak(warstwa, ctx, wezly, poId)
	return g
end

------------------------------------------------------------ drobiazgi na heksie (dzieci ramki heksa HW × HH)
-- podpis pod heksem: co daje (zawsze widać, bez otwierania karty)
function M.podpis(g: Instance, node: any, ctx: any)
	if not node.cap then
		return
	end
	local kol = KOLOR[node.tile or "Zloty"] or KOLOR.Niebieski
	local px = if ctx.tel then 22 else 18
	local maks = ctx.HW * 1.3
	napis(g, node.cap, { Name = "Podpis", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(ctx.HW / 2, ctx.HH + 3),
		Size = UDim2.fromOffset(maks, if ctx.tel then 48 else 24), TextSize = if ctx.tel then px else math.min(px, math.floor(px * maks / math.max(1, szer(node.cap, px, true)))),
		TextWrapped = ctx.tel == true, LineHeight = 0.9, TextYAlignment = Enum.TextYAlignment.Top,
		TextColor3 = kol[2]:Lerp(Color3.new(0, 0, 0), 0.28), ZIndex = 6 }, nil, true)
end

-- „2/5” w prawym górnym rogu
function M.plakietka(g: Instance, l: number, maks: number, ctx: any): TextLabel
	local w, h, px = if ctx.tel then 62 else 50, if ctx.tel then 32 else 26, if ctx.tel then 22 else 17
	local p = plyta(g, ctx.HW * 0.835 - w / 2, ctx.HH * 0.055 - h / 2, w, h, h / 2, if l > 0 then GRANAT else Color3.fromRGB(120, 136, 166), INK, 2.6, 7)
	p.Name = "Poziom"
	return napis(p, l .. "/" .. maks, { Size = UDim2.fromScale(1, 1), Position = UDim2.fromOffset(0, 1), TextSize = px,
		TextColor3 = if l > 0 then Color3.fromRGB(255, 226, 96) else Color3.fromRGB(235, 240, 250), ZIndex = 8 })
end

function M.klodka(g: Instance, ctx: any)
	local b = if ctx.tel then 42 else 36
	new("ImageLabel", { Name = "Klodka", BackgroundTransparency = 1, Image = Kit.Ikona.Klodka, ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(ctx.HW * 0.15, ctx.HH * 0.08), Size = UDim2.fromOffset(b, b), ZIndex = 7 }, g)
end

-- korona nad super-umiejętnością (D-325: raz na walkę)
function M.korona(g: Instance, ctx: any)
	local b = if ctx.tel then 62 else 54
	new("ImageLabel", { Name = "Korona", BackgroundTransparency = 1, Image = ctx.ikony.HexUltimate or "", ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(ctx.HW * 0.5, ctx.HH * 0.005), Size = UDim2.fromOffset(b, b), ZIndex = 7 }, g)
end

------------------------------------------------------------ okienko otwarcia ścieżki
-- opcje: { sciezka, druga (wpisy PATHS), drugaMoja = druga ścieżka już otwarta, ikona, skille = { nazwy }, cena, stac, tel,
--   tak = fn, nie = fn? }
function M.wybor(rodzic: Instance, opcje: any): () -> ()
	local s, druga = opcje.sciezka, opcje.druga
	local kol = KOLOR[s.tile] or KOLOR.Niebieski
	local zas = new("TextButton", { Name = "WyborSciezki", Text = "", AutoButtonColor = false, BackgroundColor3 = Color3.fromRGB(10, 16, 40),
		BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 1200, 1, 900), ZIndex = 40 }, nil)
	zas:SetAttribute("BezDzwieku", true)
	local W, H = 820, 520
	local pan = new("Frame", { Name = "Okienko", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(W, H),
		BackgroundColor3 = BIALY, BorderSizePixel = 0, ZIndex = 41 }, zas)
	new("UICorner", { CornerRadius = UDim.new(0, 44) }, pan)
	new("UIStroke", { Color = INK, Thickness = 6, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, pan)
	local sc = new("UIScale", { Scale = 0.6 }, pan)
	plyta(pan, 14, 14, W - 28, H - 28, 32, kol[1], kol[2], 5, 41)
	local skala = if opcje.tel then 1.7 else 1
	napis(pan, if opcje.drugaMoja then "ADD THE " .. s.name .. " PATH?" else "BECOME " .. (if string.find(s.name, "^[AEIOU]") then "AN " else "A ") .. s.name .. "?", { AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(W / 2, 66), Size = UDim2.fromOffset(W - 80, 60), TextSize = 52, ZIndex = 43 }, 4)
	new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, Image = opcje.ikona or "", ScaleType = Enum.ScaleType.Fit,
		Position = UDim2.fromOffset(52, 118), Size = UDim2.fromOffset(230, 230), ZIndex = 43 }, pan)
	local y = 116
	local function wiersz(t: string, px: number, kolor: Color3, odstep: number)
		local l = napis(pan, t, { Position = UDim2.fromOffset(316, y), Size = UDim2.fromOffset(W - 316 - 40, px + 8), TextSize = px, TextXAlignment = Enum.TextXAlignment.Left,
			TextColor3 = kolor, ZIndex = 43 }, nil, true)
		local sz = szer(t, px, true)
		if sz > W - 356 then
			l.TextSize = math.floor(px * (W - 356) / sz)
		end
		y += px + odstep
	end
	wiersz(s.sub, 29, kol[2], 16)
	local ile = #(opcje.skille or {})
	for _, u in ipairs(opcje.skille or {}) do -- cztery umiejętności i super (D-325) mieszczą się nad guzikami
		wiersz("+  " .. u, if ile > 4 then 25 else 28, GRANAT, if ile > 4 then 9 else 12)
	end
	y += 8
	wiersz(if opcje.drugaMoja then "Mix skills from both. Switch paths any time, free!" else druga.name .. " stays here for later.", 26, kol[2], 10)
	local koniec = false
	local function zamknij()
		if koniec then
			return
		end
		koniec = true
		TS:Create(zas, TweenInfo.new(0.14), { BackgroundTransparency = 1 }):Play()
		local t = TS:Create(sc, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = skala * 0.7 })
		t.Completed:Connect(function()
			zas:Destroy()
		end)
		t:Play()
	end
	local function guzik(nazwa: string, kolor: string, x: number, tekst: string, dx: number): any
		local b = Male.pigulka(pan, kolor, { Name = nazwa, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(x, H - 74), Size = UDim2.fromOffset(330, 92),
			ZIndex = 43 }, "ImageButton")
		napis(b, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, dx, 0.47, 0), Size = UDim2.new(1, 0, 1, 0), TextSize = 44, ZIndex = 45 }, 4)
		return b
	end
	M.stukniecie(guzik("Nie", "Niebieska", 220, "NOT YET", 0), function()
		zamknij()
		if opcje.nie then
			opcje.nie()
		end
	end)
	local tak = guzik("Tak", if opcje.stac then "Zielona" else "Szara", W - 220, "UNLOCK", -46)
	new("ImageLabel", { BackgroundTransparency = 1, Image = opcje.diament or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(0.5, 70, 0.47, 0), Size = UDim2.fromOffset(42, 38), ZIndex = 45 }, tak)
	napis(tak, tostring(opcje.cena), { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0.5, 94, 0.47, 0), Size = UDim2.fromOffset(70, 50), TextSize = 40,
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = if opcje.stac then BIALY else Color3.fromRGB(255, 120, 110), ZIndex = 45 }, 4)
	M.stukniecie(tak, function()
		if koniec then
			return
		end
		if not opcje.stac then
			TS:Create(tak, TweenInfo.new(0.05, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 3, true), { Rotation = 4 }):Play()
			return
		end
		zamknij()
		opcje.tak()
	end)
	zas.Parent = rodzic
	TS:Create(zas, TweenInfo.new(0.16), { BackgroundTransparency = 0.42 }):Play()
	TS:Create(sc, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = skala }):Play()
	return zamknij
end

return M
