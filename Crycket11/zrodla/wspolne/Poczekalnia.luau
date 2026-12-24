--!optimize 2
-- Poczekalnia: cukierkowa szatnia tuż za linią końcową boiska. Przez bramę widać murawę, a kotek wychodzi nią prosto na boisko.
-- Stoi za plecami kamery meczu, więc na czas gry po prostu znika.
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local S = require(Wspolne:WaitForChild("Siatki"))
local L = require(Wspolne:WaitForChild("Klocki"))
local D = require(script.Parent.BoiskoDane)
local Boisko = require(script.Parent.Boisko)
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi, abs, floor = math.sin, math.cos, math.pi, math.abs, math.floor
local NEON, KULA, WALEC = Enum.Material.Neon, Enum.PartType.Ball, Enum.PartType.Cylinder
local ROZ, KREM, BLEKIT, LILA, MIETA, CYTRYNA = RGB(248, 134, 208), RGB(255, 240, 250), RGB(120, 196, 250), RGB(172, 138, 244), RGB(116, 224, 196), RGB(255, 216, 120)
local ATRAMENT, FIOLET = RGB(58, 32, 104), RGB(126, 88, 214)
local CUKIERKI = { ROZ, BLEKIT, CYTRYNA, MIETA, LILA, RGB(255, 160, 120) }

local P = {}
P.__index = P
local Z0, SX, GL = D.DL + 3.4, 16, 26 -- brama, połowa szerokości, głębokość
local Z1 = Z0 + GL
P.Z0, P.Z1 = Z0, Z1
P.START = V3(0, 0, Z0 + 13.5)
P.X, P.ZMIN, P.ZMAX = SX - 5.2, Z0 + 2.2, Z1 - 6 -- dokąd kotek może chodzić
P.BRAMA = 3.6 -- połowa przejścia

local function napis(czesc, tekst, sciana, kolor, wys)
	local g = Instance.new("SurfaceGui")
	g.Face, g.SizingMode, g.PixelsPerStud, g.LightInfluence = sciana, Enum.SurfaceGuiSizingMode.PixelsPerStud, 40, 0
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency, t.Size, t.Position, t.AnchorPoint = 1, UDim2.fromScale(0.92, wys or 0.8), UDim2.fromScale(0.5, 0.5), Vector2.new(0.5, 0.5)
	t.Font, t.TextScaled, t.Text, t.TextColor3 = Enum.Font.FredokaOne, true, tekst, kolor
	t.Parent, g.Parent = g, czesc
	return t
end

