--!native
--!optimize 2
-- Aura mocy wokół kotka: rośnie z ładunkiem, a na każdym poziomie (1, 2, 3) zmienia barwę i wybucha. Wszystko jest funkcją czasu.
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local L = require(Wspolne:WaitForChild("Klocki"))
local S = require(Wspolne:WaitForChild("Siatki"))
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, min, max, exp = math.sin, math.cos, math.pi, math.min, math.max, math.exp
local TAU, BIEL = 2 * pi, Color3.new(1, 1, 1)
local gladko, los, wyjscie = L.gladko, L.los, L.wyjscie
local A = {}
A.__index = A
local WSTEGI, JEZYKI, ISKRY = 3, 12, 14

function A.nowa(rodzic)
	local dom = Instance.new("Folder")
	dom.Name = "Aura"
	local o = Instance.new("Part")
	o.Name, o.Anchored, o.CanCollide, o.CanQuery, o.CanTouch, o.Transparency, o.Size, o.Parent = "Kotwica", true, false, false, false, 1, V3(1, 1, 1), dom
	local s = setmetatable({ dom = dom, kregi = {}, wstegi = {}, jezyki = {}, iskry = {}, promienie = {}, wyb = -9, sila = 0, kolor = nil }, A)
	for i, w in { { 0.16, 0.45 }, { 0.09, 0.75 }, { 0.22, 0 } } do -- dwa kręgi pod łapami i fala wybuchu
		local m = S.obrecz(BIEL, w[1], w[2])
		m.Name, m.Transparency, m.Parent = "KragMocy", 1, dom
		s.kregi[i] = { m = m, b = m.Size }
	end
	for i = 1, WSTEGI do s.wstegi[i] = L.Wstega.nowa(o, 5, { { k0 = BIEL, w = 1.0, a = 0.34, z = -0.2 }, { k0 = BIEL, w = 0.34, a = 0.95 } }) end
	for i = 1, JEZYKI do s.jezyki[i] = L.Smuga.nowa(o, BIEL, BIEL, -0.6) end
	for i = 1, ISKRY do s.iskry[i] = L.Smuga.nowa(o, BIEL, BIEL, 0.4) end
	for i = 1, 12 do s.promienie[i] = L.Smuga.nowa(o, BIEL, BIEL, 0.6) end
	s.luna, s.blysk = L.Smuga.nowa(o, BIEL, BIEL, -3, true), L.Smuga.nowa(o, BIEL, BIEL, 1.5, true)
	dom.Parent = rodzic
	return s
end
function A:_barwa(k)
	if k == self.kolor then return end
	self.kolor = k
	local jasny = k:Lerp(BIEL, 0.55)
	local zwykla, srodek = ColorSequence.new(k), ColorSequence.new(jasny)
	for _, w in self.wstegi do
		for q, d in w.warstwy do for _, b in d.seg do b.Color = if q == 1 then zwykla else srodek end end
	end
	for _, x in self.jezyki do x.b.Color = zwykla end
	for _, x in self.promienie do x.b.Color = srodek end
	for _, x in self.iskry do x.b.Color = srodek end
	self.luna.b.Color, self.blysk.b.Color = zwykla, srodek
	self.kregi[1].m.Color, self.kregi[2].m.Color, self.kregi[3].m.Color = k, jasny, jasny
end
function A:wybuch(t) self.wyb = t end
function A:schowaj()
	if self.sila == 0 then return end
	self.sila = 0
	for _, k in self.kregi do k.m.Transparency = 1 end
	for _, gr in { self.wstegi, self.jezyki, self.iskry, self.promienie, { self.luna, self.blysk } } do for _, x in gr do x:schowaj() end end
