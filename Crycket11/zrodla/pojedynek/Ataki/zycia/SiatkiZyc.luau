--!native
--!optimize 2
-- Siatki, których nie ma we wspólnych: duch zgaszony na sucho i kłąb dymu albo pary, który za nim leci.
-- Mokry duch (gdy broni woda) zostaje we wspólnych Siatkach jako duch(3).
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local S = require(script.Parent.Siatki)
local gladko, los, E = L.gladko, L.los, S.E
local V3, RGB = Vector3.new, Color3.fromRGB
local sin, cos, pi, max = math.sin, math.cos, math.pi, math.max
local TAU, ZERO = 2 * pi, Vector3.zero
local M = {}

local function nowa(r)
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, r)
	return em
end
-- trójkąt zwrócony ku +Z
local function sciana(em, a, b, c, ka, kb, kc)
	if (b - a):Cross(c - a).Z < 0 then b, c, kb, kc = c, b, kc, kb end
	em:SetFaceColors(em:AddTriangle(em:AddVertex(a), em:AddVertex(b), em:AddVertex(c)), { ka, kb, kc })
end

---------------------------------------------------------------- duch zgaszony: popielaty, z czerwonym żarem na brzegu, obrażona mina, dymek z czubka głowy
function M.zgaszony()
	local em = nowa(1.15)
	local USZY = { { 0.57, 0.05 }, { 0.72, 0.21 }, { 0.87, 0.38 }, { 0.49, 0.36 }, { 0.27, 0.47 } }
	local K = { { -0.50, -0.26 }, { -0.55, -0.04 } }
	for i = 1, 5 do table.insert(K, { -USZY[i][1], USZY[i][2] }) end
	table.insert(K, { 0, 0.50 })
	for i = 5, 1, -1 do table.insert(K, { USZY[i][1], USZY[i][2] }) end
	for _, q in { { 0.55, -0.04 }, { 0.50, -0.26 }, { 0.34, -0.39 }, { 0, -0.42 }, { -0.34, -0.39 } } do table.insert(K, q) end
	local n, sr = #K, V3(0, -0.04, 0)
	local pasy = { { 0, RGB(150, 132, 150), 1, 0.16 }, { 0.62, RGB(138, 118, 140), 1, 0.13 }, { 0.84, RGB(112, 92, 118), 1, 0.07 }, { 0.93, RGB(232, 120, 72), 1, 0.03 }, { 1.0, RGB(255, 176, 104), 1, 0 }, { 1.06, RGB(210, 70, 60), 0.30, 0 }, { 1.18, RGB(150, 40, 60), 0, 0 } }
	local v, k = {}, {}
	for j, p in pasy do
		v[j], k[j] = {}, em:AddColor(E(p[2]), p[3])
		for i = 1, n do v[j][i] = em:AddVertex(sr + (V3(K[i][1], K[i][2], 0) - sr) * p[1] + V3(0, 0, p[4])) end
	end
	for j = 1, #pasy - 1 do
		for i = 1, n do
			local q = i % n + 1
			em:SetFaceColors(em:AddTriangle(v[j][i], v[j][q], v[j + 1][i]), { k[j], k[j], k[j + 1] })
			em:SetFaceColors(em:AddTriangle(v[j][q], v[j + 1][q], v[j + 1][i]), { k[j], k[j + 1], k[j + 1] })
		end
	end
	local function owal(x, y, rx, ry, z, c0, c1)
		local a, b = em:AddColor(E(c0), 1), em:AddColor(E(c1), 1)
		for i = 0, 11 do
			local f, g = i / 12 * TAU, (i + 1) / 12 * TAU
			sciana(em, V3(x, y, z + 0.01), V3(x + cos(f) * rx, y + sin(f) * ry, z), V3(x + cos(g) * rx, y + sin(g) * ry, z), a, b, b)
		end
	end
	local function kreska(pkt, gr, c, z)
		local a = em:AddColor(E(c), 1)
		for i = 1, #pkt - 1 do
			local p, q = pkt[i], pkt[i + 1]
			local d = V3(p[2] - q[2], q[1] - p[1], 0).Unit * gr
			local P, Q = V3(p[1], p[2], z or 0.205), V3(q[1], q[2], z or 0.205)
			sciana(em, P - d, Q - d, Q + d, a, a, a)
			sciana(em, P - d, Q + d, P + d, a, a, a)
		end
	end
	local u = em:AddColor(E(RGB(196, 96, 96)), 1)
	for _, x in { -1, 1 } do sciana(em, V3(0.58 * x, 0.15, 0.11), V3(0.77 * x, 0.33, 0.07), V3(0.52 * x, 0.32, 0.11), u, u, u) end
	local CZ = RGB(40, 26, 44)
	for _, z in { -1, 1 } do -- zamknięte oczy, ściągnięte brwi, smużki sadzy na policzkach
		kreska({ { 0.12 * z, 0.045 }, { 0.17 * z, -0.005 }, { 0.24 * z, -0.020 }, { 0.31 * z, 0.000 }, { 0.36 * z, 0.045 } }, 0.022, CZ)
		kreska({ { 0.10 * z, 0.150 }, { 0.32 * z, 0.225 } }, 0.022, CZ)
		kreska({ { 0.27 * z, -0.10 }, { 0.38 * z, -0.13 } }, 0.016, RGB(84, 62, 86))
		kreska({ { 0.44 * z, -0.09 }, { 0.62 * z, -0.12 }, { 0.76 * z, -0.20 } }, 0.014, RGB(238, 220, 226))
		kreska({ { 0.42 * z, -0.17 }, { 0.58 * z, -0.23 }, { 0.68 * z, -0.33 } }, 0.014, RGB(238, 220, 226))
	end
	kreska({ { -0.09, -0.235 }, { -0.05, -0.195 }, { 0, -0.180 }, { 0.05, -0.195 }, { 0.09, -0.235 } }, 0.020, CZ) -- podkówka
	kreska({ { 0.02, 0.47 }, { 0.07, 0.58 }, { 0.00, 0.69 }, { -0.06, 0.80 }, { 0.01, 0.92 } }, 0.036, RGB(196, 184, 206), 0.03) -- dymek jak ze zdmuchniętej świeczki
	kreska({ { 0.01, 0.92 }, { 0.07, 1.00 }, { 0.04, 1.08 } }, 0.022, RGB(176, 164, 190), 0.03)
	local m = L.czesc(em, Enum.Material.Neon, 0.02)
	m.DoubleSided = true
	return m