function P.nowa(rodzic)
	local dom = Instance.new("Folder")
	dom.Name = "Poczekalnia"
	local s = setmetatable({ dom = dom, koty = {}, zar = {}, rodzic = rodzic }, P)
	local k = Boisko.klocki(dom, nil)
	local b, lizak, wata = k.b, k.lizak, k.wata

	-- podłoga: cukierkowa szachownica, dywan do bramy i strzałki
	b(V3(2 * SX + 10, 1, GL + 4), FIOLET, CF(0, -0.62, (Z0 + Z1) / 2 + 1))
	local n, m = 10, 8
	local dx, dz = 2 * SX / n, GL / m
	for i = 0, n - 1 do
		for j = 0, m - 1 do
			b(V3(dx - 0.06, 0.10, dz - 0.06), if (i + j) % 2 == 0 then RGB(236, 206, 250) else RGB(206, 170, 244), CF(-SX + dx * (i + 0.5), -0.05, Z0 + dz * (j + 0.5)))
		end
	end
	b(V3(7.6, 0.05, GL - 6), CYTRYNA, CF(0, 0.02, Z0 + (GL - 6) / 2 - 1.5))
	b(V3(6.9, 0.05, GL - 6.4), ROZ, CF(0, 0.035, Z0 + (GL - 6) / 2 - 1.5))
	for j = 0, 3 do
		for _, z in { -1, 1 } do b(V3(2.4, 0.04, 0.7), KREM, CF(z * 0.78, 0.055, Z0 + 1.6 + 2.6 * j) * KAT(0, -z * 0.75, 0)) end
	end
	-- krąg, na którym stoi kotek
	for i, w in { { 3.7, ATRAMENT }, { 3.45, BLEKIT }, { 3.0, KREM }, { 2.8, LILA } } do b(V3(0.05 + 0.02 * i, 2 * w[1], 2 * w[1]), w[2], CF(P.START.X, 0.05, P.START.Z) * KAT(0, 0, pi / 2), WALEC) end

	-- ściana z bramą: łuk z cukrowych klocków i świecąca obręcz
	for _, z in { -1, 1 } do
		b(V3(SX - 5.6, 9.4, 1.2), LILA, CF(z * (SX + 5.6) / 2, 4.7, Z0))
		b(V3(SX - 5.6, 3.0, 1.5), ROZ, CF(z * (SX + 5.6) / 2, 1.5, Z0))
		b(V3(SX - 5.6, 0.45, 1.7), KREM, CF(z * (SX + 5.6) / 2, 3.1, Z0))
		b(V3(SX - 5.6, 0.7, 1.7), KREM, CF(z * (SX + 5.6) / 2, 9.6, Z0))
		for j = 0, 3 do b(V3(1.7, 1.25, 1.9), if j % 2 == 0 then KREM else ROZ, CF(z * 5.3, 0.62 + 1.25 * j, Z0)) end
		b(V3(0.35, 5.0, 2.1), RGB(150, 232, 250), CF(z * 4.4, 2.5, Z0), nil, NEON)
	end
	for w = 0, 1 do
		local r = if w == 0 then 5.3 else 4.4
		for i = 0, 13 do
			local f = (i + 0.5) / 14 * pi
			b(V3(if w == 0 then 1.7 else 0.35, r * pi / 14 * 1.12, if w == 0 then 1.9 else 2.1), if w == 1 then RGB(150, 232, 250) else ({ ROZ, KREM })[i % 2 + 1], CF(cos(f) * r, 5 + sin(f) * r, Z0) * KAT(0, 0, f), nil, if w == 1 then NEON else nil)
		end
	end
	-- szyld nad bramą z żarówkami
	b(V3(14.4, 3.9, 0.7), CYTRYNA, CF(0, 13.1, Z0))
	local szyld = b(V3(13.4, 2.9, 0.5), ATRAMENT, CF(0, 13.1, Z0 + 0.3))
	napis(szyld, "CRYCKET 11", Enum.NormalId.Back, RGB(255, 244, 214), 0.86)
	for i = 0, 13 do
		for _, z in { -1, 1 } do table.insert(s.zar, { p = b(V3(0.42, 0.42, 0.42), KREM, CF(-6.6 + 13.2 * i / 13, 13.1 + z * 1.7, Z0 + 0.5), KULA, NEON), f = i + (if z > 0 then 0 else 0.5) }) end
	end
	for _, z in { -1, 1 } do b(V3(0.5, 3, 0.5), KREM, CF(z * 5.6, 11, Z0)) end

	-- ściany boczne z szafkami, ławki
	for _, z in { -1, 1 } do
		b(V3(1.2, 9.4, GL), LILA, CF(z * (SX + 0.6), 4.7, (Z0 + Z1) / 2))
		b(V3(1.5, 0.7, GL), KREM, CF(z * (SX + 0.5), 9.6, (Z0 + Z1) / 2))
		for i = 0, 5 do
			local kol = CUKIERKI[(i * 2 + (if z > 0 then 1 else 0)) % 6 + 1]
			local zz = Z0 + 3.0 + 3.7 * i
			b(V3(1.7, 7.0, 3.5), ATRAMENT, CF(z * (SX - 0.7), 3.6, zz))
			local drzwi = b(V3(0.35, 6.5, 3.1), kol, CF(z * (SX - 1.6), 3.6, zz))
			for j = 0, 2 do b(V3(0.12, 0.16, 1.7), kol:Lerp(ATRAMENT, 0.45), CF(z * (SX - 1.8), 6.1 - 0.4 * j, zz)) end
			b(V3(0.3, 0.8, 0.22), CYTRYNA, CF(z * (SX - 1.85), 3.2, zz + 1.1))
			local tab = b(V3(0.08, 1.7, 1.9), kol:Lerp(KREM, 0.82), CF(z * (SX - 1.8), 4.3, zz - 0.15))
			napis(tab, tostring(if z < 0 then i + 1 else i + 6), if z < 0 then Enum.NormalId.Right else Enum.NormalId.Left, ATRAMENT, 0.92)
			drzwi.Name = "Szafka"
		end
		b(V3(2.0, 0.5, 15), RGB(236, 170, 96), CF(z * (SX - 4.3), 1.75, Z0 + 10.4))
		b(V3(2.2, 0.18, 15.2), KREM, CF(z * (SX - 4.3), 1.42, Z0 + 10.4))
		for _, q in { 4.2, 10.4, 16.6 } do b(V3(1.5, 1.4, 0.6), ATRAMENT, CF(z * (SX - 4.3), 0.7, Z0 + q)) end
	end

	-- lampki na sznurze
	for q = 0, 1 do
		local z = Z0 + 5 + 7 * q
		local function lina(u) return V3((u * 2 - 1) * (SX - 0.2), 9.3 - 1.9 * (1 - (u * 2 - 1) ^ 2), z) end
		for i = 0, 11 do
			local p, r = lina(i / 12), lina((i + 1) / 12)
			b(V3(0.08, 0.08, (r - p).Magnitude), ATRAMENT, CFrame.lookAt((p + r) / 2, r))
			if i > 0 then table.insert(s.zar, { p = b(V3(0.62, 0.62, 0.62), CUKIERKI[i % 6 + 1], CF(p - V3(0, 0.4, 0)), KULA, NEON), f = i * 0.7 + q }) end
		end
	end

	-- tablica taktyczna po lewej, regał z piłkami po prawej
	local T = CF(-10.6, 0, Z0 + 1.5) * KAT(0, 0.25, 0)
	b(V3(6.4, 4.4, 0.3), CYTRYNA, T * CF(0, 5.0, 0))
	b(V3(5.8, 3.8, 0.3), RGB(44, 122, 104), T * CF(0, 5.0, 0.1))
	for _, z in { -1, 1 } do b(V3(0.35, 3.2, 0.35), RGB(236, 170, 96), T * CF(z * 2.4, 1.6, 0)) end
	local function kreska(x0, y0, x1, y1, kol)
		local p, r = V3(x0, y0, 0.28), V3(x1, y1, 0.28)
		b(V3((r - p).Magnitude, 0.12, 0.06), kol or KREM, T * CF((p + r) / 2) * KAT(0, 0, math.atan2(y1 - y0, x1 - x0)))
	end
	for _, w in { { -2.5, 3.5, 2.5, 3.5 }, { -2.5, 6.5, 2.5, 6.5 }, { -2.5, 3.5, -2.5, 6.5 }, { 2.5, 3.5, 2.5, 6.5 }, { 0, 3.5, 0, 6.5 }, { 1.6, 4.3, 1.6, 5.7 }, { 1.6, 4.3, 2.5, 4.3 }, { 1.6, 5.7, 2.5, 5.7 } } do kreska(w[1], w[2], w[3], w[4]) end
	for _, w in { { -1.8, 4.2 }, { -1.5, 5.6 } } do
		kreska(w[1] - 0.25, w[2] - 0.25, w[1] + 0.25, w[2] + 0.25, ROZ)
		kreska(w[1] - 0.25, w[2] + 0.25, w[1] + 0.25, w[2] - 0.25, ROZ)
	end
	for _, w in { { -1.0, 4.4, 0.3, 5.4 }, { 0.3, 5.4, 1.3, 5.0 }, { 1.3, 5.0, 1.0, 5.3 }, { 1.3, 5.0, 0.95, 4.85 } } do kreska(w[1], w[2], w[3], w[4], CYTRYNA) end

	local R = CF(10.6, 0, Z0 + 1.9) * KAT(0, -0.25, 0)
	for _, z in { -1, 1 } do b(V3(0.4, 6.4, 1.8), LILA:Lerp(ATRAMENT, 0.3), R * CF(z * 3.0, 3.2, 0)) end
	local pm = S.pilka()
	for j = 0, 2 do
		b(V3(6, 0.3, 1.8), KREM, R * CF(0, 0.6 + 2.2 * j, 0))
		if j < 2 then
			for i = 0, 2 do
				local p = pm:Clone()
				p.Name, p.Size, p.CFrame, p.Parent = "PilkaNaPolce", pm.Size * 1.7, D.CF * R * CF(-1.9 + 1.9 * i, 1.6 + 2.2 * j, 0) * KAT(i, j + i * 2, 0), dom
			end
		end
	end
	pm:Destroy()
	-- puchar na górnej półce
	b(V3(0.3, 1.5, 1.5), ATRAMENT, R * CF(0, 5.3, 0) * KAT(0, 0, pi / 2), WALEC)
	b(V3(0.9, 0.4, 0.4), CYTRYNA, R * CF(0, 5.8, 0) * KAT(0, 0, pi / 2), WALEC)
	b(V3(1.7, 1.7, 1.7), RGB(255, 200, 60), R * CF(0, 6.8, 0), KULA)
	b(V3(0.35, 1.9, 1.9), RGB(255, 226, 120), R * CF(0, 7.4, 0) * KAT(0, 0, pi / 2), WALEC)
	for _, z in { -1, 1 } do b(V3(0.25, 0.9, 0.9), RGB(255, 200, 60), R * CF(z * 1.05, 6.95, 0) * KAT(0, pi / 2, 0), WALEC) end

	lizak(V3(-6.9, 0, Z0 + 1.6), 1.1, BLEKIT, KREM)
	lizak(V3(6.9, 0, Z0 + 1.6), 1.1, ROZ, KREM)
	wata(V3(-13.4, 0, Z0 + 21.4), 1.0, RGB(250, 150, 220))
	wata(V3(13.4, 0, Z0 + 21.4), 1.0, RGB(150, 200, 250))

	-- koledzy z drużyny czekają na ławkach
	for i, w in { { -1, 6.2, RGB(116, 108, 140), ROZ }, { -1, 12.4, RGB(250, 240, 236), BLEKIT }, { 1, 8.0, RGB(160, 200, 246), CYTRYNA }, { 1, 14.4, RGB(250, 190, 210), MIETA } } do
		local cz = {}
		local function c(rozm, kolor, cf, ksz) table.insert(cz, { p = b(rozm, kolor, CF(), ksz), cf = cf }) end
		local futro, koszulka = w[3], w[4]
		c(V3(1.7, 1.5, 1.3), koszulka, CF(0, 0.75, 0))
		c(V3(1.0, 0.75, 0.08), KREM, CF(0, 0.85, -0.68))
		c(V3(2.5, 2.0, 1.9), futro, CF(0, 2.45, -0.05))
		c(V3(1.3, 0.75, 0.12), futro:Lerp(KREM, 0.75), CF(0, 1.95, -1.03))
		c(V3(0.3, 0.2, 0.1), ROZ, CF(0, 2.2, -1.1))
		c(V3(0.4, 0.4, 1.5), futro, CF(0.7, 0.5, 1.1) * KAT(0.5, 0.3, 0))
		for _, x in { -1, 1 } do
			c(V3(0.8, 0.8, 0.45), futro, CF(0.78 * x, 3.5, 0) * KAT(0, 0, pi / 4))
			c(V3(0.30, 0.52, 0.1), RGB(40, 28, 52), CF(0.60 * x, 2.55, -1.02))
			c(V3(0.12, 0.16, 0.04), KREM, CF(0.60 * x - 0.05, 2.68, -1.08))
			c(V3(0.62, 0.6, 1.3), futro, CF(0.45 * x, 0.1, -1.0))
			c(V3(0.5, 1.2, 0.5), futro:Lerp(KREM, 0.15), CF(1.02 * x, 0.8, -0.35) * KAT(-0.5, 0, 0.15 * x))
		end
		s.koty[i] = { baza = D.CF * CF(w[1] * (SX - 4.3), 2.0, Z0 + w[2]) * KAT(0, w[1] * pi / 2 - w[1] * 0.35, 0), cz = cz, f = i * 1.9 }
	end
	dom.Parent = rodzic
	s.jest = true
	return s
