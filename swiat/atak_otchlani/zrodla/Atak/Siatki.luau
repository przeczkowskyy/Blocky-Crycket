--!native
--!optimize 2
-- Siatki efektu Abyssal Reaper: kosa, otchłań portalu, wiry i kręgi run, pieczęć, odłamki przestrzeni, fala.
-- Barwy są w wierzchołkach. Wzory płaskie leżą w XZ i mają promień 1; portal to te same wzory postawione do pionu.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local gladko, mix, los = L.gladko, L.mix, L.los
local V3, RGB = Vector3.new, Color3.fromRGB
local sin, cos, pi, min, max = math.sin, math.cos, math.pi, math.min, math.max
local TAU = 2 * pi
local S = {}

-- Neon z bloomem rozjaśnia barwy (pomiar w references/walka.md): podajemy kolor z ekranu, tu liczymy ten do wpisania.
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
S.E = E
local function nowa(r)
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, r)
	return em
end
local function gotowa(em, przezr, dwie)
	local m = L.czesc(em, Enum.Material.Neon, przezr or 0.02)
	if dwie then m.DoubleSided = true end
	return m
end
local function ton(c, x) return Color3.new(math.clamp(c.R * x, 0, 1), math.clamp(c.G * x, 0, 1), math.clamp(c.B * x, 0, 1)) end
-- ściana zwrócona w stronę wektora `ku`
local function sciana(em, ku, a, b, c, ka, kb, kc)
	if (b - a):Cross(c - a):Dot(ku) < 0 then b, c, kb, kc = c, b, kc, kb end
	em:SetFaceColors(em:AddTriangle(em:AddVertex(a), em:AddVertex(b), em:AddVertex(c)), { ka, kb, kc })
end
local function czworo(em, ku, a, b, c, d, ka, kb, kc, kd)
	sciana(em, ku, a, b, c, ka, kb, kc)
	sciana(em, ku, a, c, d, ka, kc, kd)
end

local CZERN, MROK, FIOLET, JASNY = RGB(16, 8, 34), RGB(52, 24, 104), RGB(118, 44, 226), RGB(190, 96, 255)
local KARMAZYN, MAGENTA, ROZ, BIEL = RGB(226, 22, 74), RGB(250, 44, 196), RGB(255, 140, 226), RGB(255, 226, 255)

---------------------------------------------------------------- kosa
local function bez(p, s)
	local q = 1 - s
	return p[1] * (q * q * q) + p[2] * (3 * q * q * s) + p[3] * (3 * q * s * s) + p[4] * (s * s * s)
end
-- Zakrzywione ostrze: `tyl` to grzbiet, `prz` krawędź tnąca; w poprzek siedem pasów, każdy w swoim odcieniu.
local UL = { 0, 0.07, 0.30, 0.36, 0.50, 0.74, 0.89, 1 }
local GR = { 0, 0.45, 0.95, 0.95, 1, 0.55, 0.22, 0 }
local function ostrze(em, tyl, prz, grubosc, n, zyla)
	for i = 0, n - 1 do
		local s0, s1 = i / n, (i + 1) / n
		for _, z in { 1, -1 } do
			local function p(s, q)
				local c = bez(tyl, s):Lerp(bez(prz, s), UL[q])
				return V3(c.X, c.Y, z * grubosc * GR[q] * (1 - s ^ 3))
			end
			for q = 1, 7 do
				local cien = (0.86 + 0.28 * los(i, q)) * (if z > 0 then 1 else 0.85)
				local a, b
				if q == 1 then a, b = JASNY, JASNY
				elseif q == 2 then a, b = ton(MROK, 1.15 * cien), ton(MROK, 0.9 * cien)
				elseif q == 3 then
					local sw = zyla and i > 1 and i < n - 5
					a = if sw then MAGENTA else ton(MROK, 0.8 * cien)
					b = a
				elseif q == 4 then a, b = ton(CZERN, 1.7 * cien), ton(CZERN, 1.1)
				elseif q == 5 then a, b = ton(CZERN, 1.1), RGB(112, 10, 62)
				elseif q == 6 then a, b = KARMAZYN, MAGENTA
				else a, b = ROZ, BIEL end
				local ka, kb = em:AddColor(E(a), 1), em:AddColor(E(b), 1)
				czworo(em, V3(0, 0, z), p(s0, q), p(s1, q), p(s1, q + 1), p(s0, q + 1), ka, ka, kb, kb)
			end
		end
	end
