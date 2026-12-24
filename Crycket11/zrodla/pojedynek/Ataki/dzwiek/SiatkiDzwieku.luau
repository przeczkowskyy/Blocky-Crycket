--!native
--!optimize 2
-- Siatki strzału Sonic Fracture: piłka z gwiazdami, kryształy, pęknięcia powietrza, fale dźwięku, kopuła, gwiazdki.
-- Barwy są w wierzchołkach. Wzory płaskie leżą w XZ i mają promień 1.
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

local BIEL, LOD, CYJAN, BLEKIT, LAW, FIOLET = RGB(250, 253, 255), RGB(206, 244, 255), RGB(84, 214, 255), RGB(52, 118, 255), RGB(192, 178, 255), RGB(134, 92, 250)
local RZ, KREM = RGB(255, 132, 222), RGB(255, 232, 178)
---------------------------------------------------------------- piłka: 12 pięciokątów i 20 sześciokątów na kuli o średnicy 1
local PHI = (1 + math.sqrt(5)) / 2
local IKO = {}
for _, a in { -1, 1 } do
	for _, b in { -PHI, PHI } do
		table.insert(IKO, V3(0, a, b).Unit)
		table.insert(IKO, V3(a, b, 0).Unit)
		table.insert(IKO, V3(b, 0, a).Unit)
	end
end
local IKO_SC = {}
for i = 1, 12 do
	for j = i + 1, 12 do
		if IKO[i]:Dot(IKO[j]) > 0.4 then
			for k = j + 1, 12 do
				if IKO[i]:Dot(IKO[k]) > 0.4 and IKO[j]:Dot(IKO[k]) > 0.4 then table.insert(IKO_SC, { i, j, k }) end
			end
		end
	end
end
function S.pilka()
	local em = AssetService:CreateEditableMesh()
	local srodki = {}
	for _, p in IKO do table.insert(srodki, { p, 2.327, true }) end
	for _, f in IKO_SC do table.insert(srodki, { (IKO[f[1]] + IKO[f[2]] + IKO[f[3]]).Unit, 2.267, false }) end
	local bialy, szary, granat = RGB(248, 238, 255), RGB(196, 150, 236), RGB(236, 132, 226)
	local N, pam = 18, {}
	local function punkt(p)
		p = p.Unit
		local id = string.format("%.4f,%.4f,%.4f", p.X, p.Y, p.Z)
		if not pam[id] then
			local b1, b2, pi5 = -9, -9, false
			for _, s in srodki do
				local w = p:Dot(s[1]) / s[2]
				if w > b1 then b1, b2, pi5 = w, b1, s[3] elseif w > b2 then b2 = w end
			end
			local szew = 1 - gladko(0.0008, 0.0060, b1 - b2)
			local c = (if pi5 then granat else bialy):Lerp(if pi5 then RGB(160, 96, 226) else szary, szew)
			pam[id] = { em:AddVertex(p * (0.5 - 0.006 * szew)), em:AddColor(c, 1) }
		end
		return pam[id]
	end
	for _, f in IKO_SC do
		local A, B, C = IKO[f[1]], IKO[f[2]], IKO[f[3]]
		if (B - A):Cross(C - A):Dot(A) < 0 then B, C = C, B end
		local function q(i, j) return punkt(A + (B - A) * (i / N) + (C - A) * (j / N)) end
		for i = 0, N - 1 do
			for j = 0, N - 1 - i do
				local a, b, c = q(i, j), q(i + 1, j), q(i, j + 1)
				em:SetFaceColors(em:AddTriangle(a[1], b[1], c[1]), { a[2], b[2], c[2] })
				if i + j < N - 1 then
					local d = q(i + 1, j + 1)
					em:SetFaceColors(em:AddTriangle(b[1], d[1], c[1]), { b[2], d[2], c[2] })
				end
			end
		end
	end
	return L.czesc(em, Enum.Material.SmoothPlastic, 0)
end

