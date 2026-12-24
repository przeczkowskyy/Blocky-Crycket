--!native
--!optimize 2
-- Siatki Lodowego Feniksa: pióro, kryształ, głowa, znak na ziemi, chmury drobin, kręgi, szron.
-- Barwy są w wierzchołkach (każda ścianka ma swój ton), dlatego lód wygląda na szlifowany także na Neon.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local gladko, mix, los = L.gladko, L.mix, L.los
local V3, RGB = Vector3.new, Color3.fromRGB
local sin, cos, pi, min = math.sin, math.cos, math.pi, math.min
local TAU = 2 * pi
local S = {}

-- Neon z bloomem rozjaśnia barwy (pomiar w references/walka.md), więc podajemy kolor z ekranu, a tu liczymy ten do wpisania.
local EKRAN = { { 0, 0 }, { 17, 20 }, { 38, 42 }, { 68, 62 }, { 165, 98 }, { 205, 112 }, { 226, 140 }, { 242, 154 }, { 255, 184 } }
local function skladowa(x)
	x *= 255
	for i = 2, #EKRAN do
		local a, b = EKRAN[i - 1], EKRAN[i]
		if x <= b[1] then return mix(mix(a[2], b[2], (x - a[1]) / (b[1] - a[1])), x, 0.40) / 255 end
	end
	return 0.8
end
local function E(c) return Color3.new(skladowa(c.R), skladowa(c.G), skladowa(c.B)) end
local function nowa() return AssetService:CreateEditableMesh() end
local function gotowa(em, przezr, material) return L.czesc(em, material or Enum.Material.Neon, przezr or 0) end
local function ton(c, x) return Color3.new(math.clamp(c.R * x, 0, 1), math.clamp(c.G * x, 0, 1), math.clamp(c.B * x, 0, 1)) end
-- trójkąt zwrócony od środka bryły
local function sciana(em, sr, a, b, c, ka, kb, kc)
	if (b - a):Cross(c - a):Dot((a + b + c) / 3 - sr) < 0 then b, c, kb, kc = c, b, kc, kb end
	em:SetFaceColors(em:AddTriangle(em:AddVertex(a), em:AddVertex(b), em:AddVertex(c)), { ka, kb, kc })
end
local function czworo(em, sr, a, b, c, d, ka, kb, kc, kd)
	sciana(em, sr, a, b, c, ka, kb, kc)
	sciana(em, sr, a, c, d, ka, kc, kd)
end

S.PALETY = {
	{ RGB(224, 240, 255), RGB(126, 182, 255), RGB(72, 112, 250) }, -- błękit
	{ RGB(206, 238, 255), RGB(96, 196, 255), RGB(120, 140, 255) }, -- cyjan
	{ RGB(226, 224, 255), RGB(160, 156, 255), RGB(226, 158, 250) }, -- lawenda
	{ RGB(188, 200, 250), RGB(222, 230, 255), RGB(244, 248, 255) }, -- włosy
}
local OBRYS = RGB(224, 247, 255)
local function zPalety(p, y) return if y < 0.45 then p[1]:Lerp(p[2], y / 0.45) else p[2]:Lerp(p[3], (y - 0.45) / 0.55) end

-- Pióro: ostrze wzdłuż Y (nasada −0,5, czubek 0,5), grzbiet po obu stronach, jasny obrys.
function S.pioro(nr)
	local em, p = nowa(), S.PALETY[nr]
	local Y = { 0, 0.12, 0.30, 0.52, 0.74, 0.90, 1 }
	local W = { 0.10, 0.34, 0.49, 0.50, 0.37, 0.18, 0 }
	local G = { 0.20, 0.42, 0.50, 0.42, 0.28, 0.13, 0 }
	local X = { 0, 0.05, -0.07, 0.08, -0.05, 0.02, 0 }
	for i = 1, #Y - 1 do
		for _, sx in { -1, 1 } do
			for _, sz in { -1, 1 } do
				local function r(j) return V3(X[j], Y[j] - 0.5, G[j] * sz) end
				local function e(j) return V3(W[j] * sx, Y[j] - 0.5 - 0.02 * (j % 2), 0) end
				local function m(j) return r(j):Lerp(e(j), 0.84) end
				local cien = (if sx > 0 then 1 else 0.76) * (0.90 + 0.22 * los(i, nr + sx + 3 * sz))
				local k0 = em:AddColor(E(ton(zPalety(p, Y[i]), cien)), 1)
				local k1 = em:AddColor(E(ton(zPalety(p, Y[i + 1]), cien * 0.94)), 1)
				local o = em:AddColor(E(OBRYS:Lerp(zPalety(p, Y[i]), 0.35)), 1)
				local sr = V3(0, (Y[i] + Y[i + 1]) / 2 - 0.5, 0)
				czworo(em, sr, r(i), r(i + 1), m(i + 1), m(i), k0, k1, k1, k0)
				czworo(em, sr, m(i), m(i + 1), e(i + 1), e(i), o, o, o, o)
			end
		end
	end
	return gotowa(em)