end
-- G: miejsce kotka (stopy, bez obrotu), moc 0–1, poziom 0–3, widac 0–1 (z piłką pełna, bez piłki przygasa), kam: kamera
function A:ustaw(t, G, moc, poziom, kolor, widac, kam)
	L.kamera(kam.Position)
	self:_barwa(kolor)
	local e = t - self.wyb
	local buch = if e >= 0 then exp(-3.2 * e) else 0
	local sila = widac * gladko(0.0, 0.10, moc) * (0.34 + 0.22 * poziom)
	if sila < 0.01 and buch < 0.02 then return self:schowaj() end
	self.sila = 1
	local r0 = 1.9 + 0.35 * poziom + 0.5 * moc
	-- kręgi na trawie
	for i = 1, 2 do
		local k = self.kregi[i]
		local r = (if i == 1 then 1.35 else 1.0) * r0 * (1 + 0.04 * sin(t * 5 + i)) * (1 + 0.35 * buch)
		k.m.Transparency = 1 - min(1, 0.25 * widac * min(1, moc * 8) + sila)
		k.m.Size = V3(k.b.X * r, k.b.Y, k.b.Z * r)
		k.m.CFrame = CF(G + V3(0, 0.09 + 0.02 * i, 0)) * KAT(0, t * (if i == 1 then 1.2 else -1.9) * (1 + 0.5 * poziom), 0)
	end
	do
		local k, x = self.kregi[3], wyjscie(min(1, max(0, e) / 0.7), 4)
		local kr = if e >= 0 and e < 0.7 then (1 - e / 0.7) ^ 1.5 else 0
		k.m.Transparency = 1 - 0.95 * kr
		local r = 1.5 + 6.5 * x
		k.m.Size, k.m.CFrame = V3(k.b.X * r, k.b.Y, k.b.Z * r), CF(G + V3(0, 0.16, 0))
	end
	-- wstęgi owijają się wokół kotka od ziemi w górę; na wyższym poziomie są szybsze i wyższe
	local wys = 2.6 + 0.9 * poziom + 1.4 * buch
	for i, w in self.wstegi do
		local f0 = i / WSTEGI * TAU + t * (2.2 + 0.6 * poziom)
		local czynna = if i <= max(1, poziom) or buch > 0.1 then 1 else 0
		local od = 0.5 + 0.5 * sin(t * 1.3 + i * 2.1)
		w:pokaz(function(u)
			local f = f0 + u * 3.6
			local r = r0 * (1.0 - 0.28 * u) * (1 + 0.5 * buch) + 0.12 * sin(t * 4 + u * 6 + i)
			return G + V3(cos(f) * r, 0.25 + u * wys + 0.25 * sin(t * 2.1 + i), sin(f) * r)
		end, function(u)
			local x = sin(pi * u)
			return 0.12 + 0.52 * x, czynna * min(1, sila * (1.0 + 0.4 * od)) * x ^ 1.4
		end)
	end
	-- języki energii bijące w górę spod łap: każdy ma własny tor i tempo
	for i, x in self.jezyki do
		local zyc = 0.55 + 0.4 * los(i, 1)
		local q = t / zyc + los(i, 2)
		local nr, u = math.floor(q), q % 1
		local f = TAU * (i / JEZYKI + 0.13 * los(nr + i, 3))
		local r = r0 * (0.92 + 0.16 * los(nr + i, 4))
		local h = (1.1 + 1.7 * los(nr + i, 5)) * (0.55 + 0.32 * poziom)
		local p0 = G + V3(cos(f) * r, 0.05 + h * 0.5 * u, sin(f) * r)
		local kr = sila * sin(pi * u) ^ 0.8 * (if i <= 4 + 3 * poziom then 1 else 0)
		x:pokaz(p0, p0 + V3(-cos(f) * 0.35 * u, h * (0.35 + 0.65 * sin(pi * min(1, u * 1.2))), -sin(f) * 0.35 * u), 0.75, 0.08, kr * 0.9, 0)
	end
	-- iskry unoszą się i gasną
	for i, x in self.iskry do
		local zyc = 0.9 + 0.8 * los(i, 11)
		local q = t / zyc + los(i, 12)
		local nr, u = math.floor(q), q % 1
		local f = TAU * los(nr * 3 + i, 13) + 1.5 * u
		local r = r0 * (0.6 + 0.6 * los(nr + i, 14))
		local p = G + V3(cos(f) * r, 0.3 + (2.2 + 2.6 * los(nr + i, 15)) * u, sin(f) * r)
		x:pokaz(p, p + V3(0, 0.28, 0), 0.16, 0.05, sila * 1.2 * sin(pi * u) * (if i <= 5 + 3 * poziom then 1 else 0), 0)
	end
	-- wybuch przy nowym poziomie
	for i, x in self.promienie do
		local d = e - 0.03 * los(i, 21)
		if d < 0 or d > 0.55 then
			x:schowaj()
		else
			local f = i / 12 * TAU + 0.3 * los(i, 22)
			local k = V3(cos(f) * (0.8 + 0.4 * los(i, 23)), 0.35 + 0.8 * los(i, 24), sin(f) * (0.8 + 0.4 * los(i, 23)))
			local a, b = 1.0 + 5.0 * wyjscie(d / 0.55, 3), 0.6 + 3.8 * wyjscie(d / 0.55, 2)
			x:pokaz(G + V3(0, 1.8, 0) + k * a, G + V3(0, 1.8, 0) + k * b, 0.34, 0.06, 1 - d / 0.55, 0)
		end
	end
	local bok = kam.RightVector
	self.luna:dysk(G + V3(0, 2.2, 0), bok, 3.2 + 0.5 * poziom + 1.5 * buch, 0.30 * sila + 0.35 * buch)
	self.blysk:dysk(G + V3(0, 2.2, 0), bok, 2.0 + 3.0 * wyjscie(min(1, max(0, e) / 0.35), 3), if e >= 0 and e < 0.35 then 0.8 * (1 - e / 0.35) ^ 1.5 else 0)
end
return A
