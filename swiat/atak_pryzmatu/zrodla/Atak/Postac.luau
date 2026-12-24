--!native
-- Zawodnik: klockowa postać z kolanami i łokciami. Stopy mają własne tory, a kolana wylicza odwrotna kinematyka,
-- dlatego stopa podporowa nie ślizga się, a kopiąca przechodzi dokładnie przez piłkę.
local L = require(script.Parent.Klocki)
local gladko, klucze, los, mix = L.gladko, L.klucze, L.los, L.mix
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, rad, pi, min, max, sqrt = math.sin, math.cos, math.rad, math.pi, math.min, math.max, math.sqrt
local P = {}
P.__index = P
local UDO, GOLEN = 0.95, 0.82

-- czas, przód, wysokość bioder, obrót ku kamerze, pochylenie, skręt barków, prawa ręka (przód, bok, łokieć), lewa ręka, głowa
local CIALO = {
	{ 0.00, -2.30, 1.92, 48, 6, 0, -12, 16, 34, 14, 16, 34, 12 },
	{ 1.20, -2.30, 1.86, 50, 9, 4, -18, 22, 44, 20, 22, 44, 10 },
	{ 2.60, -2.35, 1.91, 46, 5, -4, -10, 20, 40, 12, 20, 38, 8 },
	{ 3.90, -2.42, 1.84, 42, 10, 3, -24, 26, 55, 24, 26, 55, 6 },
	{ 4.40, -2.58, 1.72, 30, 16, 8, -42, 24, 70, 36, 22, 60, 0 },
	{ 4.68, -1.55, 1.80, 16, 14, -8, 34, 24, 60, -36, 26, 50, 0 },
	{ 4.96, -0.58, 1.74, 27, 0, -24, 16, 46, 34, -34, 74, 18, 0 },
	{ 5.15, -0.12, 1.86, -4, -14, 20, -58, 24, 30, 36, 66, 24, -4 },
	{ 5.33, 0.32, 2.02, -24, -20, 30, -74, 20, 22, 66, 44, 34, -14 },
	{ 5.62, 0.76, 1.97, -21, -3, 18, -48, 22, 30, 44, 36, 40, -14 },
	{ 5.92, 1.00, 1.74, -9, 9, 6, -8, 26, 40, 10, 28, 40, -6 },
	{ 6.60, 0.90, 1.88, -14, 0, 0, 10, 24, 50, -8, 20, 30, 0 },
	{ 7.25, 0.82, 1.93, -42, -7, -6, 170, 26, 8, -12, 24, 34, 0 },
	{ 8.50, 0.82, 1.92, -38, -6, -4, 167, 27, 11, -10, 22, 30, 4 },
	{ 8.90, 0.45, 1.84, -8, 4, 0, 40, 20, 40, 4, 18, 36, 6 },
	{ 9.32, -1.20, 1.84, 34, 8, 0, 8, 20, 40, -4, 20, 40, 10 },
	{ 9.80, -2.28, 1.90, 47, 6, 0, -12, 16, 34, 14, 16, 34, 12 },
	{ 10.4, -2.30, 1.92, 48, 6, 0, -12, 16, 34, 14, 16, 34, 12 },
}
-- czas, przód, wysokość kostki, obrót stopy
local LEWA = {
	{ 0, -1.75, 0.27, 38 }, { 4.62, -1.75, 0.27, 38 }, { 4.80, -0.80, 0.66, 14 }, { 4.97, 0, 0.27, -6 }, { 8.98, 0, 0.27, -6 },
	{ 9.16, -0.9, 0.56, 14 }, { 9.36, -1.75, 0.27, 38 }, { 10.4, -1.75, 0.27, 38 },
}
local PRAWA = {
	{ 0, -2.75, 0.27, 62 }, { 4.36, -2.75, 0.27, 62 }, { 4.52, -2.0, 0.62, 30 }, { 4.68, -1.2, 0.27, 10 }, { 4.78, -1.28, 0.36, 8 },
	{ 4.97, -1.85, 1.50, 6 }, { 5.07, -0.45, 0.82, 2 }, { 5.15, 1.60, 1.96, 0 }, { 5.28, 1.95, 3.25, 0 }, { 5.42, 1.92, 3.15, 0 },
	{ 5.62, 1.82, 1.45, 6 }, { 5.86, 1.70, 0.27, 14 }, { 8.66, 1.70, 0.27, 14 }, { 8.84, 0.5, 0.58, 22 }, { 9.00, -0.7, 0.27, 30 },
	{ 9.30, -0.7, 0.27, 30 }, { 9.48, -1.8, 0.52, 46 }, { 9.66, -2.75, 0.27, 62 }, { 10.4, -2.75, 0.27, 62 },
}

