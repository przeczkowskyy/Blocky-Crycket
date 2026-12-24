--!native
--!optimize 2
-- Taras nad starym miastem o zachodzie słońca (arkusz Zero Hour). Każdy element ma dwie barwy: zwykłą i zatrzymanego czasu.
-- `ustaw(stop, start)`: promienie w studach od piłki; pierwszy zatrzymuje świat, drugi oddaje mu kolory.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local S0 = require(script.Parent.Siatki)
local los, gladko, mix, E = L.los, L.gladko, L.mix, S0.E
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, pi, min, max = math.sin, math.cos, math.pi, math.min, math.max
local TAU = 2 * pi
local S = {}
S.__index = S
local GLAD, NEON = Enum.Material.SmoothPlastic, Enum.Material.Neon
S.DALEKO = 130 -- promień, przy którym zmieniło się już wszystko
local MGLA_N, MGLA_P = RGB(238, 188, 166), RGB(24, 74, 82)

function S.nowa(dom, zrodlo)
	local s = setmetatable({ el = {}, rp = -1, rk = -1, A = zrodlo * V3(1, 0, 1) }, S)
	local function wpisz(p, nat, pap, poz, dal)
		p.Color = nat
		-- dalekie plany zmieniają się po boisku, ale zanim fala dojdzie do DALEKO
		table.insert(s.el, { p = p, n = nat, q = pap, a = min(60, 0.75 * ((poz - zrodlo) * V3(1, 0, 1)).Magnitude) + (dal or 0), k = 0 })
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
	local function zamglij(c, m, z) return c:Lerp(m, gladko(20, 190, -z) * 0.72 + 0.05) end

	-- NIEBO: żywa siatka, każdy wierzchołek ma dwie barwy
	do
		local em, A, R, r = AssetService:CreateEditableMesh(), 36, 20, 230
		L.naroza(em, r)
		local v, k = {}, {}
		s.niebo = {}
		for j = 0, A do
			v[j], k[j] = {}, {}
			local f = pi + pi * j / A
			for i = 0, R do
				local x = i / R
				v[j][i] = em:AddVertex(V3(cos(f) * r, mix(-60, 190, x), sin(f) * r))
				local n = RGB(252, 190, 122):Lerp(RGB(238, 158, 140), gladko(0.25, 0.41, x)):Lerp(RGB(170, 136, 176), gladko(0.36, 0.60, x)):Lerp(RGB(112, 102, 158), gladko(0.55, 0.9, x))
				local p = RGB(44, 116, 120):Lerp(RGB(16, 66, 76), gladko(0.24, 0.50, x)):Lerp(RGB(8, 36, 46), gladko(0.45, 0.8, x))
				k[j][i] = em:AddColor(E(n), 1)
				table.insert(s.niebo, { k[j][i], E(n), E(p) })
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
	-- POSADZKA: żywa siatka, fala czasu biegnie po niej wierzchołek po wierzchołku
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
				local slo = gladko(-24, 22, p.X + 0.6 * p.Z) -- cieplej od strony słońca
				local n = RGB(206, 178, 188):Lerp(RGB(244, 212, 190), slo):Lerp(RGB(196, 168, 182), 0.35 * h + 0.20 * los(i * 40 + j, 3))
				local q = RGB(36, 88, 94):Lerp(RGB(24, 66, 74), 0.6 * h + 0.25 * los(i * 40 + j, 4))
				k[i][j] = em:AddColor(n, 1)
				table.insert(s.podl, { k[i][j], n, q, (p - s.A).Magnitude })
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
	-- fugi, linia pola przed bramką, balustrada na skraju tarasu
	local FN, FP = RGB(178, 150, 164), RGB(18, 54, 62)
	for i = -7, 7 do b(V3(0.07, 0.02, 32), FN, FP, CF(i * 6 + 1.5, 0.004, -1)) end
	for i = -2, 2 do b(V3(92, 0.02, 0.07), FN, FP, CF(0, 0.004, i * 6 - 1)) end
	local BR = CFrame.fromMatrix(V3(13.5, 0, -7.5), V3(0.78, 0, 0.626).Unit, Vector3.yAxis)
	b(V3(21, 0.02, 0.26), RGB(255, 246, 238), RGB(120, 176, 176), BR * CF(0, 0.012, 0))
	for i = 0, 27 do
		local f = (i + 0.5) / 28 * pi
		b(V3(10.5 * pi / 28 * 1.03, 0.02, 0.26), RGB(255, 246, 238), RGB(120, 176, 176), BR * CF(cos(f) * 10.5, 0.016, sin(f) * 10.5) * CFrame.Angles(0, pi / 2 - f, 0))
	end
	for i = -8, 8 do
		b(V3(5.94, 1.5, 0.9), RGB(224, 192, 190), RGB(28, 74, 82), CF(i * 6, 0.75, -17.2))
		b(V3(5.98, 0.3, 1.3), RGB(250, 220, 200), RGB(42, 98, 104), CF(i * 6, 1.62, -17.2))
		b(V3(0.7, 2.3, 1.2), RGB(210, 178, 182), RGB(22, 62, 70), CF(i * 6 + 3, 1.15, -17.2))
		b(V3(0.9, 0.9, 0.9), RGB(252, 214, 186), RGB(44, 100, 106), CF(i * 6 + 3, 2.65, -17.2), Enum.PartType.Ball)
	end

	-- SŁOŃCE nisko nad miastem
	do
		local em = S0.nowa(2.6)
		local P, KR = { 0, 0.6, 0.985, 1.02, 1.25, 1.7, 2.5 }, { 1, 1, 1, 0.42, 0.24, 0.10, 0 }
		local v, k = {}, {}
		for i, r in P do
			v[i], k[i] = {}, em:AddColor(Color3.new(1, 1, 1), KR[i])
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
		m.Name, m.Size, m.CFrame, m.Parent = "Slonce", m.Size * 11, CF(-20, 21, -200), dom
		wpisz(m, E(RGB(255, 232, 170)), E(RGB(74, 150, 152)), V3(0, 0, -200), 10)
	end

	-- CHMURY: gładkie kule złożone w kłęby, z góry jasne, od spodu lila
	local kula
	do
		local em = S0.nowa(1.05)
		local v, k, A, N = {}, {}, 12, 20
		for i = 0, A do
			v[i], k[i] = {}, {}
			for j = 0, N - 1 do
				local a, f = pi * i / A, j / N * TAU
				local p = V3(sin(a) * cos(f), cos(a), sin(a) * sin(f))
				v[i][j] = em:AddVertex(p)
				local x = gladko(-0.75, 0.75, p.Y + 0.25 * p.X)
				k[i][j] = em:AddColor(Color3.new(mix(0.86, 1, x), mix(0.78, 1, x), mix(0.88, 1, x)), 1)
			end
		end
		for i = 0, A - 1 do
			for j = 0, N - 1 do
				local q = (j + 1) % N
				em:SetFaceColors(em:AddTriangle(v[i][j], v[i][q], v[i + 1][j]), { k[i][j], k[i][q], k[i + 1][j] })
				em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][q], v[i + 1][q]), { k[i + 1][j], k[i][q], k[i + 1][q] })
			end
		end
		kula = L.czesc(em, NEON, 0)
	end
	for i, d in { { -92, 58, -178, 15 }, { 66, 66, -182, 18 }, { 118, 44, -170, 13 }, { 20, 84, -190, 11 }, { -40, 40, -186, 8 }, { -130, 34, -176, 12 } } do
		for q = 1, 7 do
			local a, c, e = los(i * 9 + q, 61), los(i * 9 + q, 62), los(i * 9 + q, 63)
			local m = kula:Clone()
			local r = d[4] * (0.42 + 0.55 * a) * (1 - 0.09 * math.abs(q - 4))
			m.Name, m.Size = "Chmura", kula.Size * V3(r * 1.35, r * 0.72, r * 0.6)
			m.CFrame, m.Parent = CF(d[1] + (q - 4) * d[4] * 0.62, d[2] + (c - 0.4) * d[4] * 0.55, d[3] + 6 * e), dom
			wpisz(m, E(RGB(250, 212, 160):Lerp(RGB(238, 186, 152), a)), E(RGB(28, 88, 96):Lerp(RGB(18, 64, 74), a)), V3(d[1], 0, d[3]), 6)
		end
	end
	for i = 1, 30 do -- obłoki między domami, poniżej tarasu
		local a, c, e = los(i, 81), los(i, 82), los(i, 83)
		local z = -30 - 80 * c
		local m = kula:Clone()
		local r = 5 + 5 * a
		m.Name, m.Size = "Oblok", kula.Size * V3(r * 1.5, r * 0.62, r)
		m.CFrame, m.Parent = CF((i - 15.5) * 5.4 * (1 + 0.6 * c) + 5 * e, -4.6 - 0.02 * z * (0.3 + c), z), dom
		wpisz(m, E(zamglij(RGB(232, 182, 158), RGB(240, 186, 150), z)), E(zamglij(RGB(44, 106, 112), MGLA_P, z)), V3(0, 0, z), 0)
	end
	kula:Destroy()

	-- MIASTO: kopuły na bębnach i smukłe wieże
	local function stozek() -- dach wieży, promień 1, wysokość 1
		local em = S0.nowa(1.2)
		local n = 14
		for j = 0, n - 1 do
			local a, c = V3(cos(j / n * TAU), 0, sin(j / n * TAU)), V3(cos((j + 1) / n * TAU), 0, sin((j + 1) / n * TAU))
			local t = 0.78 + 0.22 * max(0, (a + c).Unit:Dot(V3(-0.7, 0, 0.7)))
			S0.troj(em, a, c, V3(0, 1, 0), a + c + V3(0, 0.4, 0), Color3.new(t, t, t))
		end
		return L.czesc(em, GLAD, 0)
	end
	local wzS = stozek()
	local DN = { RGB(112, 110, 150), RGB(146, 116, 150), RGB(98, 116, 148) }
	local MN, MP, DP = RGB(238, 198, 178), RGB(30, 80, 88), RGB(16, 52, 60)
	local WALEC = CFrame.Angles(0, 0, pi / 2)
	local function kol(c, m, z) return zamglij(c, m, z) end
	for i, d in { { 31, -66, 9.5, 1 }, { -30, -78, 7.5, 1 }, { 3, -104, 7, 1 }, { 62, -84, 8, 1 }, { -66, -92, 9, 1 } } do -- katedry
		local x, z, r = d[1], d[2], d[3]
		local y = -8 + 0.03 * -z
		b(V3(r * 2.9, r * 1.1, r * 2.2), kol(MN, MGLA_N, z), kol(MP, MGLA_P, z), CF(x, y + r * 0.55, z))
		b(V3(r * 3.05, r * 0.12, r * 2.35), kol(RGB(255, 222, 196), MGLA_N, z), kol(RGB(44, 104, 110), MGLA_P, z), CF(x, y + r * 1.12, z))
		b(V3(r * 0.62, r * 1.7, r * 1.7), kol(MN, MGLA_N, z), kol(MP, MGLA_P, z), CF(x, y + r * 1.45, z) * WALEC, Enum.PartType.Cylinder)
		b(V3(r * 0.10, r * 1.92, r * 1.92), kol(RGB(255, 222, 196), MGLA_N, z), kol(RGB(44, 104, 110), MGLA_P, z), CF(x, y + r * 1.78, z) * WALEC, Enum.PartType.Cylinder)
		b(V3(r, r, r) * 1.76, kol(DN[i % 3 + 1], MGLA_N, z), kol(DP, MGLA_P, z), CF(x, y + r * 1.86, z), Enum.PartType.Ball)
		b(V3(r * 0.34, r * 0.30, r * 0.30), kol(RGB(255, 222, 196), MGLA_N, z), kol(MP, MGLA_P, z), CF(x, y + r * 2.80, z) * WALEC, Enum.PartType.Cylinder)
		for q = -3, 3 do b(V3(r * 0.13, r * 0.34, 0.2), kol(RGB(170, 122, 136), MGLA_N, z), kol(DP, MGLA_P, z), CF(x + q * r * 0.23, y + r * 1.46, z + r * 0.86 * cos(q * 0.27))) end
		local m = wzS:Clone()
		m.Name, m.Size, m.CFrame, m.Parent = "Dach", m.Size * V3(r * 0.2, r * 0.62, r * 0.2), CF(x, y + r * 2.95, z), dom
		wpisz(m, kol(RGB(246, 196, 120), MGLA_N, z), kol(MP, MGLA_P, z), V3(x, 0, z))
	end
	for i = 1, 26 do -- wieże i domy
		local a, c, e = los(i, 91), los(i, 92), los(i, 93)
		local z = -40 - 74 * c
		local x = (i - 13.5) * 6.4 * (0.8 + 0.5 * c) + 5 * (a - 0.5)
		local r, h = 1.5 + 1.1 * e, 7 + 9 * a + 0.045 * -z
		local y = -9 + 0.03 * -z
		local wieza = i % 3 ~= 0
		if wieza then
			b(V3(h, r * 2, r * 2), kol(MN, MGLA_N, z), kol(MP, MGLA_P, z), CF(x, y + h / 2, z) * WALEC, Enum.PartType.Cylinder)
			b(V3(0.5, r * 2.5, r * 2.5), kol(RGB(255, 222, 196), MGLA_N, z), kol(RGB(44, 104, 110), MGLA_P, z), CF(x, y + h, z) * WALEC, Enum.PartType.Cylinder)
			b(V3(r * 0.5, h * 0.16, 0.2), kol(RGB(170, 122, 136), MGLA_N, z), kol(DP, MGLA_P, z), CF(x, y + h * 0.84, z + r))
			local m = wzS:Clone()
			m.Name, m.Size, m.CFrame, m.Parent = "Dach", m.Size * V3(r * 1.25, r * 2.6, r * 1.25), CF(x, y + h + 0.25, z), dom
			wpisz(m, kol(DN[i % 3 + 1], MGLA_N, z), kol(DP, MGLA_P, z), V3(x, 0, z))
		else
			b(V3(r * 4.4, h * 0.62, r * 3), kol(RGB(232, 190, 176), MGLA_N, z), kol(MP, MGLA_P, z), CF(x, y + h * 0.31, z))
			b(V3(r * 3.4, r * 3.4, r * 3), kol(DN[i % 2 + 1], MGLA_N, z), kol(DP, MGLA_P, z), CF(x, y + h * 0.62, z) * CFrame.Angles(0, 0, pi / 4))
			for q = -1, 1 do b(V3(r * 0.5, h * 0.12, 0.2), kol(RGB(170, 122, 136), MGLA_N, z), kol(DP, MGLA_P, z), CF(x + q * r * 1.3, y + h * 0.44, z + r * 1.52)) end
		end
	end
	wzS:Destroy()
	-- mgła między planami
	for i, d in { { -24, 11, 0.62 }, { -58, 14, 0.55 }, { -96, 18, 0.55 }, { -136, 24, 0.55 } } do
		local em = S0.nowa(200)
		local P = { { -30, 1 }, { -4, 1 }, { d[2] * 0.25 - 3, 0.72 }, { d[2] * 0.6 - 3, 0.26 }, { d[2], 0 } }
		local w, k = {}, {}
		for q, p in P do
			w[q] = { em:AddVertex(V3(-190, p[1], 0)), em:AddVertex(V3(190, p[1], 0)) }
			k[q] = em:AddColor(Color3.new(1, 1, 1), p[2] * d[3])
		end
		for q = 1, #P - 1 do
			em:SetFaceColors(em:AddTriangle(w[q][1], w[q][2], w[q + 1][1]), { k[q], k[q], k[q + 1] })
			em:SetFaceColors(em:AddTriangle(w[q + 1][1], w[q][2], w[q + 1][2]), { k[q + 1], k[q], k[q + 1] })
		end
		local m = S0.gotowa(em, 0.02, true)
		m.Name, m.CFrame, m.Parent = "Mgla" .. i, CF(0, -3, d[1]), dom
		wpisz(m, E(RGB(244, 186, 146)), E(RGB(30, 90, 98)), V3(0, 0, d[1]), 4)
	end
	return s