end
local function kolec(em, p, kier, dl, szer, gr, kNas, kCzub)
	kier = kier.Unit
	local bok = V3(-kier.Y, kier.X, 0)
	local k0, k1, k2 = em:AddColor(E(kNas), 1), em:AddColor(E(kCzub), 1), em:AddColor(E(ton(kNas, 1.7)), 1)
	for _, z in { 1, -1 } do
		for _, b in { 1, -1 } do
			sciana(em, V3(0, 0, z), p + bok * (szer * b), p + kier * dl, p + V3(0, 0, gr * z), if b > 0 then k2 else k0, k1, k0)
		end
	end
end
S.KOSA_KRAWEDZ = { V3(0.25, 3.35, 0), V3(3.1, 4.9, 0), V3(5.9, 3.5, 0), V3(7.7, -0.6, 0) }
S.KOSA_OKO = V3(0.05, 4.2, 0)
function S.kosa()
	local em = nowa(8.5)
	-- drzewce: sześciokąt z lekkim falowaniem i dwoma żarzącymi się splotami
	local function os(y) return V3(0.10 * sin(y * 1.1), y, 0) end
	local N = 26
	for i = 0, N - 1 do
		local y0, y1 = mix(-5.3, 4.0, i / N), mix(-5.3, 4.0, (i + 1) / N)
		for j = 0, 5 do
			local f, g = j / 6 * TAU, (j + 1) / 6 * TAU
			local function r(y) return 0.17 + 0.03 * sin(y * 5) end
			local function p(y, h) return os(y) + V3(cos(h) * r(y), 0, sin(h) * r(y)) end
			local ku = V3(cos((f + g) / 2), 0, sin((f + g) / 2))
			local uchwyt = (y0 > -2.0 and y0 < -0.6) or (y0 > -3.8 and y0 < -2.8)
			local k = em:AddColor(E(ton(if uchwyt then RGB(120, 14, 56) else MROK, 0.7 + 0.5 * los(j, 3) + 0.25 * (i % 2))), 1)
			czworo(em, ku, p(y0, f), p(y1, f), p(y1, g), p(y0, g), k, k, k, k)
		end
	end
	local kM, kF = em:AddColor(E(MAGENTA), 1), em:AddColor(E(JASNY), 1)
	for q = 0, 1 do
		for i = 0, 63 do
			local function h(x, d)
				local y = mix(-0.4, 3.7, x) + d
				local f = x * TAU * 3 + q * pi
				return os(y) + V3(cos(f) * 0.225, 0, sin(f) * 0.225), V3(cos(f), 0, sin(f))
			end
			local a, ku = h(i / 64, 0)
			local b = h((i + 1) / 64, 0)
			czworo(em, ku, a, b, h((i + 1) / 64, 0.09), h(i / 64, 0.09), if q == 0 then kM else kF, if q == 0 then kM else kF, if q == 0 then kM else kF, if q == 0 then kM else kF)
		end
	end
	-- pierścienie i dolny kolec
	for _, y in { -4.6, -2.45, -0.45, 3.1 } do
		for j = 0, 7 do
			local f, g = j / 8 * TAU, (j + 1) / 8 * TAU
			local k = em:AddColor(E(ton(FIOLET, 0.75 + 0.5 * los(j, y))), 1)
			local c = os(y)
			czworo(em, V3(cos(f), 0, sin(f)), c + V3(cos(f) * 0.30, -0.12, sin(f) * 0.30), c + V3(cos(g) * 0.30, -0.12, sin(g) * 0.30),
				c + V3(cos(g) * 0.30, 0.12, sin(g) * 0.30), c + V3(cos(f) * 0.30, 0.12, sin(f) * 0.30), k, k, k, k)
		end
	end
	kolec(em, V3(0.05, -5.1, 0), V3(0, -1, 0), 1.3, 0.24, 0.2, MROK, ROZ)
	for _, x in { 1, -1 } do
		kolec(em, V3(0.1 * x, -4.7, 0), V3(x, -0.9, 0), 1.0, 0.17, 0.14, MROK, MAGENTA)
		kolec(em, V3(0.1 * x, -4.4, 0), V3(x, 0.5, 0), 0.7, 0.14, 0.12, MROK, JASNY)
	end
	-- główne ostrze, kolce na grzbiecie i skrzydła po drugiej stronie
	local tyl = { V3(0.1, 5.1, 0), V3(3.6, 7.5, 0), V3(7.6, 4.7, 0), V3(7.7, -0.6, 0) }
	for _, d in { { 0.10, 1.5, 0.42 }, { 0.26, 1.2, 0.36 }, { 0.43, 1.0, 0.32 }, { 0.60, 0.75, 0.26 } } do
		local p, st = bez(tyl, d[1]), bez(tyl, d[1] + 0.01) - bez(tyl, d[1])
		local n = V3(-st.Y, st.X, 0).Unit
		kolec(em, p - n * 0.15, n - st.Unit * 0.75, d[2], d[3], 0.16, MROK, JASNY)
	end
	ostrze(em, tyl, S.KOSA_KRAWEDZ, 0.26, 26, true)
	ostrze(em, { V3(-0.1, 5.1, 0), V3(-1.5, 6.4, 0), V3(-2.7, 6.2, 0), V3(-3.6, 5.0, 0) }, { V3(-0.2, 4.0, 0), V3(-1.2, 5.0, 0), V3(-2.4, 5.4, 0), V3(-3.6, 5.0, 0) }, 0.20, 9)
	ostrze(em, { V3(-0.1, 4.3, 0), V3(-1.3, 4.7, 0), V3(-2.2, 4.1, 0), V3(-2.7, 2.7, 0) }, { V3(-0.2, 3.3, 0), V3(-0.9, 3.8, 0), V3(-1.8, 3.6, 0), V3(-2.7, 2.7, 0) }, 0.18, 8)
	kolec(em, V3(0, 5.0, 0), V3(-0.12, 1, 0), 1.9, 0.34, 0.2, MROK, ROZ)
	-- oko: ciemna obręcz i soczewka
	local O = S.KOSA_OKO
	for _, z in { 1, -1 } do
		for j = 0, 15 do
			local f, g = j / 16 * TAU, (j + 1) / 16 * TAU
			local function p(h, r, w) return O + V3(cos(h) * r, sin(h) * r, w * z) end
			local kc = em:AddColor(E(ton(MROK, 0.9 + 0.7 * los(j, 8))), 1)
			local kj, km, kb = em:AddColor(E(JASNY), 1), em:AddColor(E(MAGENTA), 1), em:AddColor(E(BIEL), 1)
			local kk = em:AddColor(E(KARMAZYN), 1)
			czworo(em, V3(0, 0, z), p(f, 1.02, 0.10), p(g, 1.02, 0.10), p(g, 0.80, 0.36), p(f, 0.80, 0.36), kc, kc, kc, kc)
			czworo(em, V3(0, 0, z), p(f, 0.80, 0.36), p(g, 0.80, 0.36), p(g, 0.70, 0.36), p(f, 0.70, 0.36), kj, kj, kj, kj)
			czworo(em, V3(0, 0, z), p(f, 0.70, 0.34), p(g, 0.70, 0.34), p(g, 0.34, 0.46), p(f, 0.34, 0.46), kk, kk, km, km)
			sciana(em, V3(0, 0, z), p(f, 0.34, 0.46), p(g, 0.34, 0.46), O + V3(0, 0, 0.52 * z), km, km, kb)
		end
	end
	return gotowa(em, 0)