end

-- Kryształ: sześciokątny słup ze ściętym czubkiem; świeci od podstawy.
function S.krysztal(nr)
	local em, p = nowa(), S.PALETY[nr]
	local TON = { 1, 0.76, 0.56, 0.68, 0.90, 1.06 }
	local bar = 0.36 + 0.07 * nr
	local szczyt = V3(0.10 * (nr - 2), 0.5, 0.06)
	local function na(j, r, y) local f = (j + 0.25 * nr) / 6 * TAU return V3(cos(f) * r, y, sin(f) * r) end
	local jasna = em:AddColor(E(RGB(206, 232, 255)), 1)
	local function rama(pkt, kol)
		local c = Vector3.zero
		for _, q in pkt do c += q / #pkt end
		local w, kw = {}, {}
		for i, q in pkt do
			w[i] = q:Lerp(c, 0.075)
			kw[i] = em:AddColor(E(kol(q.Y + 0.5)), 1)
		end
		for i = 1, #pkt do
			local j = i % #pkt + 1
			czworo(em, Vector3.zero, pkt[i], pkt[j], w[j], w[i], jasna, jasna, jasna, jasna)
			if i > 1 and i < #pkt then sciana(em, Vector3.zero, w[1], w[i], w[j], kw[1], kw[i], kw[j]) end
		end
	end
	for j = 0, 5 do
		local y1, y2 = bar - 0.5 + 0.30 * los(j, nr), bar - 0.5 + 0.30 * los((j + 1) % 6, nr)
		local function kol(y)
			local c = if y < 0.55 then RGB(190, 232, 255):Lerp(p[2], min(1, y / 0.40)) else p[2]:Lerp(p[3], (y - 0.55) / 0.45)
			return ton(c, TON[j + 1])
		end
		rama({ na(j, 0.38, -0.5), na(j + 1, 0.38, -0.5), na(j + 1, 0.5, y2), na(j, 0.5, y1) }, kol)
		rama({ na(j, 0.5, y1), na(j + 1, 0.5, y2), szczyt }, function(y) return ton(kol(y), 1.12) end)
	end
	return gotowa(em)
end

-- Bryła z obręczy: {x, wysokość środka, pół wysokości, pół szerokości} wzdłuż −Z.
local function tocz(em, ob, kolor)
	local n = 8
	local function pkt(o, j) local f = (j + 0.5) / n * TAU return V3(cos(f) * o[4], o[2] + sin(f) * o[3], -o[1]) end
	for i = 1, #ob - 1 do
		local A, B = ob[i], ob[i + 1]
		local sr = V3(0, (A[2] + B[2]) / 2, -(A[1] + B[1]) / 2)
		for j = 0, n - 1 do
			local f = (j + 1) / n * TAU
			local k = em:AddColor(E(ton(kolor(i), 0.80 + 0.26 * (0.5 + 0.5 * sin(f)) + 0.10 * los(i, j))), 1)
			czworo(em, sr, pkt(A, j), pkt(B, j), pkt(B, j + 1), pkt(A, j + 1), k, k, k, k)
		end
	end
end
function S.glowa()
	local em = nowa()
	L.naroza(em, 2.6)
	tocz(em, { { -1.15, 0.05, 0.02, 0.02 }, { -0.85, 0.08, 0.50, 0.42 }, { -0.25, 0.16, 0.74, 0.60 }, { 0.40, 0.14, 0.66, 0.52 }, { 0.90, 0.06, 0.42, 0.34 }, { 1.0, 0.10, 0.30, 0.26 },
		{ 1.55, 0.06, 0.22, 0.17 }, { 2.05, -0.12, 0.15, 0.09 }, { 2.35, -0.46, 0.02, 0.02 } },
		function(i) return if i >= 5 then RGB(104, 132, 250) elseif i == 4 then RGB(150, 214, 255) else RGB(214, 240, 255) end)
	return gotowa(em)