function P.nowy(dom, kolec, O, przod, prawo, portret) -- portret: ta sama postać do zbliżenia, z powiekami i bez nóg
	local s = setmetatable({ cz = {}, O = O, f = przod, r = prawo }, P)
	local GL, NE = Enum.Material.SmoothPlastic, Enum.Material.Neon
	local function czesc(k, rozm, kolor, cf, mat, klasa)
		local p = Instance.new(klasa or "Part")
		p.Name, p.Size, p.Color, p.Material = "Zawodnik", rozm, kolor, mat or GL
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = dom
		table.insert(s.cz, { m = p, k = k, cf = cf })
	end
	local function wlos(rozm, kolor, cf)
		local m = kolec:Clone()
		m.Name, m.Size, m.Color, m.Material, m.Transparency, m.Parent = "Zawodnik", rozm, kolor, GL, 0, dom
		table.insert(s.cz, { m = m, k = "g", cf = cf, wlos = #s.cz })
	end
	local BI, GR, NI, SK, CY = RGB(232, 238, 252), RGB(40, 54, 122), RGB(76, 128, 226), RGB(252, 214, 190), RGB(110, 214, 255)
	-- koszulka: biały przód, granatowe barki i boki, numer z klocków
	czesc("t", V3(1.98, 1.90, 1.02), BI, CF())
	for _, x in { -1, 1 } do
		czesc("t", V3(0.26, 1.92, 1.06), GR, CF(0.90 * x, 0, 0))
		czesc("t", V3(0.06, 1.92, 1.08), CY, CF(0.75 * x, 0, 0))
	end
	czesc("t", V3(2.02, 0.30, 1.08), GR, CF(0, 0.82, 0))
	czesc("t", V3(0.78, 0.16, 0.80), CY, CF(0, 1.00, 0))
	for _, d in { { -1, 0.62, -0.12 }, { 1, 1, 0.10 } } do -- 10 z przodu (mniejsze) i na plecach
		local z, w, y = d[1], d[2], d[3]
		local function kr(x, yy, sx, sy) czesc("t", V3(sx * w, sy * w, 0.05), GR, CF(x * w * z, y + yy * w, 0.525 * z)) end
		kr(-0.36, 0, 0.17, 0.92) kr(-0.49, 0.33, 0.15, 0.15)
		kr(0.08, 0, 0.17, 0.92) kr(0.50, 0, 0.17, 0.92) kr(0.29, 0.385, 0.28, 0.15) kr(0.29, -0.385, 0.28, 0.15)
	end
	czesc("h", V3(1.94, 0.62, 1.04), GR, CF(0, 0.10, 0))
	-- głowa: twarz, brwi, świecące oczy, białe włosy
	czesc("g", V3(1.18, 1.16, 1.14), SK, CF())
	for _, x in { -0.28, 0.28 } do
		czesc("g", V3(0.26, 0.32, 0.05), RGB(34, 54, 128), CF(x, -0.03, -0.58))
		czesc("g", V3(0.17, 0.20, 0.05), RGB(80, 200, 250), CF(x, -0.02, -0.60), NE)
		czesc("g", V3(0.34, 0.07, 0.05), RGB(150, 156, 206), CF(x, 0.20, -0.59) * CFrame.Angles(0, 0, if x > 0 then 0.26 else -0.26))
	end
	czesc("g", V3(0.24, 0.05, 0.04), RGB(176, 104, 100), CF(0.02, -0.36, -0.58) * CFrame.Angles(0, 0, 0.08))
	for _, x in { -1, 1 } do czesc("g", V3(0.14, 0.30, 0.24), SK, CF(0.62 * x, -0.05, 0.05)) end
	czesc("g", V3(1.28, 0.54, 1.24), RGB(212, 216, 246), CF(0, 0.48, 0.05))
	czesc("g", V3(1.26, 0.86, 0.42), RGB(196, 202, 240), CF(0, 0.12, 0.44))
	for i = 1, 24 do
		local a, b = los(i, 11), los(i, 12)
		local f = i / 24 * 2 * pi
		local pr = cos(f)
		local dl = if pr > 0.45 then 0.60 else 0.86 + 0.36 * b
		wlos(V3(0.50, dl, 0.40), RGB(240, 242, 255):Lerp(RGB(184, 186, 240), b), CF(sin(f) * 0.55, 0.48 + 0.12 * a, -cos(f) * 0.54) * CFrame.Angles(0, -f, 0)
			* CFrame.Angles(rad(if pr > 0.45 then -150 else -90 + 50 * a), 0, rad(26 * (b - 0.5))) * CF(0, dl / 2 - 0.14, 0))
	end
	for i = 1, 8 do
		local f = i / 8 * 2 * pi
		wlos(V3(0.50, 0.92, 0.42), RGB(246, 248, 255):Lerp(RGB(198, 200, 246), los(i, 13)), CF(sin(f) * 0.28, 0.76, cos(f) * 0.28) * CFrame.Angles(0, f, 0) * CFrame.Angles(rad(36 + 14 * los(i, 14)), 0, 0) * CF(0, 0.28, 0))
	end
	-- ręce i nogi: getry z kryształowym znakiem, buty
	if portret then
		s.pow = {}
		for _, x in { -0.28, 0.28 } do
			czesc("g", V3(0.085, 0.13, 0.02), RGB(16, 30, 92), CF(x, -0.03, -0.622))
			czesc("g", V3(0.055, 0.065, 0.02), RGB(250, 253, 255), CF(x + 0.045, 0.035, -0.632), NE)
			czesc("g", V3(0.036, 0.036, 0.02), RGB(206, 244, 255), CF(x - 0.045, -0.085, -0.632), NE)
			s.cz[#s.cz].obrot = true -- mały odblask pryzmatu, który obraca się w oku
			czesc("g", V3(0.29, 0.36, 0.05), SK, CF(x, 0, -0.625))
			local lid = s.cz[#s.cz]
			czesc("g", V3(0.30, 0.045, 0.06), RGB(30, 40, 96), CF(x, 0, -0.632))
			table.insert(s.pow, { x = x, lid = lid, rz = s.cz[#s.cz] })
		end
		czesc("g", V3(0.13, 0.05, 0.04), RGB(176, 104, 100), CF(0.185, -0.325, -0.58) * CFrame.Angles(0, 0, 0.62)) -- pewny siebie uśmiech
	end
	for _, k in if portret then {} else { "p", "l" } do
		czesc(k .. "ud", V3(0.94, 0.86, 0.98), GR, CF(0, 0.10, 0))
		czesc(k .. "ud", V3(0.97, 0.10, 1.01), CY, CF(0, -0.32, 0))
		czesc(k .. "ud", V3(0.80, 0.40, 0.82), SK, CF(0, -0.42, 0))
		czesc(k .. "go", V3(0.84, 0.92, 0.88), BI, CF(0, 0, 0))
		czesc(k .. "go", V3(0.88, 0.14, 0.92), NI, CF(0, 0.38, 0))
		czesc(k .. "go", V3(0.34, 0.34, 0.06), RGB(70, 170, 240), CF(0, 0, -0.44) * CFrame.Angles(0, 0, pi / 4), NE)
		czesc(k .. "bu", V3(0.90, 0.40, 1.06), RGB(226, 236, 255), CF(0, -0.02, -0.10))
		czesc(k .. "bu", V3(0.86, 0.30, 0.46), RGB(226, 236, 255), CF(0, -0.06, -0.72))
		czesc(k .. "bu", V3(0.94, 0.12, 1.36), NI, CF(0, -0.21, -0.26))
	end
	for _, k in { "p", "l" } do
		czesc(k .. "ra", V3(0.86, 0.98, 0.88), GR, CF(0, -0.36, 0))
		czesc(k .. "ra", V3(0.90, 0.12, 0.92), CY, CF(0, -0.80, 0))
		if not portret then -- w zbliżeniu dłonie wystawałyby za brzeg planszy
			czesc(k .. "pr", V3(0.76, 0.78, 0.78), SK, CF(0, -0.30, 0))
			czesc(k .. "pr", V3(0.80, 0.42, 0.82), RGB(255, 222, 200), CF(0, -0.78, 0))
		end
	end
	return s
end

-- Miejsce czubka prawego buta: do smugi za kopnięciem.
function P:but(t)
	return self.O + self.f * (klucze(PRAWA, t, 2) + 0.35) + self.r * 0.5 + V3(0, klucze(PRAWA, t, 3), 0)
end

-- Zbliżenie: `gl` to głowa, reszta tułowia zwisa z niej spokojnie; włosy falują na wietrze, powieki otwiera `otw`.
function P:portret(gl, t, otw)
	local tul = gl * CFrame.Angles(rad(4), rad(-10), 0) * CF(0, -1.66 + 0.015 * sin(t * 3), 0)
	local R = { g = gl, t = tul, h = tul * CF(0, -1.12, 0) }
	for _, n in { "p", "l" } do
		local z = if n == "p" then 1 else -1
		R[n .. "ra"] = tul * CF(1.36 * z, 0.62, 0) * CFrame.Angles(rad(-8), 0, rad(z * (14 + 1.5 * sin(t * 3))))
		R[n .. "pr"] = R[n .. "ra"] * CF(0, -0.82, 0) * CFrame.Angles(rad(40), 0, 0)
	end
	for _, p in self.pow do
		local h = mix(0.35, 0.035, otw)
		p.lid.m.Size = V3(0.29, h, 0.05)
		p.lid.cf = CF(p.x, 0.15 - h / 2, -0.625)
		p.rz.cf = CF(p.x, 0.15 - h, -0.632)
	end
	for _, c in self.cz do
		local cf = c.cf
		if c.wlos then
			local a = los(c.wlos, 31)
			cf = CFrame.Angles(0.035 * sin(t * 9 + a * 6), 0, 0.045 * sin(t * 7.5 + a * 9) - 0.03) * cf
		elseif c.obrot then
			cf *= CFrame.Angles(0, 0, t * 5)
		end
		c.m.CFrame = R[c.k] * cf
	end
end

function P:ustaw(t, D)
	local W = 2 * pi / D
	local spok = 1 - gladko(4.2, 4.5, t) * (1 - gladko(6.4, 7.2, t))
	local od = sin(t * W * 5) * spok
	local k = {}
	for i = 2, 13 do k[i] = klucze(CIALO, t, i) end
	local alfa = rad(k[4])
	local przod = self.f * cos(alfa) + self.r * sin(alfa)
	local miejsce = self.O + self.f * k[2] + V3(0, k[3] + 0.025 * od, 0) + self.r * (0.05 * sin(t * W * 3) * spok)
	local bio = CFrame.lookAlong(miejsce, przod)
	local tul = bio * CFrame.Angles(rad(-k[5]), 0, 0) * CFrame.Angles(0, rad(k[6]), 0) * CF(0, 1.12 + 0.02 * od, 0)
	local R = { h = bio, t = tul }
	R.g = tul * CF(0, 1.50 + 0.015 * od, 0) * CFrame.Angles(0, rad(-k[6] * 0.8 + k[13]), 0) * CFrame.Angles(rad(k[5] * 0.75), 0, 0)
	for i, n in { "p", "l" } do
		local z = if i == 1 then 1 else -1
		local a = if i == 1 then 7 else 10
		local bark = tul * CF(1.36 * z, 0.62, 0) * CFrame.Angles(rad(k[a]), 0, 0) * CFrame.Angles(0, 0, rad(z * (k[a + 1] + 1.5 * od)))
		R[n .. "ra"] = bark
		R[n .. "pr"] = bark * CF(0, -0.82, 0) * CFrame.Angles(rad(k[a + 2]), 0, 0)
		local tor = if i == 1 then PRAWA else LEWA
		local st = self.O + self.f * klucze(tor, t, 2) + self.r * (0.5 * z) + V3(0, klucze(tor, t, 3), 0)
		local H = bio * V3(0.5 * z, 0, 0)
		local d = st - H
		local dl = min(d.Magnitude, UDO + GOLEN - 0.004)
		local e = d.Unit
		st = H + e * dl
		local x0 = (UDO * UDO - GOLEN * GOLEN + dl * dl) / (2 * dl)
		local h0 = sqrt(max(0, UDO * UDO - x0 * x0))
		-- kolano: ćwierć obrotu od osi nogi w płaszczyźnie kroku (noga w dół → do przodu, noga w przód → do góry), zawsze ciągłe
		local ku = bio.RightVector:Cross(e)
		local kol = H + e * x0 + ku.Unit * h0
		local function kosc(p, q)
			local y = (p - q).Unit
			local x = bio.RightVector
			return CFrame.fromMatrix((p + q) / 2, (x - y * x:Dot(y)).Unit, y)
		end
		R[n .. "ud"] = kosc(H, kol)
		local go = kosc(kol, st)
		R[n .. "go"] = go
		local as = rad(klucze(tor, t, 4))
		local plask = CFrame.lookAlong(st, self.f * cos(as) + self.r * sin(as))
		local wys = max(0, klucze(tor, t, 3) - 0.27)
		plask *= CFrame.Angles(rad(-26 * min(1, wys * 2)), 0, 0)
		local lot = if i == 1 then gladko(4.76, 4.96, t) * (1 - gladko(5.46, 5.80, t)) else 0
		R[n .. "bu"] = plask:Lerp(CF(st) * go.Rotation * CFrame.Angles(rad(-58), 0, 0), lot)
	end
	for _, c in self.cz do c.m.CFrame = R[c.k] * c.cf end
	return tul.Position
end
return P