end

-- Kolec włosów i ozdób: biały, barwi go kolor części. Podstawa w −0,5, czubek w 0,5.
function S.kolec()
	local em = AssetService:CreateEditableMesh()
	local T = { 1, 0.72, 0.86, 0.6 }
	for j = 0, 3 do
		local f, g = j / 4 * TAU, (j + 1) / 4 * TAU
		local k = em:AddColor(Color3.new(T[j + 1], T[j + 1], T[j + 1]), 1)
		local ku = V3(cos((f + g) / 2), 0.2, sin((f + g) / 2))
		local a, b, c, d = V3(cos(f) * 0.34, -0.5, sin(f) * 0.34), V3(cos(g) * 0.34, -0.5, sin(g) * 0.34), V3(cos(g) * 0.5, -0.12, sin(g) * 0.5), V3(cos(f) * 0.5, -0.12, sin(f) * 0.5)
		czworo(em, ku, a, b, c, d, k, k, k, k)
		sciana(em, ku, d, c, V3(0.12, 0.5, 0), k, k, k)
	end
	return gotowa(em, 0)
end

---------------------------------------------------------------- wzory płaskie (promień 1, widoczne z góry)
local function naKole(f, r) return V3(cos(f) * r, 0, sin(f) * r) end
local GORA = Vector3.yAxis
local function linia(em, a, b, w, kolor, kr, rdzen)
	local d = b - a
	if d.Magnitude < 1e-5 then return end
	local bok = d:Cross(GORA).Unit
	local z, p, r = em:AddColor(E(kolor), 0), em:AddColor(E(kolor), kr * 0.42), em:AddColor(E(rdzen or ROZ), kr)
	for _, s in { -1, 1 } do
		czworo(em, GORA, a, b, b + bok * (s * w * 3.4), a + bok * (s * w * 3.4), p, p, z, z)
	end
	local u = V3(0, 0.0012, 0)
	czworo(em, GORA, a - bok * w + u, b - bok * w + u, b + bok * w + u, a + bok * w + u, r, r, r, r)
