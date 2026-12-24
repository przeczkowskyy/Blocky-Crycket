-- Cukierkowa arena w niebie (arkusz Pawła „Sonic Fracture”): lśniąca posadzka, wyspy, lizaki, łuki i gwiazdy. Nieruchoma.
-- Odbicia w posadzce to lustrzane kopie pod półprzezroczystą podłogą.
local S0 = require(script.Parent.Siatki)
local L = require(script.Parent.Klocki)
local los = L.los
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, pi, rad = math.sin, math.cos, math.pi, math.rad
local S = {}
local NEON, GLAD = Enum.Material.Neon, Enum.Material.SmoothPlastic
local KULA, WALEC = Enum.PartType.Ball, Enum.PartType.Cylinder

function S.nowa()
	local dom = Instance.new("Folder")
	local function odbij(cf)
		local x, y, z, a, b, c, d, e, f, g, h, i = cf:GetComponents()
		return CF(x, -y, z, a, -b, c, -d, e, -f, g, -h, i)
	end
	local function b(rozm, kolor, cf, ksz, mat, siatka, sam)
		for q = 1, if sam then 1 else 2 do
			local p = Instance.new("Part")
			p.Size, p.Color, p.Material = rozm, kolor, mat or GLAD
			p.CFrame = if q == 1 then cf else odbij(cf)
			if ksz then p.Shape = ksz end
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
			p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
			if siatka then
				local m = Instance.new("SpecialMesh")
				m.MeshType, m.Scale, m.Parent = Enum.MeshType.Sphere, siatka, p
			end
			p.Parent = dom
		end
	end
	local G, SR, H = RGB(58, 74, 190), RGB(122, 104, 226), RGB(246, 156, 230)
	local niebo = S0.niebo(230, -230, 230, { { 0, G }, { 0.30, RGB(84, 88, 210) }, { 0.42, SR }, { 0.5, H }, { 0.58, SR }, { 0.70, RGB(84, 88, 210) }, { 1, G } })
	niebo.Name, niebo.CFrame, niebo.Parent = "Niebo", CF(), dom
	-- posadzka: szkło nad odbiciem i świecące fugi
	local pod = Instance.new("Part")
	pod.Name, pod.Anchored, pod.CanCollide, pod.CastShadow, pod.Material = "Posadzka", true, false, false, GLAD
	pod.Size, pod.Color, pod.Transparency, pod.CFrame, pod.Parent = V3(440, 0.2, 440), RGB(88, 72, 178), 0.38, CF(0, -0.1, 0), dom
	for i = -14, 14 do
		for q = 0, 1 do
			local p = Instance.new("Part")
			p.Name, p.Anchored, p.CanCollide, p.CastShadow, p.Material = "Fuga", true, false, false, NEON
			p.Color, p.Transparency = if (i + q) % 2 == 0 then RGB(230, 130, 236) else RGB(110, 210, 250), 0.45
			p.Size = if q == 0 then V3(0.07, 0.02, 200) else V3(240, 0.02, 0.07)
			p.CFrame = CF(if q == 0 then i * 8 + 3 else 0, 0.01, if q == 0 then -70 else i * 8 - 60)
			if q == 1 and i * 8 - 60 > 20 then p:Destroy() else p.Parent = dom end
		end
	end
	-- obłoki: kępy kul, różowe od dołu i fioletowe u góry
	local function chmura(c, r, n, ton)
		for j = 1, n do
			local a, d, e = los(j + ton, 111), los(j + ton, 112), los(j + ton, 113)
			local u = (j - 0.5) / n * 2 - 1
			local q = r * (0.42 + 0.30 * a) * (1 - 0.45 * u * u)
			b(V3(q, q, q) * 2, RGB(255, 196, 240):Lerp(RGB(188, 150, 250), 0.1 + 0.7 * d), CF(c + V3(u * r * 2.1, q * 0.55 + r * 0.35 * e * (1 - u * u), (e - 0.5) * r * 0.8)), nil, nil, V3(1.3, 0.92, 1))
		end
	end
	for i = 1, 15 do
		local a, c = los(i, 114), los(i, 115)
		chmura(V3((i / 15 - 0.53) * 380, -3 + 5 * c, -165 + 14 * a), 13 + 9 * a, 7, i * 9)
	end
	for i, w in { V3(-92, 60, -185), V3(-30, 84, -190), V3(40, 70, -188), V3(112, 88, -190), V3(150, 44, -185) } do
		chmura(w, 9 + 5 * los(i, 116), 6, 200 + i * 9)
	end
	-- latające wyspy z lizakami i drzewkami z waty
	local function lizak(c, r, k1, k2)
		b(V3(r * 2.6, r * 0.16, r * 0.16), RGB(250, 244, 255), CF(c + V3(0, r * 1.3, 0)) * CFrame.Angles(0, 0, pi / 2), WALEC)
		for j = 0, 3 do b(V3(r * (0.36 + 0.04 * j), r * (2 - 0.5 * j), r * (2 - 0.5 * j)), if j % 2 == 0 then k1 else k2, CF(c + V3(0, r * 3, 0)) * CFrame.Angles(0, pi / 2, 0), WALEC) end
	end
	local function wata(c, r, k)
		b(V3(0.3, 2.4, 0.3) * r, RGB(196, 150, 214), CF(c + V3(0, 1.1 * r, 0)))
		for j = 1, 6 do
			local f = j / 6 * 2 * pi
			b(V3(1.7, 1.7, 1.7) * r, k:Lerp(RGB(255, 240, 255), 0.35 * los(j, 7)), CF(c + V3(cos(f) * 0.8, 2.7 + 0.6 * sin(f * 2), sin(f) * 0.8) * r), KULA)
		end
	end
	for i, w in { { V3(-56, 40, -110), 10 }, { V3(66, 46, -120), 12 }, { V3(-18, 58, -140), 8 }, { V3(100, 66, -160), 11 }, { V3(-104, 62, -150), 12 }, { V3(26, 30, -128), 6 } } do
		local c, r = w[1], w[2]
		b(V3(1, 1, 1), RGB(140, 226, 206), CF(c), nil, nil, V3(r * 2.1, r * 0.5, r * 1.8))
		b(V3(1, 1, 1), RGB(250, 176, 226), CF(c - V3(0, r * 0.12, 0)), nil, nil, V3(r * 2.0, r * 0.5, r * 1.7))
		for j = 1, 6 do
			local a, rr = los(i, j + 70), r * (1.3 - 0.18 * j)
			b(V3(rr, r * 0.5, rr * 0.9), RGB(176, 132, 220):Lerp(RGB(116, 100, 200), j / 6), CF(c + V3((a - 0.5) * r * 0.4, -r * 0.28 * j, 0)) * CFrame.Angles(0.1 * a, a * 6, 0.1))
		end
		lizak(c + V3(r * 0.45, r * 0.2, 0), r * 0.22, RGB(255, 140, 214), RGB(255, 236, 250))
		wata(c + V3(-r * 0.4, r * 0.2, 0), r * 0.20, if i % 2 == 0 then RGB(250, 160, 226) else RGB(150, 206, 250))
	end
	-- miasteczko z cukierków po bokach
	for q = -1, 1, 2 do
		for i = 1, 9 do
			local a, c, d = los(i, 31 + q), los(i, 33 + q), los(i, 35 + q)
			local x, z, h, s = q * (30 + 6.4 * i + 3 * a), -52 - 26 * c, 4 + 12 * d * d, 5 + 3 * a
			local k = ({ RGB(236, 156, 224), RGB(150, 196, 246), RGB(178, 146, 240), RGB(246, 214, 244) })[i % 4 + 1]
			b(V3(s, h, s), k, CF(x, h / 2, z))
			b(V3(s * 1.08, 0.5, s * 1.08), RGB(250, 240, 255), CF(x, h, z))
			b(V3(s * 1.02, 0.22, s * 1.02), if i % 2 == 0 then RGB(120, 220, 240) else RGB(240, 130, 214), CF(x, h * 0.62, z), nil, NEON)
		end
		lizak(V3(q * 34, 0, -44), 3.0, RGB(255, 130, 208), RGB(255, 238, 250))
		lizak(V3(q * 52, 0, -48), 3.8, RGB(130, 206, 250), RGB(244, 246, 255))
		wata(V3(q * 27, 0, -48), 2.2, RGB(250, 160, 226))
		wata(V3(q * 43, 0, -62), 3.0, RGB(168, 180, 250))
	end
	-- świecące łuki
	for _, w in { { V3(-30, 0, -58), 7, 0.35 }, { V3(4, 0, -92), 11, 0 }, { V3(46, 0, -66), 8, -0.4 } } do
		local baza = CF(w[1]) * CFrame.Angles(0, w[3], 0)
		for warstwa = 0, 1 do
			local r = w[2] - warstwa * 1.1
			for i = 0, 17 do
				local f = (i + 0.5) / 18 * pi
				b(V3(if warstwa == 0 then 1.5 else 0.4, r * pi / 18 * 1.08, if warstwa == 0 then 1.8 else 2.0), if warstwa == 1 then RGB(130, 222, 240) elseif i % 2 == 0 then RGB(248, 150, 224) else RGB(250, 226, 250), baza * CF(cos(f) * r, sin(f) * r, 0) * CFrame.Angles(0, 0, f), nil, if warstwa == 1 then NEON else GLAD)
			end
		end
	end
	-- gwiazdy-latarnie
	local wz = { S0.gwiazda(1), S0.gwiazda(2), S0.gwiazda(3) }
	for i, w in { { V3(-40, 22, -70), 6 }, { V3(37, 24, -74), 7 }, { V3(-14, 32, -100), 6 }, { V3(18, 40, -110), 5 }, { V3(66, 30, -90), 8 }, { V3(-70, 34, -90), 8 }, { V3(-3, 48, -120), 5 }, { V3(52, 52, -120), 6 } } do
		for q = 1, 2 do
			local m = wz[i % 3 + 1]:Clone()
			m.Name, m.Size, m.Parent = "GwiazdaTla", m.Size * w[2], dom
			local cf = CF(w[1]) * CFrame.Angles(0, 0, 0.3 * sin(i * 5))
			m.CFrame = if q == 1 then cf else odbij(cf)
		end
	end
	for _, m in wz do m:Destroy() end
	return dom
end
return S