end
function S.zuchwa()
	local em = nowa()
	L.naroza(em, 2.6)
	tocz(em, { { 0, 0, 0.10, 0.20 }, { 0.45, -0.02, 0.13, 0.15 }, { 0.95, 0, 0.02, 0.02 } }, function() return RGB(92, 112, 230) end)
	return gotowa(em)
end

---------------------------------------------------------------- płaskie wzory na ziemi (promień 1)
local function plat(em, a, b, c, d, ka, kb, kc, kd) -- widoczny z góry
	local sr = (a + b + c + d) / 4 - Vector3.yAxis
	czworo(em, sr, a, b, c, d, ka, kb, kc, kd)
end
local function linia(em, a, b, w, kolor, kr)
	local bok = (b - a):Cross(Vector3.yAxis).Unit
	local j, z = em:AddColor(kolor, kr), em:AddColor(kolor, 0)
	local rdz = em:AddColor(RGB(236, 252, 255), kr)
	for _, s in { -1, 1 } do
		plat(em, a, b, b + bok * (s * w * 3.2), a + bok * (s * w * 3.2), em:AddColor(kolor, kr * 0.45), em:AddColor(kolor, kr * 0.45), z, z)
	end
	local u = V3(0, 0.0012, 0)
	plat(em, a - bok * w + u, b - bok * w + u, b + bok * w + u, a + bok * w + u, j, j, rdz, rdz)
end
local function okrag(em, c, r, w, kolor, kr, n)
	for i = 0, n - 1 do
		local f, g = i / n * TAU, (i + 1) / n * TAU
		linia(em, c + V3(cos(f) * r, 0, sin(f) * r), c + V3(cos(g) * r, 0, sin(g) * r), w, kolor, kr)
	end
end
local function naKole(f, r) return V3(cos(f) * r, 0, sin(f) * r) end
function S.znakZewn()
	local em, C, F = nowa(), RGB(64, 196, 255), RGB(140, 140, 255)
	L.naroza(em, 1.05)
	okrag(em, Vector3.zero, 1, 0.008, C, 1, 72)
	okrag(em, Vector3.zero, 0.86, 0.005, C, 0.9, 60)
	for i = 0, 47 do
		local f = i / 48 * TAU
		linia(em, naKole(f, 0.885), naKole(f + (if i % 3 == 0 then 0 else 0.04), if i % 4 == 0 then 0.98 else 0.94), 0.004, if i % 2 == 0 then C else F, 0.9)
	end
	for i = 0, 7 do
		local c = naKole((i + 0.5) / 8 * TAU, 0.86)
		okrag(em, c, 0.075, 0.005, F, 1, 14)
		for j = 0, 3 do linia(em, c + naKole(j / 4 * TAU, 0.045), c + naKole((j + 1) / 4 * TAU, 0.045), 0.004, C, 1) end
	end
	return gotowa(em, 0.02)
end
local function platek(em, r, w, C, kr)
	for i = 0, 5 do
		local f = i / 6 * TAU
		linia(em, naKole(f, 0.02), naKole(f, r), w, C, kr)
		for _, q in { { 0.42, 0.24 }, { 0.64, 0.20 }, { 0.82, 0.12 } } do
			for _, s in { -1, 1 } do
				local a = naKole(f, r * q[1])
				linia(em, a, a + naKole(f + s * 0.95, r * q[2]), w * 0.8, C, kr)
			end
		end
	end
end
function S.znakWewn()
	local em, C, F = nowa(), RGB(80, 206, 255), RGB(150, 150, 255)
	L.naroza(em, 1.05)
	platek(em, 0.60, 0.008, C, 1)
	for q = 0, 1 do
		for i = 0, 2 do
			linia(em, naKole((i / 3 + q / 6 + 1 / 12) * TAU, 0.80), naKole(((i + 1) / 3 + q / 6 + 1 / 12) * TAU, 0.80), 0.006, F, 0.9)
		end
	end
	okrag(em, Vector3.zero, 0.70, 0.005, C, 0.9, 48)
	return gotowa(em, 0.02)