end
local function okrag(em, r, w, kolor, kr, n, rdzen)
	for i = 0, n - 1 do linia(em, naKole(i / n * TAU, r), naKole((i + 1) / n * TAU, r), w, kolor, kr, rdzen) end
end
-- runa: kilka kresek z siatki 3×4, inna dla każdego numeru; stoi na okręgu
local function runa(em, f, r, h, w, id, kolor, rdzen)
	local na, bok = naKole(f, 1), V3(-sin(f), 0, cos(f))
	local function p(x, y) return na * (r + (y - 0.5) * h) + bok * ((x - 0.5) * h * 0.62) end
	local x = math.floor(los(id, 5) * 3) / 2
	linia(em, p(x, 0), p(x, 1), w, kolor, 1, rdzen)
	for q = 1, 3 do
		local y = math.floor(los(id, 6 + q) * 4) / 3
		linia(em, p(x, y), p(if x > 0.5 then 0 else 1, math.floor(los(id, 12 + q) * 4) / 3), w, kolor, 1, rdzen)
	end
end
-- ostrze na obrzeżu portalu: cienki sierp na kręgu i długi szpic na zewnątrz
local function polksiezyc(em, f, r, dl, szpic, kolor)
	local n = 14
	local kb, km, kk = em:AddColor(E(BIEL), 1), em:AddColor(E(MAGENTA), 1), em:AddColor(E(kolor), 0.85)
	for i = 0, n - 1 do
		local function q(j)
			local s = j / n * 2 - 1
			local g = f + s * dl
			local w = 1 - math.abs(s)
			local r0 = r + 0.055 * s * s -- rogi odginają się od kręgu
			return naKole(g, r0), naKole(g, r0 + 0.012 * w), naKole(g, r0 + 0.040 * w ^ 0.7)
		end
		local a0, a1, a2 = q(i)
		local b0, b1, b2 = q(i + 1)
		czworo(em, GORA, a0, b0, b1, a1, kb, kb, km, km)
		czworo(em, GORA, a1, b1, b2, a2, km, km, kk, kk)
	end
	local na, bok = naKole(f, 1), V3(-sin(f), 0, cos(f))
	for _, z in { 1, -1 } do
		sciana(em, GORA, na * (r + 0.02) + bok * (0.030 * z), na * (r + szpic), na * (r + 0.03), kk, kb, kb)
		sciana(em, GORA, na * (r + 0.02) + bok * (0.022 * z), na * (r - szpic * 0.45), na * (r + 0.03), kk, km, kb)
	end
