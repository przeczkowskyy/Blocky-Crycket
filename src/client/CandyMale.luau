--!strict
--[[
	CandyMale — pigułki i guziki Candy Sky do małych elementów (podpowiedzi E, mistrz gier, etykiety teleportu;
	makiety 27, 26, 12). Części: Shared.CandyKit.Male (tools/male_candy_czesci.py + pigułki zestawu wspólnego).

	Pigułka i dymek są składane z kawałków ImageRect (nie ScaleType.Slice — ten ucinał dół), a skala końców idzie
	za wysokością na ekranie (AbsoluteSize), więc zaokrąglone końce zostają okrągłe przy każdym rozmiarze.
	Kolor pigułki zmieniaj przez M.ustawKolor(o, "Zielona"), nie przez o.Image.

	local M = require(CandyMale)
	M.pigulka(parent, "Zolta", { Size = ..., Position = ... }, "ImageButton")   -- kolory: Kit.Male.Pigulka
	M.obraz(parent, "Kostka", { Size = ... })                                     -- pojedyncza część w proporcji
	M.napis(parent, "ROLL", { Size = ... }, px, obrys)                            -- = CandyRama.napis
]]
local RS = game:GetService("ReplicatedStorage")

local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any

local M = {}
M.Kit = Kit.Male
M.INK = Rama.INK
M.LG = Rama.LG
M.napis = Rama.napis
M.tresc = Rama.tresc
M.sprezyna = Rama.sprezyna

--[[ Kawałki zamiast ScaleType.Slice: Roblox przy małej wysokości (SliceScale < ok. 0,5) ucinał dół pigułek
	(10.12.2026, mistrz gier i podpowiedzi E wyglądały na ścięte). Obraz jest dzielony na 3 × 3 prostokąty
	ImageRect (puste pomijane), końce idą za wysokością elementu na ekranie — tak samo jak w podglądzie
	tools/male_candy_podglad.py. Układ w ułamkach rodzica, więc UIScale go nie psuje. Element-gospodarz ma
	Image = "", a ImageColor3 i ImageTransparency gospodarza przechodzą na kawałki. ]]
type Plastry = { o: GuiObject, tlo: Frame, cz: any, l: number, t: number, p: number, b: number, kawalki: { ImageLabel }, podklad: Frame? }
local plastry: { [Instance]: Plastry } = setmetatable({}, { __mode = "k" }) :: any

-- Karol 26.12.2026 (zadanie: przycisk DEMIGOD źle wycięty): grafiki pigułek Granatowa i Szara mają przy obrysie i połysku
-- drobne przezroczyste dziurki, przez które prześwitywało tło spod przycisku. Pod kawałkami leży więc jednolity kolor
-- pigułki, z brzegiem schowanym pod jej ciemnym obrysem.
local PODKLADY: { [string]: Color3 } = {
	[Kit.Male.Pigulka.Granatowa[1]] = Color3.fromRGB(40, 47, 91),
	[Kit.Male.Pigulka.Szara[1]] = Color3.fromRGB(193, 199, 211),
}
local function ulozPodklad(s: Plastry, W: number, H: number)
	local kolor = PODKLADY[s.cz[1]]
	local f = s.podklad
	if kolor and not f then
		local n = Instance.new("Frame")
		n.Name = "Podklad"
		n.BorderSizePixel, n.Active = 0, false
		n.AnchorPoint, n.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
		local rog = Instance.new("UICorner")
		rog.CornerRadius = UDim.new(0.5, 0)
		rog.Parent = n
		n.Parent = s.tlo
		s.podklad, f = n, n
	end
	if not f then
		return
	end
	f.Visible = kolor ~= nil
	if kolor then
		local m = (s.o :: any).ImageColor3 :: Color3
		f.Size = UDim2.fromScale(1 - 0.09 * H / W, 0.91)
		f.BackgroundColor3 = Color3.new(kolor.R * m.R, kolor.G * m.G, kolor.B * m.B)
		f.BackgroundTransparency, f.ZIndex = (s.o :: any).ImageTransparency, s.o.ZIndex - 1
	end
end

