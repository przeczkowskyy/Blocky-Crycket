--!strict
--[[
	Oceny — JEDNO źródło barw i plakietek ocen statystyk F–SSS (koło i strona UPGRADE przez KoloOcen, karta przedmiotu
	PodpowiedzPrzedmiotu). Barwę albo wygląd oceny zmienia się tylko tutaj.

	Paweł 24.12.2026 (poprawki z grania, pkt 15 i 19): S — pomarańczowa z białą literą, SS — żółta z białymi literami
	i ciemnym obrysem. Grafiki z arkusza (Kit.Kuznia.Ocena) mają literę wrysowaną (S żółta, SS pomarańczowa z
	pomarańczowymi literami), więc S i SS rysuje kod w tym samym kształcie; po wgraniu nowych grafik wystarczy wpisać je
	w CandyKit i usunąć wpis z RYSOWANE.

	Oceny.KOLORY[ocena]            barwa (poświaty, łuk koła, tinty)
	Oceny.ustaw(obraz, ocena)      plakietka na istniejącym ImageLabel (ImageColor3 i ImageTransparency działają jak przy
	                               grafice: przechodzą na części rysowane)
]]
local Kit = require(script.Parent:WaitForChild("CandyKit")) :: any

local O = {}

O.KOLORY = {
	F = Color3.fromRGB(150, 158, 172),
	D = Color3.fromRGB(196, 138, 92),
	C = Color3.fromRGB(98, 208, 110),
	B = Color3.fromRGB(79, 170, 255),
	A = Color3.fromRGB(190, 120, 255),
	S = Color3.fromRGB(255, 138, 40),
	SS = Color3.fromRGB(255, 208, 48),
	SSS = Color3.fromRGB(255, 240, 150), -- barwa poświaty; sama plakietka jest tęczowa
} :: { [string]: Color3 }

local INK = Color3.fromRGB(12, 9, 38)
local BIALY = Color3.new(1, 1, 1)
local RYSOWANE: { [string]: { jasny: Color3, lico: Color3, gora: Color3, spod: Color3 } } = {
	S = { jasny = Color3.fromRGB(255, 176, 88), gora = Color3.fromRGB(255, 148, 44), lico = Color3.fromRGB(238, 122, 34),
		spod = Color3.fromRGB(196, 78, 30) },
	SS = { jasny = Color3.fromRGB(255, 236, 118), gora = Color3.fromRGB(255, 214, 62), lico = Color3.fromRGB(242, 190, 42),
		spod = Color3.fromRGB(204, 134, 30) },
}

local function ramka(rodzic: Instance, nazwa: string, x: number, y: number, w: number, h: number, kolor: Color3, rog: number, z: number): Frame
	local f = Instance.new("Frame")
	f.Name = nazwa
	f.BorderSizePixel = 0
	f.Position, f.Size = UDim2.fromScale(x, y), UDim2.fromScale(w, h)
	f.BackgroundColor3 = kolor
	f.ZIndex = z
	f:SetAttribute("Barwa", kolor)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(rog, 0)
	c.Parent = f
	f.Parent = rodzic
	return f
end

-- przygaszenie i znikanie plakietki (ImageColor3 / ImageTransparency gospodarza) na częściach rysowanych
local function barwy(p: ImageLabel)
	local r = p:FindFirstChild("Rysunek")
	if not r then
		return
	end
	local m, a = p.ImageColor3, p.ImageTransparency
	for _, d in ipairs(r:GetDescendants()) do
		local barwa = d:GetAttribute("Barwa")
		if d:IsA("Frame") and typeof(barwa) == "Color3" then
			d.BackgroundColor3 = Color3.new(barwa.R * m.R, barwa.G * m.G, barwa.B * m.B)
			d.BackgroundTransparency = a
		elseif d:IsA("TextLabel") then
			d.TextColor3 = m
			d.TextTransparency = a
		elseif d:IsA("UIStroke") then
			d.Transparency = a
		end
	end
end

local function rysuj(p: ImageLabel, ocena: string)
	local b = RYSOWANE[ocena]
	local z = p.ZIndex
	local r = Instance.new("Frame")
	r.Name = "Rysunek"
	r.BackgroundTransparency = 1
	r.Size = UDim2.fromScale(1, 1)
	r.AnchorPoint, r.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	r.ZIndex = z
	-- proporcje jak w arkuszu (jak ScaleType.Fit grafiki), także w polu o innych proporcjach (karta przedmiotu 32 × 28)
	local G = (Kit.Kuznia.Ocena or {})[ocena]
	local proporcje = Instance.new("UIAspectRatioConstraint")
	proporcje.AspectRatio = if G then G[2] / G[3] else 1
	proporcje.Parent = r
	r.Parent = p
	-- obrys, spód (bok), jasna obwódka, lico z jaśniejszą górą i błyskiem — jak plakietki z arkusza
	ramka(r, "Obrys", 0, 0, 1, 1, INK, 0.2, z)
	ramka(r, "Spod", 0.065, 0.06, 0.87, 0.875, b.spod, 0.16, z)
	ramka(r, "Obwodka", 0.065, 0.06, 0.87, 0.8, b.jasny, 0.16, z)
	local lico = ramka(r, "Lico", 0.125, 0.12, 0.75, 0.69, b.lico, 0.13, z)
	ramka(lico, "Gora", 0, 0, 1, 0.5, b.gora, 0.18, z)
	local blysk = ramka(r, "Blysk", 0.13, 0.13, 0.17, 0.09, BIALY, 0.5, z + 1)
	blysk.Rotation = -28
	local t = Instance.new("TextLabel")
	t.Name = "Litera"
	t.BackgroundTransparency = 1
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position, t.Size = UDim2.fromScale(0.5, 0.48), UDim2.fromScale(0.8, 0.62)
	t.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	t.Text = ocena
	t.TextColor3 = BIALY
	t.TextScaled = true
	t.ZIndex = z + 2
	local s = Instance.new("UIStroke")
	s.Color = INK
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize
	s.Thickness = 0.1
	s.Parent = t
	t.Parent = r
	barwy(p)
end

function O.ustaw(p: ImageLabel, ocena: string)
	local stary = p:FindFirstChild("Rysunek")
	if stary then
		stary:Destroy()
	end
	if RYSOWANE[ocena] then
		p.Image = ""
		if not p:GetAttribute("BarwyPodpiete") then
			p:SetAttribute("BarwyPodpiete", true)
			p:GetPropertyChangedSignal("ImageColor3"):Connect(function()
				barwy(p)
			end)
			p:GetPropertyChangedSignal("ImageTransparency"):Connect(function()
				barwy(p)
			end)
			p:GetPropertyChangedSignal("ZIndex"):Connect(function()
				local r = p:FindFirstChild("Rysunek")
				if r then
					r:Destroy()
					rysuj(p, p:GetAttribute("Rysowana") :: string)
				end
			end)
		end
		p:SetAttribute("Rysowana", ocena)
		rysuj(p, ocena)
	else
		local G = Kit.Kuznia.Ocena or {}
		p.Image = (G[ocena] or G.F or { "" })[1]
	end
end

return O