end
function S.runy(wariant) -- 1: zewnętrzny krąg z ostrzami, 2: wewnętrzny, gęstszy
	local em = nowa(1.35)
	if wariant == 1 then
		okrag(em, 1, 0.0050, FIOLET, 1, 96, ROZ)
		okrag(em, 0.86, 0.0035, FIOLET, 0.9, 84, JASNY)
		for i = 0, 35 do runa(em, i / 36 * TAU, 0.93, 0.078, 0.0034, i, FIOLET, ROZ) end
		for i = 0, 3 do polksiezyc(em, i / 4 * TAU, 1.03, 0.30, 0.27, FIOLET) end
		for i = 0, 3 do polksiezyc(em, (i + 0.5) / 4 * TAU, 1.03, 0.15, 0.15, KARMAZYN) end
	else
		okrag(em, 1, 0.0045, MAGENTA, 0.9, 84, ROZ)
		for i = 0, 59 do linia(em, naKole(i / 60 * TAU, 0.955), naKole(i / 60 * TAU, if i % 5 == 0 then 0.90 else 0.93), 0.003, FIOLET, 0.9, JASNY) end
		for i = 0, 11 do
			local f = i / 12 * TAU
			linia(em, naKole(f, 1.0), naKole(f + 0.10, 1.07), 0.004, KARMAZYN, 1, ROZ)
			linia(em, naKole(f + 0.20, 1.0), naKole(f + 0.10, 1.07), 0.004, KARMAZYN, 1, ROZ)
		end
	end
	return gotowa(em, 0.02, true)
end
function S.pieczecZewn()
	local em = nowa(1.35)
	okrag(em, 1, 0.0075, FIOLET, 1, 88, BIEL)
	okrag(em, 0.955, 0.0030, MAGENTA, 0.8, 80, ROZ)
	okrag(em, 0.80, 0.0050, FIOLET, 0.95, 72, ROZ)
	for i = 0, 27 do runa(em, i / 28 * TAU, 0.878, 0.105, 0.0046, i + 50, FIOLET, ROZ) end
	for i = 0, 7 do
		local f = i / 8 * TAU
		linia(em, naKole(f, 1.0), naKole(f, 1.13), 0.006, if i % 2 == 0 then MAGENTA else KARMAZYN, 1, ROZ)
	end
	return gotowa(em, 0.02)
end
function S.pieczecWewn()
	local em = nowa(1.35)
	for q = 0, 1 do -- dwie nałożone gwiazdy {7/3} i {7/2}
		for i = 0, 6 do
			local k = if q == 0 then 3 else 2
			linia(em, naKole(i / 7 * TAU, 0.78), naKole((i + k) / 7 * TAU, 0.78), if q == 0 then 0.0050 else 0.0032, if q == 0 then FIOLET else KARMAZYN, if q == 0 then 1 else 0.8, if q == 0 then ROZ else MAGENTA)
		end
	end
	okrag(em, 0.42, 0.0050, MAGENTA, 1, 48, ROZ)
	okrag(em, 0.30, 0.0030, FIOLET, 0.9, 40, JASNY)
	for i = 0, 2 do -- trzy sierpy w środku
		local f0 = i / 3 * TAU
		for j = 0, 9 do
			local function p(x, r) return naKole(f0 + x * 1.7, r) end
			linia(em, p(j / 10, mix(0.06, 0.27, j / 10)), p((j + 1) / 10, mix(0.06, 0.27, (j + 1) / 10)), 0.011 * sin(pi * (j + 1) / 12) + 0.002, KARMAZYN, 1, ROZ)
		end
	end
	return gotowa(em, 0.02)
end

---------------------------------------------------------------- portal
-- pas spiralny między r0 i 1
function S.wir(o)
	local em = nowa(1.35)
	local R, A = 18, 112
	local v, k = {}, {}
	for i = 0, R do
		v[i], k[i] = {}, {}
		local x = i / R
		local r = mix(o.r0, 1, x)
		for j = 0, A - 1 do
			local f = j / A * TAU
			local sk = f * o.ramiona + o.skret * math.log(r)
			local fala = 0.5 + 0.5 * sin(sk + 0.8 * sin(2 * f + r * 3) + 0.4 * sin(5 * f - 4 * r))
			local drobne = 0.5 + 0.5 * sin(sk * 3 + 1.5 * sin(3 * f + 5 * r))
			local pas = fala ^ o.ostrosc * (0.65 + 0.35 * drobne)
			local a = min(1, pas * o.krycie) * gladko(0, o.we, x) * (1 - gladko(o.wy, 1, x))
			v[i][j] = em:AddVertex(naKole(f, r))
			k[i][j] = em:AddColor(E(o.k0:Lerp(o.k1, gladko(0, 0.8, x)):Lerp(o.jasny, pas ^ 3 * (1 - 0.7 * x))), a)
		end
	end
	for i = 0, R - 1 do
		for j = 0, A - 1 do
			local q = (j + 1) % A
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i][q], v[i + 1][j]), { k[i][j], k[i][q], k[i + 1][j] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][q], v[i + 1][q]), { k[i + 1][j], k[i][q], k[i + 1][q] })
		end
	end
	return gotowa(em, 0.02, true)