end
function P:pokaz(tak)
	if tak == self.jest then return end
	self.jest = tak
	self.dom.Parent = if tak then self.rodzic else nil
end
function P:ustaw(t)
	if not self.jest then return end
	for _, z in self.zar do z.p.Transparency = 0.45 * L.gladko(0.2, 0.9, 0.5 + 0.5 * sin(t * 3.2 + z.f * 1.3)) end
	for _, k in self.koty do -- oddychają, rozglądają się, czasem podskakują z nudów
		local x = (t * 0.23 + k.f * 0.37) % 1
		local h = 0.55 * math.max(0, sin(math.min(1, x * 7) * 2 * pi)) * (if x < 1 / 7 then 1 else 0)
		local cf = k.baza * CF(0, h + 0.03 * sin(t * 2.4 + k.f), 0) * KAT(0, 0.22 * sin(t * 0.7 + k.f), 0.03 * sin(t * 1.3 + k.f))
		for _, c in k.cz do c.p.CFrame = cf * c.cf end
	end
end
-- kamera w poczekalni patrzy na kotka i dalej przez bramę na boisko (układ boiska)
function P.kamera(p)
	return CFrame.lookAt(V3(p.X * 0.35, 6.2, Z1 + 1.6), V3(p.X * 0.5, 4.9, Z0 + 4))
end
return P