end

-- 0 = zwykły świat, 1 = zatrzymany czas
local function stan(a, rp, rk, m) return gladko(-m, m, rp - a) * (1 - gladko(-m, m, rk - a)) end
function S:stan(p) -- dla liści i ptaków
	return stan(((p - self.A) * V3(1, 0, 1)).Magnitude, self.rp, self.rk, 3)
end
function S:ustaw(rp, rk)
	if rp == self.rp and rk == self.rk then return end
	self.rp, self.rk = rp, rk
	for _, e in self.el do
		local k = stan(e.a, rp, rk, 7)
		if k ~= e.k then
			e.k = k
			e.p.Color = e.n:Lerp(e.q, k)
		end
	end
	local emP = self.emP
	local BRZEG = RGB(255, 232, 170)
	local function brzeg(r, a)
		local x = (r - a) / 1.7
		return if x > -3 and x < 3 then 0.85 * math.exp(-(x - 0.3) ^ 2) * min(1, max(0, r) / 3) * (1 - gladko(20, 46, r)) else 0
	end
	for _, d in self.podl do
		local k = stan(d[4], rp, rk, 1.2)
		local mk = max(brzeg(rp, d[4]), brzeg(rk, d[4])) -- złota obręcz na czole fali
		local st = k * 1000 // 1 + 2000 * (mk * 100 // 1)
		if st ~= d[5] then
			d[5] = st
			emP:SetColor(d[1], d[2]:Lerp(d[3], k):Lerp(BRZEG, mk))
		end
	end
	local kn = gladko(30, 100, rp) * (1 - gladko(30, 100, rk))
	if kn ~= self.kn then
		self.kn = kn
		for _, d in self.niebo do self.emN:SetColor(d[1], d[2]:Lerp(d[3], kn)) end
	end
end
return S