end
-- krąg z dowolnym rozkładem barwy i krycia: {promień, kolor, krycie}
function S.krag(pasy, n)
	local em = nowa(1.35)
	local v, k = {}, {}
	for i, p in pasy do
		v[i], k[i] = {}, {}
		for j = 0, n - 1 do
			local f = j / n * TAU
			v[i][j] = em:AddVertex(naKole(f, p[1]))
			k[i][j] = em:AddColor(E(p[2]), p[3] * (if p[4] then 1 - p[4] * (0.5 + 0.5 * sin(f * 7 + 2 * sin(3 * f))) else 1))
		end
	end
	for i = 1, #pasy - 1 do
		for j = 0, n - 1 do
			local q = (j + 1) % n
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i][q], v[i + 1][j]), { k[i][j], k[i][q], k[i + 1][j] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][q], v[i + 1][q]), { k[i + 1][j], k[i][q], k[i + 1][q] })
		end
	end
	return gotowa(em, 0.02, true)
end
function S.otchlan()
	return S.krag({ { 0, RGB(4, 2, 10), 1 }, { 0.60, RGB(6, 3, 16), 1 }, { 0.80, RGB(20, 8, 46), 1 }, { 0.90, RGB(62, 22, 130), 1 }, { 0.96, RGB(150, 40, 220), 0.9 }, { 1, RGB(230, 90, 250), 0 } }, 80)
end
function S.tunel() -- pierścień lecący w głąb otchłani
	return S.krag({ { 0.74, FIOLET, 0 }, { 0.90, FIOLET, 0.40, 1 }, { 0.96, JASNY, 0.8, 1 }, { 1, FIOLET, 0 } }, 72)
end
function S.fala(kolor, krawedz)
	return S.krag({ { 0.62, kolor, 0 }, { 0.84, kolor, 0.42, 0.5 }, { 0.945, krawedz, 0.9, 0.2 }, { 0.965, BIEL, 0.95 }, { 0.985, krawedz, 0.6 }, { 1, kolor, 0 } }, 96)
end

---------------------------------------------------------------- odłamek przestrzeni: tafla z ciemnym wnętrzem i jasnym brzegiem
function S.odlamek(nr)
	local em = nowa(0.62)
	local n = 5 + nr % 2
	local pkt = {}
	for i = 0, n - 1 do
		local f = (i + 0.7 * (los(i, nr) - 0.5)) / n * TAU
		local r = 0.32 + 0.26 * los(i, nr + 3)
		pkt[i] = V3(cos(f) * r * 0.75, sin(f) * r, 0)
	end
	for _, z in { 1, -1 } do
		local sr = V3(0.05, 0, 0.10 * z)
		for i = 0, n - 1 do
			local a, b = pkt[i], pkt[(i + 1) % n]
			local ai, bi = a:Lerp(sr, 0.16), b:Lerp(sr, 0.16)
			local kj, kw = em:AddColor(E(if i % 2 == 0 then ROZ else JASNY), 1), em:AddColor(E(ton(RGB(70, 26, 140), 0.6 + 0.8 * los(i, nr + z))), 1)
			local ks = em:AddColor(E(CZERN), 1)
			czworo(em, V3(0, 0, z), a, b, bi, ai, kj, kj, kj, kj)
			sciana(em, V3(0, 0, z), ai, bi, sr, kw, kw, ks)
		end
	end
	return gotowa(em, 0)
end

return S