end
function S.sniezka()
	local em = nowa()
	L.naroza(em, 1.05)
	platek(em, 0.95, 0.045, RGB(150, 226, 255), 1)
	local m = gotowa(em, 0.02)
	m.DoubleSided = true
	return m
end

-- Krąg o miękkich brzegach: `czolo` przesuwa najjaśniejsze miejsce ku krawędzi.
function S.krag(r0, kolor, krawedz, czolo)
	local em, R, A = nowa(), 8, 80
	L.naroza(em, 1.05)
	local v, k = {}, {}
	for i = 0, R do
		v[i], k[i] = {}, {}
		local x = i / R
		local a = gladko(0, czolo, x) * (1 - gladko(czolo + 0.02, 1, x))
		for j = 0, A - 1 do
			local f = j / A * TAU
			v[i][j] = em:AddVertex(naKole(f, mix(r0, 1, x)))
			k[i][j] = em:AddColor(kolor:Lerp(krawedz, gladko(czolo - 0.35, czolo, x)), a * (0.82 + 0.18 * sin(f * 7 + 2 * sin(3 * f))))
		end
	end
	for i = 0, R - 1 do
		for j = 0, A - 1 do
			local q = (j + 1) % A
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i][q], v[i + 1][j]), { k[i][j], k[i][q], k[i + 1][j] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][q], v[i + 1][q]), { k[i + 1][j], k[i][q], k[i + 1][q] })
		end
	end
	return gotowa(em, 0.02)
end

-- Kurtyna: stojąca fala o postrzępionej górze.
function S.kurtyna()
	local em, A, R = nowa(), 96, 5
	L.naroza(em, 1.2)
	local v, k = {}, {}
	for j = 0, A - 1 do
		v[j], k[j] = {}, {}
		local f = j / A * TAU
		local h = 0.10 + (if j % 2 == 0 then 0.16 else 0.03) * (0.5 + los(j, 3))
		for i = 0, R do
			local x = i / R
			v[j][i] = em:AddVertex(naKole(f, 0.90 + 0.16 * x ^ 1.6) + V3(0, h * x, 0))
			k[j][i] = em:AddColor(E(RGB(206, 238, 255):Lerp(RGB(96, 150, 255), x)), 0.85 * (1 - x) ^ 1.3)
		end
	end
	for j = 0, A - 1 do
		local q = (j + 1) % A
		for i = 0, R - 1 do
			em:SetFaceColors(em:AddTriangle(v[j][i], v[j][i + 1], v[q][i]), { k[j][i], k[j][i + 1], k[q][i] })
			em:SetFaceColors(em:AddTriangle(v[q][i], v[j][i + 1], v[q][i + 1]), { k[q][i], k[j][i + 1], k[q][i + 1] })
		end
	end
	local m = gotowa(em, 0.02)
	m.DoubleSided = true
	return m
end

-- Szron na ziemi: nieregularna tafla z płytek lodu, każda w swoim odcieniu.
function S.tafla()
	local em, R, A = nowa(), 26, 100
	L.naroza(em, 1.05)
	local v, kr = {}, {}
	for i = 0, R do
		v[i], kr[i] = {}, {}
		local x = i / R
		for j = 0, A - 1 do
			local f = (j + 0.5 * (i % 2) + (los(i, j) - 0.5) * 0.75) / A * TAU
			local brzeg = 0.82 + 0.09 * sin(f * 5 + 1.3 * sin(2 * f)) + 0.07 * sin(f * 13 + 2)
			v[i][j] = em:AddVertex(naKole(f, x + (if i > 0 then (los(j, i + 0.5) - 0.5) * 0.026 else 0)))
			kr[i][j] = (1 - gladko(brzeg - 0.30, brzeg, x)) * (0.80 - 0.25 * x)
		end
	end
	local C = { RGB(92, 128, 238), RGB(112, 160, 250), RGB(138, 190, 255), RGB(128, 134, 246), RGB(170, 160, 252) }
	local function plytka(i, j, a, b, c, ka, kb, kc)
		local t = los(i * 3.1, j * 1.7)
		local c0 = E(ton(C[math.floor(t * 4.99) + 1], 0.84 + 0.24 * los(j, i * 2.3)))
		local m = 0.62 + 0.38 * los(j * 1.3, i)
		em:SetFaceColors(em:AddTriangle(a, b, c), { em:AddColor(c0, ka * m), em:AddColor(c0, kb * m), em:AddColor(c0, kc * m) })
	end
	for i = 0, R - 1 do
		for j = 0, A - 1 do
			local q = (j + 1) % A
			plytka(i, j, v[i][j], v[i][q], v[i + 1][j], kr[i][j], kr[i][q], kr[i + 1][j])
			plytka(i + 0.5, j, v[i + 1][j], v[i][q], v[i + 1][q], kr[i + 1][j], kr[i][q], kr[i + 1][q])
		end
	end
	return gotowa(em, 0.02)