---------------------------------------------------------------- kryształy: szlifowany słupek o dwóch czubkach, jasne krawędzie
local PAL = {
	{ RGB(150, 232, 255), RGB(96, 176, 255), RGB(206, 246, 255), RGB(120, 128, 250), RGB(120, 214, 255), RGB(236, 226, 255) },
	{ RGB(255, 176, 236), RGB(214, 122, 250), RGB(255, 222, 248), RGB(150, 112, 246), RGB(250, 150, 226), RGB(176, 206, 255) },
	{ RGB(206, 190, 255), RGB(150, 224, 255), RGB(255, 204, 244), RGB(134, 124, 255), RGB(236, 226, 255), RGB(246, 160, 232) },
}
function S.krysztal(nr)
	local em, p = nowa(0.62), PAL[nr]
	local dol, gora = -0.10 - 0.04 * nr, 0.16
	local function na(j, y) local f = (j + 0.3 * nr) / 6 * TAU return V3(cos(f) * 0.5, y, sin(f) * 0.5) end
	local kj = em:AddColor(E(BIEL), 1)
	local function lico(pkt, kol, t1)
		local c = Vector3.zero
		for _, q in pkt do c += q / #pkt end
		local k0, k1 = em:AddColor(E(kol), 0.80), em:AddColor(E(kol:Lerp(BIEL, t1)), 0.66)
		local w = {}
		for i, q in pkt do w[i] = q:Lerp(c, 0.10) end
		for i = 1, #pkt do
			local j = i % #pkt + 1
			czworo(em, c, pkt[i], pkt[j], w[j], w[i], kj, kj, kj, kj)
			sciana(em, c, w[i], w[j], c, k0, k0, k1)
		end
	end
	for j = 0, 5 do
		local a, b = p[j + 1], p[(j + 2) % 6 + 1]
		lico({ na(j, dol), na(j + 1, dol), V3(0, -0.5, 0) }, ton(a, 0.86), 0.2)
		lico({ na(j, dol), na(j + 1, dol), na(j + 1, gora), na(j, gora) }, b, 0.5)
		lico({ na(j, gora), na(j + 1, gora), V3(0, 0.5, 0) }, a, 0.35)
	end
	return gotowa(em, 0.02)
end

-- Chmura odłamków: jedna siatka z setkami drobnych kryształów; w ruchu tylko obrót i skala.
function S.chmura(n, ziarno)
	local em = nowa(1.05)
	for i = 1, n do
		local a, b, c, d = los(i, ziarno + 0.1), los(i, ziarno + 0.2), los(i, ziarno + 0.3), los(i, ziarno + 0.4)
		local z = b * 2 - 1
		local r = 0.40 + 0.60 * c ^ 0.6
		local s = math.sqrt(1 - z * z)
		local o = V3(cos(a * TAU) * s, z, sin(a * TAU) * s) * r
		local dl, w = 0.018 + 0.050 * d * d, 0.007 + 0.012 * d
		local cf = CFrame.lookAlong(o, o.Unit + V3(a - 0.5, c - 0.5, b - 0.5) * 0.9) * CFrame.Angles(pi / 2, 0, 0) -- lecą czubkiem na zewnątrz
		local P = PAL[i % 3 + 1]
		local g, h = cf * V3(0, dl, 0), cf * V3(0, -dl * 0.7, 0)
		for j = 0, 2 do
			local f1, f2 = j / 3 * TAU, (j + 1) / 3 * TAU
			local x, y = cf * V3(cos(f1) * w, 0, sin(f1) * w), cf * V3(cos(f2) * w, 0, sin(f2) * w)
			local k1, k2 = em:AddColor(E(P[(j * 2 + i) % 6 + 1]), 0.95), em:AddColor(E(P[(j * 2 + i + 3) % 6 + 1]), 0.95)
			local ku = (x + y) / 2 - o
			sciana(em, ku, x, y, g, k1, k1, k1)
			sciana(em, ku, x, y, h, k2, k2, k2)
		end
	end
	return gotowa(em, 0.02)
