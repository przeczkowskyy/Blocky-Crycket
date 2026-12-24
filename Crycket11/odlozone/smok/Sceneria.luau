--!native
--!optimize 2
-- Boisko na dachu nad starym miastem (arkusz Inkborn Dragon). Każdy element ma dwie barwy: zwykłą i papierową.
-- `ustaw(papier, kolor)`: papier rozlewa się od piłki, a kolory wracają od bramki; oba to promienie w studach.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local S0 = require(script.Parent.SiatkiStrzalu)
local U = require(script.Parent.Uklad)
local los, gladko, mix, E = L.los, L.gladko, L.mix, S0.E
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, pi, min, max = math.sin, math.cos, math.pi, math.min, math.max
local TAU = 2 * pi
local S = {}
S.__index = S
local GLAD, NEON = Enum.Material.SmoothPlastic, Enum.Material.Neon
S.DALEKO = 130 -- promień, przy którym zmieniło się już wszystko
local MGLA_N, MGLA_P = RGB(236, 226, 222), RGB(236, 226, 206)

S.LUSTRO = false -- posadzka jest matowa: odbicia pod nią i tak nie widać
function S.odbij(cf)
	local x, y, z, a, b, c, d, e, f, g, h, i = cf:GetComponents()
	return CF(x, -y, z, a, -b, c, -d, e, -f, g, -h, i)