end
function S.rysy()
	local em = nowa()
	L.naroza(em, 1.05)
	local function galaz(p, f, r, w, id, gl)
		local n = if gl == 0 then 9 else 5
		for i = 1, n do
			f += (los(i, id) - 0.5) * 0.75
			local q = p + naKole(f, r / n * (0.7 + 0.6 * los(i, id + 1)))
			linia(em, p, q, w * (1 - (i - 1) / n) + 0.0004, RGB(120, 214, 255), 0.95 * (1 - 0.7 * i / n))
			p = q
			if gl == 0 and i % 2 == 0 then galaz(p, f + (if los(i, id + 2) > 0.5 then 0.8 else -0.8), r * 0.32, w * 0.6, id * 7 + i, 1) end
		end
	end
	for i = 1, 15 do galaz(Vector3.zero, i / 15 * TAU, 0.75 + 0.3 * los(i, 9), 0.0042, i + 20, 0) end
	return gotowa(em, 0.02)
end

-- Chmura drobin: jedna siatka z setkami okruchów; w ruchu tylko obrót i skala.
function S.chmura(n, promien, miejsce)
	local em = nowa()
	L.naroza(em, promien)
	local P = { RGB(232, 250, 255), RGB(120, 214, 255), RGB(86, 166, 255), RGB(196, 176, 255) }
	for i = 1, n do
		local c, r = miejsce(i, los(i, 1), los(i, 2), los(i, 3), los(i, 4))
		local k = em:AddColor(P[i % 4 + 1], 0.55 + 0.45 * los(i, 5))
		local f = los(i, 6) * TAU
		r *= 0.62
		local ob = CFrame.new(c) * CFrame.Angles(los(i, 7) * 3, f, los(i, 8) * 3) -- każdy okruch przekrzywiony inaczej
		local a = ob * V3(0, r * 2.4, 0)
		local b, d, e = ob * V3(r, -r * 1.4, 0), ob * V3(-r * 0.5, -r * 1.4, r * 0.87), ob * V3(-r * 0.5, -r * 1.4, -r * 0.87)
		sciana(em, c, a, b, d, k, k, k)
		sciana(em, c, a, d, e, k, k, k)
		sciana(em, c, a, e, b, k, k, k)
	end
	return gotowa(em, 0.02)
end

-- Niebo: półkole z pionowym przejściem barw.
function S.niebo(r, dol, gora, pasy)
	local em, A, R = nowa(), 40, 14
	L.naroza(em, r)
	local v, k = {}, {}
	for j = 0, A do
		v[j], k[j] = {}, {}
		local f = pi + pi * (j / A)
		for i = 0, R do
			local x = i / R
			v[j][i] = em:AddVertex(V3(cos(f) * r, mix(dol, gora, x), sin(f) * r))
			local c = pasy[1][2]
			for q = 2, #pasy do c = c:Lerp(pasy[q][2], gladko(pasy[q - 1][1], pasy[q][1], x)) end
			k[j][i] = em:AddColor(c, 1)
		end
	end
	for j = 0, A - 1 do
		for i = 0, R - 1 do
			em:SetFaceColors(em:AddTriangle(v[j][i], v[j + 1][i], v[j][i + 1]), { k[j][i], k[j + 1][i], k[j][i + 1] })
			em:SetFaceColors(em:AddTriangle(v[j + 1][i], v[j + 1][i + 1], v[j][i + 1]), { k[j + 1][i], k[j + 1][i + 1], k[j][i + 1] })
		end
	end
	local m = gotowa(em)
	m.DoubleSided = true
	return m
end

return S