end

---------------------------------------------------------------- świecąca krawędź (spoiny kopuły)
local function krawedz(em, a, b, w, kolor, kr)
	local d = (b - a).Unit
	local na = (a + b).Magnitude > 0.01 and (a + b).Unit or Vector3.yAxis
	local u = d:Cross(na)
	u = if u.Magnitude > 0.05 then u.Unit else d:Cross(Vector3.xAxis).Unit
	local r, p, z = em:AddColor(E(BIEL), kr), em:AddColor(E(kolor), kr * 0.5), em:AddColor(E(kolor), 0)
	for _, x in { u, d:Cross(u).Unit } do
		local ku = d:Cross(x)
		czworo(em, ku, a - x * w, b - x * w, b + x * w, a + x * w, r, r, r, r)
		for _, s in { -1, 1 } do czworo(em, ku, a + x * (s * w), b + x * (s * w), b + x * (s * w * 4), a + x * (s * w * 4), p, p, z, z) end
	end
end
---------------------------------------------------------------- wzory płaskie
local function naKole(f, r) return V3(cos(f) * r, 0, sin(f) * r) end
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

-- Fala dźwięku: od środka cyjan, na zewnątrz róż (rozszczepiona krawędź), w środku ledwo widoczne szkło.
function S.falaDzwieku(n)
	return S.krag({ { 0, LAW, 0.01 }, { 0.60, LAW, 0.05 }, { 0.84, RZ, 0.16 }, { 0.915, CYJAN, 0.55 }, { 0.940, CYJAN, 0.85 }, { 0.955, BIEL, 1 }, { 0.970, RZ, 0.95 }, { 0.982, RZ, 0.55 }, { 1, RZ, 0 } }, n or 96)
