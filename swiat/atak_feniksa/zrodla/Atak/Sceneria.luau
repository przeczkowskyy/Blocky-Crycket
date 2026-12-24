-- Sceneria szkicu: zmierzch nad ruinami (łuki, kwitnące drzewa, wodospady, wyspy). Nieruchoma; co się rusza, liczy init.luau.
local Siatki = require(script.Parent.Siatki)
local L = require(script.Parent.Klocki)
local los = L.los
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, pi, rad = math.sin, math.cos, math.pi, math.rad
local S = {}
-- góra strugi, dół, szerokość
S.WODOSPADY = { { V3(-41, 19, -50), 0, 7 }, { V3(43, 23, -56), 0, 8 }, { V3(-66, 31, -78), 0, 9 }, { V3(24, 33, -92), 14, 5 } }

function S.nowa()
	local dom = Instance.new("Folder")
	local function b(rozm, kolor, cf, ksz, mat)
		local p = Instance.new("Part")
		p.Size, p.Color, p.CFrame, p.Material = rozm, kolor, cf, mat or Enum.Material.SmoothPlastic
		if ksz then p.Shape = ksz end
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = dom
		return p
	end
	local niebo = Siatki.niebo(210, -40, 460, { { 0, RGB(120, 112, 214) }, { 0.09, RGB(150, 128, 226) }, { 0.17, RGB(98, 90, 204) }, { 0.32, RGB(52, 54, 158) }, { 1, RGB(24, 26, 100) } })
	niebo.Name, niebo.CFrame, niebo.Parent = "Niebo", CF(0, 0, 0), dom
	b(V3(460, 1, 460), RGB(44, 48, 116), CF(0, -0.5, 0), nil, Enum.Material.Plaster) -- gładka odbijała lampę pionową kreską
	-- płyty posadzki: trzy bliskie odcienie, szczeliny między nimi
	for i = -9, 9 do
		for j = -9, 5 do
			local a, c = los(i, j + 0.3), los(i + 40, j)
			b(V3(6.8, 0.1, 6.8), RGB(50, 58, 134):Lerp(RGB(74, 74, 160), a), CF(i * 7 + (j % 2) * 3.5, -0.03 + 0.012 * c, j * 7), nil, Enum.Material.Plaster)
		end
	end
	-- ruiny: rzędy kolumn i łuków
	local KAM, CIEN = RGB(112, 112, 190), RGB(84, 82, 160)
	local function luk(srodek, obr, r, wys, gr, urwany)
		local baza = CF(srodek) * CFrame.Angles(0, obr, 0)
		for _, x in { -1, 1 } do
			b(V3(gr, wys, gr), KAM, baza * CF(x * (r + gr / 2), wys / 2, 0))
			b(V3(gr * 1.4, gr * 0.5, gr * 1.4), CIEN, baza * CF(x * (r + gr / 2), wys, 0))
			b(V3(gr * 1.5, gr * 0.8, gr * 1.5), CIEN, baza * CF(x * (r + gr / 2), gr * 0.4, 0))
		end
		for i = 0, 8 do
			if not (urwany and i > 4) then
				local f = (i + 0.5) / 9 * pi
				b(V3(gr * 1.02, (r + gr) * pi / 9 * 1.06, gr * 0.95), if i % 2 == 0 then KAM else RGB(124, 122, 200), baza * CF(cos(f) * (r + gr / 2), wys + sin(f) * (r + gr / 2), 0) * CFrame.Angles(0, 0, f))
			end
		end
		if not urwany then b(V3(2 * r + 3 * gr, gr * 0.7, gr * 1.3), CIEN, baza * CF(0, wys + r + gr * 1.2, 0)) end
	end
	for q = -1, 1, 2 do
		luk(V3(q * 27, 0, -26), rad(-q * 24), 3.6, 9, 1.7, q > 0)
		luk(V3(q * 38, 0, -34), rad(-q * 26), 4.0, 12, 2.0, false)
		luk(V3(q * 51, 0, -42), rad(-q * 26), 4.6, 15, 2.3, q < 0)
		luk(V3(q * 30, 0, -66), rad(-q * 10), 5.0, 18, 2.6, false)
		luk(V3(q * 46, 0, -74), rad(-q * 12), 5.4, 22, 2.8, q > 0)
		luk(V3(q * 13, 0, -96), 0, 4.8, 13, 2.4, q < 0)
	end
	-- skarpy, z których spada woda
	for i, w in S.WODOSPADY do
		local g, h = w[1], w[1].Y - w[2]
		for j = 0, 4 do
			local a, c = los(i, j + 50), los(i, j + 60)
			b(V3(w[3] * (0.9 + 0.5 * a), h * (0.75 + 0.35 * c), 7), RGB(76, 74, 152):Lerp(RGB(98, 96, 178), a), CF(g + V3((j - 2) * w[3] * 0.62, -h * 0.5 + 1.5 * c, -5 - 2 * a)) * CFrame.Angles(0, 0.3 * (a - 0.5), 0.05 * (c - 0.5)))
		end
	end
	-- latające wyspy
	for i, w in { { V3(-58, 52, -112), 9 }, { V3(56, 58, -120), 11 }, { V3(22, 34, -98), 6.5 }, { V3(-24, 60, -140), 7 } } do
		local c, r = w[1], w[2]
		b(V3(r * 2, r * 0.36, r * 1.7), RGB(142, 122, 206), CF(c), Enum.PartType.Ball)
		for j = 1, 6 do
			local a = los(i, j + 70)
			local rr = r * (1.25 - 0.17 * j)
			b(V3(rr, r * 0.55, rr * 0.9), RGB(86, 80, 166):Lerp(RGB(62, 58, 138), j / 6), CF(c + V3((a - 0.5) * r * 0.4, -r * 0.27 * j, 0)) * CFrame.Angles(0.1 * a, a * 6, 0.1))
		end
		for j = -1, 1 do b(V3(r * 0.16, r * 0.8, r * 0.16), KAM, CF(c + V3(j * r * 0.45, r * 0.45, 0))) end
		b(V3(r * 1.2, r * 0.14, r * 0.3), CIEN, CF(c + V3(0, r * 0.88, 0)))
	end
	-- kwitnące drzewa
	for i, w in { { V3(-24, 0, -19), 1.0 }, { V3(25, 0, -21), 0.95 }, { V3(-37, 0, -22), 1.35 }, { V3(39, 0, -24), 1.3 }, { V3(-21, 0, -50), 1.1 }, { V3(20, 0, -52), 1.0 }, { V3(-54, 0, -34), 1.6 }, { V3(56, 0, -36), 1.7 }, { V3(-58, 53, -110), 1.2 }, { V3(56, 59, -118), 1.4 } } do
		local c, r = w[1], w[2]
		b(V3(0.9, 5, 0.9) * r, RGB(82, 62, 122), CF(c + V3(0, 2.4, 0) * r) * CFrame.Angles(0, 0, 0.14 * (i % 2 * 2 - 1)))
		b(V3(0.55, 3.4, 0.55) * r, RGB(82, 62, 122), CF(c + V3(1.0, 4.8, 0) * r) * CFrame.Angles(0, 0, -0.6))
		for j = 1, 20 do
			local a, d, e = los(i, j + 80), los(i, j + 110), los(i, j + 140)
			local f = j / 20 * 4 * pi
			local rr = (1.3 + 1.2 * a) * r
			b(V3(rr, rr, rr), RGB(206, 122, 206):Lerp(RGB(240, 170, 226), d), CF(c + V3(cos(f) * (0.8 + 2.3 * e), 5.3 + 2.3 * d - 0.5 * e, sin(f) * 1.6) * r), Enum.PartType.Ball)
		end
	end
	-- obłoki przy horyzoncie
	for i = 1, 30 do
		local a, c, d = los(i, 111), los(i, 112), los(i, 113)
		local x = (i / 30 - 0.5) * 330
		local o = b(V3(1, 1, 1), RGB(196, 168, 246):Lerp(RGB(158, 146, 240), d), CF(x, 3 + 9 * c, -172 + 14 * d))
		local m = Instance.new("SpecialMesh") -- spłaszczona kula
		m.MeshType, m.Scale, m.Parent = Enum.MeshType.Sphere, V3(46 + 34 * a, 12 + 12 * c, 10), o
	end
	return dom
end
return S