end

---------------------------------------------------------------- kłąb: para w wodzie (ciepła biel, liliowy cień), dym przy każdej innej obronie
local SW = V3(-0.45, 0.66, 0.60).Unit -- skąd pada światło
function M.klab(ziarno, para)
	local em = nowa(1.35)
	local c0, c1, c2 = RGB(104, 88, 120), RGB(164, 150, 176), RGB(214, 202, 216)
	if para then c0, c1, c2 = RGB(186, 182, 228), RGB(240, 238, 254), RGB(255, 254, 255) end
	local function kula(p, r, z)
		local nu, nv = 16, 10
		local v, k = {}, {}
		for j = 0, nv do
			v[j], k[j] = {}, {}
			local g = -pi / 2 + pi * j / nv
			for i = 0, nu - 1 do
				if (j == 0 or j == nv) and i > 0 then
					v[j][i], k[j][i] = v[j][0], k[j][0]
				else
					local f = i / nu * TAU
					local d = V3(cos(g) * cos(f), sin(g), cos(g) * sin(f))
					local s = d:Dot(SW)
					v[j][i] = em:AddVertex(p + d * (r * (1 + 0.07 * sin(4.2 * d.X + z) * cos(3.7 * d.Y + 2 * z) + 0.05 * sin(6 * d.Z + 3 * z))))
					k[j][i] = em:AddColor(c0:Lerp(c1, gladko(-0.9, 0.0, s)):Lerp(c2, gladko(0.0, 0.6, s)), 1)
				end
			end
		end
		for j = 0, nv - 1 do
			for i = 0, nu - 1 do
				local q = (i + 1) % nu
				if j > 0 then em:SetFaceColors(em:AddTriangle(v[j][i], v[j + 1][i], v[j][q]), { k[j][i], k[j + 1][i], k[j][q] }) end
				if j < nv - 1 then em:SetFaceColors(em:AddTriangle(v[j][q], v[j + 1][i], v[j + 1][q]), { k[j][q], k[j + 1][i], k[j + 1][q] }) end
			end
		end
	end
	kula(ZERO, 0.72, ziarno)
	for i = 1, 8 do
		local a, b, c = los(i, ziarno), los(i, ziarno + 1), los(i, ziarno + 2)
		local f, z = (i + a) / 8 * TAU, b * 1.5 - 0.6
		local s = math.sqrt(max(0, 1 - z * z))
		kula(V3(cos(f) * s, z * 0.8, sin(f) * s) * 0.66, 0.30 + 0.24 * c, ziarno + i)
	end
	return L.czesc(em, Enum.Material.SmoothPlastic, 0)
end
return M