end
-- Zwraca folder. Żywy obiekt (jego barwy zmienia w ruchu Strzal.luau) zostaje w `S.zywa`.
function S.nowa()
	local dom, zrodlo, bramka = Instance.new("Folder"), U.B0, U.T
	local s = setmetatable({ el = {}, rp = -1, rk = -1, A = zrodlo, B = bramka }, S)
	local function wpisz(p, nat, pap, poz, dal)
		p.Color = nat
		-- dalekie plany zmieniają się po boisku, ale zanim fala dojdzie do DALEKO
		local function od(q) return min(S.DALEKO - 22, ((poz - q) * V3(1, 0, 1)).Magnitude) + (dal or 0) end
		table.insert(s.el, { p = p, n = nat, q = pap, a = od(zrodlo), b = od(bramka), k = 0 })
		return p
	end
	local function b(rozm, nat, pap, cf, ksztalt)
		local p = Instance.new("Part")
		p.Size, p.Material, p.CFrame = rozm, GLAD, cf
		if ksztalt then p.Shape = ksztalt end
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = dom
		return wpisz(p, nat, pap, cf.Position)
	end
	local function zamglij(c, m, z) return c:Lerp(m, gladko(20, 210, -z) * 0.75 + 0.05) end

	-- NIEBO: żywa siatka, każdy wierzchołek ma dwie barwy
	do
		local em, A, R, r = AssetService:CreateEditableMesh(), 36, 18, 230
		L.naroza(em, r)
		local v, k = {}, {}
		s.niebo = {}
		for j = 0, A do
			v[j], k[j] = {}, {}
			local f = pi + pi * j / A
			for i = 0, R do
				local x = i / R
				v[j][i] = em:AddVertex(V3(cos(f) * r, mix(-60, 190, x), sin(f) * r))
				local plam = 0.5 + 0.5 * sin(f * 9 + 2 * sin(x * 13)) * cos(x * 17 + 3 * sin(f * 5)) -- przetarcia papieru
				local n = E(RGB(240, 218, 204):Lerp(RGB(126, 172, 226), gladko(0.24, 0.74, x)))
				local p = E(RGB(228, 215, 190):Lerp(RGB(184, 170, 146), 0.60 * plam * gladko(0.2, 0.6, x) + 0.30 * gladko(0.4, 1, x)))
				k[j][i] = em:AddColor(n, 1)
				table.insert(s.niebo, { k[j][i], n, p })
			end
		end
		for j = 0, A - 1 do
			for i = 0, R - 1 do
				em:SetFaceColors(em:AddTriangle(v[j][i], v[j + 1][i], v[j][i + 1]), { k[j][i], k[j + 1][i], k[j][i + 1] })
				em:SetFaceColors(em:AddTriangle(v[j + 1][i], v[j + 1][i + 1], v[j][i + 1]), { k[j + 1][i], k[j + 1][i + 1], k[j][i + 1] })
			end
		end
		s.emN = L.zywa(em)
		local m = L.czesc(s.emN, NEON, 0, true)
		m.Name, m.DoubleSided, m.Parent = "Niebo", true, dom
	end
	-- POSADZKA: żywa siatka, farba rozlewa się po niej wierzchołek po wierzchołku
	do
		local em = AssetService:CreateEditableMesh()
		local X0, X1, Z0, Z1, K = -46, 46, -17, 15, 1.15
		L.naroza(em, 48)
		local nx, nz = math.ceil((X1 - X0) / K), math.ceil((Z1 - Z0) / K)
		local v, k = {}, {}
		s.podl = {}
		for i = 0, nx do
			v[i], k[i] = {}, {}
			for j = 0, nz do
				local p = V3(X0 + (X1 - X0) * i / nx, 0, Z0 + (Z1 - Z0) * j / nz)
				v[i][j] = em:AddVertex(p)
				local h = 0.5 + 0.5 * sin(p.X * 0.31 + 2 * sin(p.Z * 0.23)) * cos(p.Z * 0.41 + sin(p.X * 0.17))
				local n = RGB(226, 212, 206):Lerp(RGB(206, 192, 190), 0.55 * h + 0.25 * los(i * 40 + j, 3))
				local q = RGB(240, 229, 208):Lerp(RGB(222, 210, 188), 0.55 * h + 0.25 * los(i * 40 + j, 4))
				k[i][j] = em:AddColor(n, 1)
				local szum = 2.6 * (los(i * 40 + j, 5) - 0.5) + 2.2 * sin(p.X * 0.6 + p.Z * 0.4)
				table.insert(s.podl, { k[i][j], n, q, (p - zrodlo * V3(1, 0, 1)).Magnitude + szum, (p - bramka * V3(1, 0, 1)).Magnitude + szum })
			end
		end
		for i = 0, nx - 1 do
			for j = 0, nz - 1 do
				em:SetFaceColors(em:AddTriangle(v[i][j], v[i][j + 1], v[i + 1][j]), { k[i][j], k[i][j + 1], k[i + 1][j] })
				em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][j + 1], v[i + 1][j + 1]), { k[i + 1][j], k[i][j + 1], k[i + 1][j + 1] })
			end
		end
		s.emP = L.zywa(em)
		local m = L.czesc(s.emP, GLAD, 0, true)
		m.Name, m.Parent = "Posadzka", dom
	end
	-- fugi, linia pola przed bramką, murek na skraju dachu
	for i = -7, 7 do b(V3(0.07, 0.02, 32), RGB(184, 168, 166), RGB(204, 191, 168), CF(i * 6 + 1.5, 0.004, -1)) end
	for i = -2, 2 do b(V3(92, 0.02, 0.07), RGB(184, 168, 166), RGB(204, 191, 168), CF(0, 0.004, i * 6 - 1)) end
	local BR = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Vector3.yAxis)
	b(V3(21, 0.02, 0.26), RGB(255, 252, 248), RGB(252, 246, 234), BR * CF(0, 0.012, 0))
	for i = 0, 27 do
		local f = (i + 0.5) / 28 * pi
		b(V3(10.5 * pi / 28 * 1.03, 0.02, 0.26), RGB(255, 252, 248), RGB(252, 246, 234), BR * CF(cos(f) * 10.5, 0.016, sin(f) * 10.5) * CFrame.Angles(0, pi / 2 - f, 0))
	end
	for i = -8, 8 do
		b(V3(5.94, 1.5, 0.9), RGB(206, 190, 184), RGB(222, 211, 191), CF(i * 6, 0.75, -17.2))
		b(V3(5.98, 0.3, 1.3), RGB(226, 212, 204), RGB(236, 226, 206), CF(i * 6, 1.62, -17.2))
		b(V3(0.7, 2.3, 1.2), RGB(196, 178, 172), RGB(208, 196, 176), CF(i * 6 + 3, 1.15, -17.2))
	end

	-- SŁOŃCE: gładka tarcza bez promieni; pętla smoka obejmuje je w kadrze
	do
		local em = S0.nowa(1.6)
		local P, KR = { 0, 0.6, 0.985, 1.0, 1.02, 1.25, 1.55 }, { 1, 1, 1, 0.9, 0.34, 0.12, 0 }
		local v, k = {}, {}
		for i, r in P do
			v[i], k[i] = {}, em:AddColor(E(RGB(255, 246, 222)), KR[i])
			for j = 0, 71 do v[i][j] = em:AddVertex(V3(cos(j / 72 * TAU) * r, sin(j / 72 * TAU) * r, 0)) end
		end
		for i = 1, #P - 1 do
			for j = 0, 71 do
				local q = (j + 1) % 72
				em:SetFaceColors(em:AddTriangle(v[i][j], v[i + 1][j], v[i][q]), { k[i], k[i + 1], k[i] })
				em:SetFaceColors(em:AddTriangle(v[i][q], v[i + 1][j], v[i + 1][q]), { k[i], k[i + 1], k[i + 1] })
			end
		end
		local m = S0.gotowa(em, 0.02, true)
		m.Name, m.Size, m.CFrame, m.Parent = "Slonce", m.Size * 13, CF(9, 37, -190), dom
	end

	-- GÓRY: płaskie sylwety; w dół rozpływają się w mgle
	local function pasmo(z, wys, ziarno, nat, pap, dol)
		local em = S0.nowa(210)
		local n = 110
		local kg, km, kd = em:AddColor(E(RGB(210, 210, 210)), 1), em:AddColor(E(RGB(244, 244, 244)), 1), em:AddColor(E(RGB(255, 255, 255)), 0)
		local pop
		for i = 0, n do
			local x = -200 + 400 * i / n
			local h = 0
			for q = 1, 4 do h += (0.55 ^ q) * (sin(x * 0.012 * 1.9 ^ q + ziarno * q * 1.7) + 0.5 * math.abs(sin(x * 0.021 * 1.8 ^ q + ziarno * 3))) end
			h = wys * (0.62 + 0.42 * h) + 0.9 * (los(i, ziarno) - 0.5)
			local a, m, d = em:AddVertex(V3(x, h, 0)), em:AddVertex(V3(x, h * 0.45 + dol * 0.55, 0)), em:AddVertex(V3(x, dol, 0))
			if pop then
				em:SetFaceColors(em:AddTriangle(pop[1], pop[2], a), { kg, km, kg })
				em:SetFaceColors(em:AddTriangle(a, pop[2], m), { kg, km, km })
				em:SetFaceColors(em:AddTriangle(pop[2], pop[3], m), { km, kd, km })
				em:SetFaceColors(em:AddTriangle(m, pop[3], d), { km, kd, kd })
			end
			pop = { a, m, d }
		end
		local p = S0.gotowa(em, 0.02, true)
		p.Name, p.CFrame, p.Parent = "Gory", CF(0, 0, z), dom
		wpisz(p, nat, pap, V3(0, 0, z), if z < -150 then 12 else 6)
	end
	pasmo(-185, 40, 1.3, RGB(196, 208, 226), RGB(212, 204, 188), 2)
	pasmo(-150, 26, 2.9, RGB(160, 180, 204), RGB(182, 174, 160), -2)
	pasmo(-115, 13, 4.4, RGB(140, 164, 168), RGB(156, 149, 138), -8)

	-- MIASTO: domy z podgiętymi dachami i korony drzew, im dalej, tym bledsze
	local function dach()
		local em = S0.nowa(1.4)
		local PR = { { 1.18, 0.05 }, { 1.0, 0.11 }, { 0.78, 0.22 }, { 0.56, 0.38 }, { 0.36, 0.60 }, { 0.30, 0.68 } } -- pół boku, wysokość
		local v, n = {}, 32
		local function pt(i, j)
			local f = j / n * 4
			local bok, x = f // 1, (f % 1) * 2 - 1
			local a, h = PR[i][1], PR[i][2]
			local nar = math.abs(x) ^ 5 * (if i <= 2 then 0.13 else 0.05 / i) -- narożniki uniesione
			local q = V3(x * a, h + nar, a)
			return CFrame.Angles(0, bok * pi / 2, 0) * q
		end
		for i = 1, #PR do
			v[i] = {}
			for j = 0, n - 1 do v[i][j] = em:AddVertex(pt(i, j)) end
		end
		for i = 1, #PR - 1 do
			for j = 0, n - 1 do
				local q = (j + 1) % n
				local t = if i == 1 then 1.0 elseif j % 2 == 0 then 0.94 else 0.82 -- dachówki w pasy
				local c = em:AddColor(Color3.new(t, t, t), 1)
				em:SetFaceColors(em:AddTriangle(v[i][j], v[i][q], v[i + 1][j]), { c, c, c })
				em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][q], v[i + 1][q]), { c, c, c })
			end
		end
		local g, sp = em:AddColor(Color3.new(0.9, 0.9, 0.9), 1), em:AddColor(Color3.new(0.45, 0.42, 0.42), 1)
		local c1, c2 = em:AddVertex(V3(0, PR[#PR][2], 0)), em:AddVertex(V3(0, 0.1, 0))
		for j = 0, n - 1 do
			local q = (j + 1) % n
			em:SetFaceColors(em:AddTriangle(v[#PR][j], v[#PR][q], c1), { g, g, g })
			em:SetFaceColors(em:AddTriangle(v[1][q], v[1][j], c2), { sp, sp, sp })
		end
		local m = L.czesc(em, GLAD, 0)
		m.DoubleSided = true
		return m
	end
	local wzD = dach()
	for i, d in {
		{ -33, -46, 5.2, 24, 2 }, { -19, -62, 5.6, -14, 2 }, { -48, -72, 7.5, 10, 3 }, { -4, -82, 5.5, 30, 2 }, { 13, -58, 5.0, -20, 2 }, { 27, -76, 7.0, 16, 3 },
		{ 38, -44, 5.4, -28, 2 }, { 54, -66, 7.2, 8, 2 }, { -70, -56, 7.0, -18, 2 }, { 72, -88, 9, 22, 3 }, { -28, -98, 7, 12, 2 }, { 10, -104, 7.5, -8, 3 },
	} do
		local x, z, r, kat, pietra = d[1], d[2], d[3], d[4], d[5]
		local y = -5.5 - 2.5 * los(i, 71) + 0.02 * -z
		local dn, dp = if i % 3 == 0 then RGB(146, 104, 96) elseif i % 3 == 1 then RGB(98, 114, 140) else RGB(112, 104, 128), RGB(132, 126, 118)
		for q = 1, pietra do
			local sk = r * (1 - 0.24 * (q - 1))
			local cf = CF(x, y, z) * CFrame.Angles(0, math.rad(kat), 0)
			b(V3(sk * 1.5, sk * 0.86, sk * 1.5), zamglij(RGB(232, 212, 190), MGLA_N, z), zamglij(RGB(216, 206, 186), MGLA_P, z), cf * CF(0, sk * 0.43, 0))
			for w = -1, 1 do
				b(V3(sk * 0.22, sk * 0.34, 0.1), zamglij(RGB(120, 84, 74), MGLA_N, z), zamglij(RGB(140, 132, 120), MGLA_P, z), cf * CF(w * sk * 0.46, sk * 0.46, sk * 0.76))
			end
			local m = wzD:Clone()
			m.Name, m.Size, m.CFrame, m.Parent = "Dach", m.Size * sk, cf * CF(0, sk * 0.80, 0), dom
			wpisz(m, zamglij(dn, MGLA_N, z), zamglij(dp, MGLA_P, z), V3(x, 0, z))
			y += sk * 1.28
		end
	end
	wzD:Destroy()
	for i = 1, 26 do
		local a, c, d = los(i, 81), los(i, 82), los(i, 83)
		local z = -26 - 62 * c
		local x = (i - 13.5) * 5.6 + 6 * (a - 0.5)
		local nat = ({ RGB(136, 168, 104), RGB(222, 104, 66), RGB(120, 156, 110), RGB(236, 152, 82), RGB(158, 182, 116) })[i % 5 + 1]
		local r = 2.6 + 2.4 * d
		for q = 1, 5 do
			local e, f = los(i * 7 + q, 84), los(i * 7 + q, 85)
			local rr = r * (0.55 + 0.45 * e)
			local t = 0.84 + 0.10 * q / 5 + 0.10 * f
			b(V3(rr, rr, rr) * 1.7, zamglij(Color3.new(min(1, nat.R * t), min(1, nat.G * t), min(1, nat.B * t)), MGLA_N, z), zamglij(RGB(150, 144, 132):Lerp(RGB(184, 176, 160), f), MGLA_P, z),
				CF(x + (e - 0.5) * r * 2.2, -4.5 + 0.03 * -z + q * 0.55 * r * 0.5 + d * 2, z + (f - 0.5) * r * 1.6), Enum.PartType.Ball)
		end
	end
	-- mgła między planami
	for i, d in { { -24, 13, 0.80 }, { -54, 15, 0.62 }, { -92, 20, 0.60 }, { -130, 26, 0.55 } } do
		local em = S0.nowa(200)
		local P = { { -30, 1 }, { -4, 1 }, { d[2] * 0.25 - 3, 0.72 }, { d[2] * 0.6 - 3, 0.26 }, { d[2], 0 } }
		local w, k = {}, {}
		for q, p in P do
			w[q] = { em:AddVertex(V3(-190, p[1], 0)), em:AddVertex(V3(190, p[1], 0)) }
			k[q] = em:AddColor(E(RGB(252, 252, 252)), p[2] * d[3])
		end
		for q = 1, #P - 1 do
			em:SetFaceColors(em:AddTriangle(w[q][1], w[q][2], w[q + 1][1]), { k[q], k[q], k[q + 1] })
			em:SetFaceColors(em:AddTriangle(w[q + 1][1], w[q][2], w[q + 1][2]), { k[q + 1], k[q], k[q + 1] })
		end
		local m = S0.gotowa(em, 0.02, true)
		m.Name, m.CFrame, m.Parent = "Mgla" .. i, CF(0, -3, d[1]), dom
		wpisz(m, RGB(252, 238, 230), RGB(246, 235, 214), V3(0, 0, d[1]), 4)
	end
	S.zywa = s
	return dom
end

-- 0 = zwykły świat, 1 = papier. Czoło fali jest miękkie, a na posadzce zostawia mokry, ciemniejszy brzeg.
local function stan(a, b, rp, rk, m) return gladko(-m, m, rp - a) * (1 - gladko(-m, m, rk - b)) end
function S:ustaw(rp, rk)
	if rp == self.rp and rk == self.rk then return end
	self.rp, self.rk = rp, rk
	for _, e in self.el do
		local k = stan(e.a, e.b, rp, rk, 7)
		if k ~= e.k then
			e.k = k
			e.p.Color = e.n:Lerp(e.q, k)
		end
	end
	local emP = self.emP
	local MOKRY = RGB(92, 86, 88)
	for _, d in self.podl do
		local k = stan(d[4], d[5], rp, rk, 1.6)
		local x = (rp - d[4]) / 2.4
		local mk = if k > 0 and x < 3 then 0.55 * math.exp(-(x - 0.3) ^ 2) * min(1, rp / 3) else 0
		local st = k * 1000 // 1 + 2000 * (mk * 100 // 1)
		if st ~= d[6] then
			d[6] = st
			emP:SetColor(d[1], d[2]:Lerp(d[3], k):Lerp(MOKRY, mk))
		end
	end
	local kn = gladko(40, S.DALEKO - 5, rp) * (1 - gladko(40, S.DALEKO - 5, rk))
	if kn ~= self.kn then
		self.kn = kn
		for _, d in self.niebo do self.emN:SetColor(d[1], d[2]:Lerp(d[3], kn)) end
	end
end
return S