end
function S.cienka(kol) return S.krag({ { 0.955, kol, 0 }, { 0.978, kol, 0.5 }, { 0.988, BIEL, 0.95 }, { 1, kol, 0 } }, 96) end
function S.dwanascieGwiazd() -- świecące gwiazdki na łatach piłki o średnicy 1
	local em = nowa(0.56)
	local kb, kr = em:AddColor(E(BIEL), 1), em:AddColor(E(RGB(255, 206, 246)), 1)
	for _, n in IKO do
		local u = n:Cross(if math.abs(n.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis).Unit
		local w = n:Cross(u)
		local function p(j) local r, f = if j % 2 == 0 then 0.135 else 0.062, j / 10 * TAU return (n * 0.5 + (u * sin(f) + w * cos(f)) * r).Unit * 0.507 end
		for j = 0, 9 do sciana(em, n, n * 0.512, p(j), p(j + 1), kb, kr, kr) end
	end
	return gotowa(em, 0)
end
-- Gwiazdka z zaokrąglonymi rogami: jasny środek, świecący obrys i miękka poświata. Leży w XY, średnica 1.
function S.gwiazda(nr)
	local em = nowa(0.72)
	local kol, wn = ({ RGB(255, 206, 120), RZ, CYJAN })[nr], ({ KREM, RGB(255, 214, 246), RGB(214, 246, 255) })[nr]
	local N = 60
	local function kontur(j, d)
		local f = j / N * TAU
		local g = (f * 5 / TAU) % 1
		local x = math.abs(g - 0.5) * 2 -- 1 na czubku, 0 w dołku
		return V3(sin(f), cos(f), 0) * (0.25 + 0.25 * x ^ 1.35 * (1 - 0.10 * x ^ 8) + d)
	end
	local a, b0, c, z = em:AddColor(E(wn), 1), em:AddColor(E(wn:Lerp(kol, 0.35)), 1), em:AddColor(E(kol), 1), em:AddColor(E(kol), 0)
	for j = 0, N - 1 do
		local Zp = V3(0, 0, 1)
		sciana(em, Zp, Vector3.zero, kontur(j, -0.07), kontur(j + 1, -0.07), a, b0, b0)
		czworo(em, Zp, kontur(j, -0.055), kontur(j + 1, -0.055), kontur(j + 1, 0), kontur(j, 0), c, c, c, c)
		czworo(em, Zp, kontur(j, 0), kontur(j + 1, 0), kontur(j + 1, 0.12), kontur(j, 0.12), em:AddColor(E(kol), 0.35), em:AddColor(E(kol), 0.35), z, z)
	end
	return gotowa(em, 0.02, true)
end
-- Komórka pękniętego powietrza: tafla o świecących brzegach (punkty w XY względem środka).
function S.komorka(pkt, nr)
	local r = 0
	for _, p in pkt do r = max(r, p.Magnitude) end
	local em = nowa(r + 0.3)
	local kol = ({ CYJAN, RZ, LAW })[nr % 3 + 1]
	local n, Zp = #pkt, V3(0, 0, 1)
	local rb, rk, rz = em:AddColor(E(BIEL), 1), em:AddColor(E(kol), 0.8), em:AddColor(E(kol), 0)
	local s0 = em:AddColor(E(({ LAW, CYJAN, RZ, BLEKIT })[nr % 4 + 1]), 0.20 + 0.34 * los(nr, 3))
	local s1 = em:AddColor(E(BIEL), 0.06 + 0.20 * los(nr, 4))
	for i = 1, n do
		local a, b = pkt[i], pkt[i % n + 1]
		local function w(p, q) return p * (1 - q / max(0.4, p.Magnitude)) end
		sciana(em, Zp, a, b, Vector3.zero, s0, if i % 2 == 0 then s1 else s0, s1)
		czworo(em, Zp, a, b, w(b, 0.08), w(a, 0.08), rb, rb, rb, rb)
		czworo(em, Zp, w(a, 0.08), w(b, 0.08), w(b, 0.42), w(a, 0.42), rk, rk, rz, rz)
		czworo(em, Zp, a, b, b + b.Unit * 0.2, a + a.Unit * 0.2, rk, rk, rz, rz)
	end
	return gotowa(em, 0.02, true)
end
-- Kopuła ciśnienia: półkula z tafli o różnym kryciu i cienkich, świecących spoin. Promień 1.
function S.kopula()
	local em = nowa(1.05)
	local A, H = 20, 6
	local function p(i, j)
		i %= A
		local f = (i + (if j % 2 == 0 then 0 else 0.5) + (if j > 0 and j < H then 0.35 * (los(i, j) - 0.5) else 0)) / A * TAU
		local g = (j + (if j > 0 and j < H then 0.35 * (los(i, j + 9) - 0.5) else 0)) / H * pi / 2
		return V3(cos(f) * cos(g), sin(g), sin(f) * cos(g))
	end
	local nr = 0
	local function tafla(a, b, c)
		nr += 1
		local kol = ({ CYJAN, LAW, RZ, BLEKIT, LOD })[math.floor(los(nr, 21) * 5) + 1]
		local kr = 0.08 + 0.26 * los(nr, 22) ^ 2
		local k0, k1 = em:AddColor(E(kol), kr), em:AddColor(E(BIEL), kr * 0.5)
		sciana(em, a + b + c, a, b, c, k0, k1, k0)
		if los(nr, 23) < 0.55 then krawedz(em, a, b, 0.0022, if nr % 2 == 0 then CYJAN else RZ, 0.75) end
		if los(nr, 24) < 0.55 then krawedz(em, a, c, 0.0022, if nr % 2 == 0 then RZ else CYJAN, 0.65) end
	end
	for j = 0, H - 1 do
		for i = 0, A - 1 do
			local a, b, c, d = p(i, j), p(i + 1, j), p(i, j + 1), p(i + 1, j + 1)
			if j == H - 1 then
				tafla(a, b, V3(0, 1, 0))
			elseif j % 2 == 0 then
				tafla(a, b, c)
				tafla(b, d, c)
			else
				tafla(a, b, d)
				tafla(a, d, c)
			end
		end
	end
	return gotowa(em, 0.02, true)
end
return S