local function uloz(s: Plastry)
	local W, H = s.o.AbsoluteSize.X, s.o.AbsoluteSize.Y
	if W <= 0 or H <= 0 then
		return
	end
	ulozPodklad(s, W, H)
	local w, h = s.cz[2], s.cz[3]
	local k = H / h
	local fl, fp = math.min(s.l * k / W, 0.5), math.min(s.p * k / W, 0.5)
	local ft, fb = s.t / h, s.b / h
	-- agent Pawła, 14.12 (playtest #4: pionowy pasek przez środek ×1 / ×2 / ×4): przy krótkiej pigułce cały środek
	-- obrazka (ok. 400 px z połyskiem) był ściskany do kilku pikseli i rysował pas. Gdy na środek jest mniej miejsca
	-- niż w obrazku, bierzemy z niego tylko wąski kawałek ze środka w tej samej skali co końce (bez ściskania).
	local s0, s1 = s.l, w - s.p
	local miejsce = W * (1 - fl - fp) / k
	if miejsce < s1 - s0 then
		local sr = (s0 + s1) / 2
		local pol = math.max(1, miejsce) / 2
		s0, s1 = math.floor(sr - pol), math.ceil(sr + pol)
	end
	local kol = { { 0, s.l, 0, fl }, { s0, s1, fl, 1 - fp }, { w - s.p, w, 1 - fp, 1 } }
	local wie = { { 0, s.t, 0, ft }, { s.t, h - s.b, ft, 1 - fb }, { h - s.b, h, 1 - fb, 1 } }
	local i = 0
	for rz, r in ipairs(wie) do
		for kz, c in ipairs(kol) do
			if r[2] > r[1] and c[2] > c[1] then
				i += 1
				local im = s.kawalki[i]
				if not im then
					im = Instance.new("ImageLabel")
					im.Name = "Kawalek"
					im.BackgroundTransparency, im.BorderSizePixel, im.ScaleType = 1, 0, Enum.ScaleType.Stretch
					im.Active = false
					im.Parent = s.tlo
					s.kawalki[i] = im
				end
				im.Image = s.cz[1]
				im.ImageRectOffset = Vector2.new(c[1], r[1])
				im.ImageRectSize = Vector2.new(c[2] - c[1], r[2] - r[1])
				im.ImageColor3, im.ImageTransparency, im.ZIndex = (s.o :: any).ImageColor3, (s.o :: any).ImageTransparency, s.o.ZIndex
				-- 1 px zakładki na styku z następnym kawałkiem, żeby nie było szczelin
				local zx = if kz < 3 and c[4] < 1 then 1 else 0
				local zy = if rz < 3 and r[4] < 1 then 1 else 0
				im.Position = UDim2.fromScale(c[3], r[3])
				im.Size = UDim2.new(c[4] - c[3], zx, r[4] - r[3], zy)
				im.Visible = true
			end
		end
	end
	for j = i + 1, #s.kawalki do
		s.kawalki[j].Visible = false
	end
end

local function pokroj(o: any, cz: any, l: number, t: number, p: number, b: number)
	o.Image = ""
	local tlo = Instance.new("Frame")
	tlo.Name = "Tlo"
	tlo.BackgroundTransparency, tlo.BorderSizePixel, tlo.Size, tlo.ZIndex = 1, 0, UDim2.fromScale(1, 1), o.ZIndex
	tlo.Active = false
	tlo.Parent = o
	local s: Plastry = { o = o, tlo = tlo, cz = cz, l = l, t = t, p = p, b = b, kawalki = {} }
	plastry[o] = s
	-- Karol 25.12.2026 (zadanie: wielki przegląd, pamięć): stan trzyma swój własny klucz (s.o), więc słaby klucz tabeli
	-- nigdy sam nie zwalniał wpisu i zniszczone elementy zostawały w pamięci gracza do końca gry
	o.Destroying:Connect(function()
		plastry[o] = nil
	end)
	local function odswiez()
		uloz(s)
	end
	o:GetPropertyChangedSignal("AbsoluteSize"):Connect(odswiez)
	for _, wl in ipairs({ "ImageColor3", "ImageTransparency", "ZIndex" }) do
		o:GetPropertyChangedSignal(wl):Connect(function()
			tlo.ZIndex = o.ZIndex
			for _, im in ipairs(s.kawalki) do
				im.ImageColor3, im.ImageTransparency, im.ZIndex = o.ImageColor3, o.ImageTransparency, o.ZIndex
			end
			if o.AbsoluteSize.X > 0 then
				ulozPodklad(s, o.AbsoluteSize.X, math.max(1, o.AbsoluteSize.Y))
			end
		end)
	end
	uloz(s)
end

local function kawalkiPigulki(cz: any): (number, number, number, number)
	local r = math.floor(cz[3] / 2) - 1
	return r, 0, r, 0
end

function M.pigulka(parent: Instance?, kolor: string, props: { [string]: any }, klasa: string?): any
	local cz = Kit.Male.Pigulka[kolor] or Kit.Male.Pigulka.Biala
	local p: { [string]: any } = { BackgroundTransparency = 1 }
	if klasa == "ImageButton" then
		p.AutoButtonColor = false
	end
	for k, v in pairs(props) do
		p[k] = v
	end
	local o = Rama.new(klasa or "ImageLabel", p, nil)
	o:SetAttribute("Kolor", kolor)
	local l, t, pr, b = kawalkiPigulki(cz)
	pokroj(o, cz, l, t, pr, b)
	if parent then
		o.Parent = parent
	end
	return o
end

-- pigułka z dowolnej części { obraz, szer, wys } (np. paski i guziki tablicy questów)
function M.pigulkaCzesc(parent: Instance?, cz: any, props: { [string]: any }, klasa: string?): any
	local p: { [string]: any } = { BackgroundTransparency = 1 }
	if klasa == "ImageButton" then
		p.AutoButtonColor = false
	end
	for k, v in pairs(props) do
		p[k] = v
	end
	local o = Rama.new(klasa or "ImageLabel", p, nil)
	local l, t, pr, b = kawalkiPigulki(cz)
	pokroj(o, cz, l, t, pr, b)
	if parent then
		o.Parent = parent
	end
	return o
end

-- podmiana części pigułki z pigulkaCzesc
function M.ustawCzesc(o: GuiObject, cz: any)
	local s = plastry[o]
	if not s or s.cz == cz then
		return
	end
	s.cz = cz
	s.l, s.t, s.p, s.b = kawalkiPigulki(cz)
	uloz(s)
end

-- zmiana koloru pigułki (części mają różne wymiary, więc kawałki liczone od nowa)
function M.ustawKolor(o: GuiObject, kolor: string)
	local s = plastry[o]
	if not s or o:GetAttribute("Kolor") == kolor then
		return
	end
	o:SetAttribute("Kolor", kolor)
	s.cz = Kit.Male.Pigulka[kolor] or Kit.Male.Pigulka.Biala
	s.l, s.t, s.p, s.b = kawalkiPigulki(s.cz)
	uloz(s)
end

-- płytka z dowolnej części z rogami `rog` px obrazu (zamiast Rama.plytka, gdy 9-slice ucina prawy i dolny brzeg,
-- np. wiersze tablicy questów)
function M.plytka(parent: Instance?, cz: any, props: { [string]: any }, rog: number, klasa: string?): any
	local p: { [string]: any } = { BackgroundTransparency = 1 }
	if klasa == "ImageButton" then
		p.AutoButtonColor = false
	end
	for k, v in pairs(props) do
		p[k] = v
	end
	local o = Rama.new(klasa or "ImageLabel", p, nil)
	pokroj(o, cz, rog, rog, rog, rog)
	if parent then
		o.Parent = parent
	end
	return o
end

-- prostokąt dymka (rogi 34 px obrazu w skali wysokości)
function M.dymek(parent: Instance?, props: { [string]: any }): ImageLabel
	local cz = Kit.Male.Dymek
	local p: { [string]: any } = { BackgroundTransparency = 1 }
	for k, v in pairs(props) do
		p[k] = v
	end
	local o = Rama.new("ImageLabel", p, nil)
	pokroj(o, cz, 34, 34, 34, 34)
	if parent then
		o.Parent = parent
	end
	return o
end

-- pojedyncza część w swojej proporcji (Fit + UIAspectRatioConstraint)
function M.obraz(parent: Instance?, nazwa: string, props: { [string]: any }, klasa: string?): any
	local cz = Kit.Male[nazwa]
	local p: { [string]: any } = { BackgroundTransparency = 1, Image = cz[1], ScaleType = Enum.ScaleType.Fit }
	if klasa == "ImageButton" then
		p.AutoButtonColor = false
	end
	for k, v in pairs(props) do
		p[k] = v
	end
	local o = Rama.new(klasa or "ImageLabel", p, nil)
	Rama.new("UIAspectRatioConstraint", { AspectRatio = cz[2] / cz[3] }, o)
	if parent then
		o.Parent = parent
	end
	return o
end

return M
