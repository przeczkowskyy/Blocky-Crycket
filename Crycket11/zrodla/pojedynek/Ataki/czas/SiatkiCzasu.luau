--!native
--!optimize 2
-- Siatki strzału Zero Hour (piłka, koty i bramka są we Wspolne): szwy piłki, wskazówka, pierścienie zegarowe, zębatki, kawałki wielkiej tarczy, zegarek, liście i ptaki.
-- Metal świeci (Neon), a światłocień jest zapisany w barwach ścian: nie zależy od oświetlenia sceny.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local gladko, mix, los = L.gladko, L.mix, L.los
local V3, RGB = Vector3.new, Color3.fromRGB
local sin, cos, pi, min, max = math.sin, math.cos, math.pi, math.min, math.max
local TAU = 2 * pi
local GLAD, NEON = Enum.Material.SmoothPlastic, Enum.Material.Neon
local S = {}

-- Neon rozjaśnia barwy: podajemy kolor z ekranu, tu liczymy ten do wpisania (pomiar w references/walka.md).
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
S.ZLOTO, S.JASNE, S.BRAZ, S.KREM = RGB(255, 200, 92), RGB(255, 240, 196), RGB(150, 92, 30), RGB(250, 238, 214)

local function nowa(r)
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, r)
	return em
end
local function gotowa(em, przezr, dwie, mat)
	local m = L.czesc(em, mat or NEON, przezr or 0.02)
	if dwie then m.DoubleSided = true end
	return m
end
S.nowa, S.gotowa = nowa, gotowa

-- światłocień złota: od brązu w cieniu do prawie białego odblasku
local SW = V3(-0.40, 0.72, 0.56).Unit
local function metal(n)
	local d = n:Dot(SW)
	local c = RGB(126, 74, 22):Lerp(RGB(222, 150, 48), gladko(-0.9, 0.15, d))
	return E(c:Lerp(RGB(255, 232, 160), gladko(0.25, 0.95, d)))
end
-- płaska ściana zwrócona w stronę `ku`; barwa z normalnej albo podana
local function troj(em, a, b, c, ku, kol, kryc)
	local n = (b - a):Cross(c - a)
	if n.Magnitude < 1e-7 then return end
	if n:Dot(ku) < 0 then b, c, n = c, b, -n end
	local k = em:AddColor(kol or metal(n.Unit), kryc or 1)
	em:SetFaceColors(em:AddTriangle(em:AddVertex(a), em:AddVertex(b), em:AddVertex(c)), { k, k, k })
end
local function czworo(em, a, b, c, d, ku, kol)
	troj(em, a, b, c, ku, kol)
	troj(em, a, c, d, ku, kol)
end

---------------------------------------------------------------- piłka: 12 pięciokątów i 20 sześciokątów na kuli o średnicy 1
local PHI = (1 + math.sqrt(5)) / 2
local IKO, IKO_SC = {}, {}
for _, a in { -1, 1 } do
	for _, b in { -PHI, PHI } do
		table.insert(IKO, V3(0, a, b).Unit)
		table.insert(IKO, V3(a, b, 0).Unit)
		table.insert(IKO, V3(b, 0, a).Unit)
	end
end
for i = 1, 12 do
	for j = i + 1, 12 do
		for k = j + 1, 12 do
			if IKO[i]:Dot(IKO[j]) > 0.4 and IKO[i]:Dot(IKO[k]) > 0.4 and IKO[j]:Dot(IKO[k]) > 0.4 then table.insert(IKO_SC, { i, j, k }) end
		end
	end
end
function S.szwy() -- świecąca nakładka na szwach wspólnej piłki (ten sam układ pól)
	local em = AssetService:CreateEditableMesh()
	local srodki = {}
	for _, p in IKO do table.insert(srodki, { p, 2.327 }) end
	for _, f in IKO_SC do table.insert(srodki, { (IKO[f[1]] + IKO[f[2]] + IKO[f[3]]).Unit, 2.267 }) end
	local N, pam = 18, {}
	local function punkt(p)
		p = p.Unit
		local id = string.format("%.4f,%.4f,%.4f", p.X, p.Y, p.Z)
		if not pam[id] then
			local b1, b2 = -9, -9
			for _, s in srodki do
				local w = p:Dot(s[1]) / s[2]
				if w > b1 then b1, b2 = w, b1 elseif w > b2 then b2 = w end
			end
			local sz = 1 - gladko(0.0010, 0.0105, b1 - b2)
			pam[id] = { em:AddVertex(p * 0.507), em:AddColor(E(RGB(255, 176, 60):Lerp(RGB(255, 240, 190), sz ^ 3)), sz ^ 1.4) }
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
	return L.czesc(em, NEON, 0.02)
end

---------------------------------------------------------------- wskazówka: leży w XZ, obraca się wokół zera, ostrze w −Z na długości 1
local function romb(em, P, kol) -- przekrój w kształcie rombu wzdłuż Z: { z, pół szerokości, pół grubości }
	local function pt(p, i) return if i == 1 then V3(-p[2], 0, p[1]) elseif i == 2 then V3(0, p[3], p[1]) elseif i == 3 then V3(p[2], 0, p[1]) else V3(0, -p[3], p[1]) end
	for q = 1, #P - 1 do
		local a, b = P[q], P[q + 1]
		for i = 1, 4 do
			local j = i % 4 + 1
			local ku = pt(a, i) + pt(a, j) + pt(b, i) + pt(b, j)
			czworo(em, pt(a, i), pt(a, j), pt(b, j), pt(b, i), V3(ku.X * 40, ku.Y * 40, 0), kol)
		end
	end
end
local function kolko(em, z, r, w, h, n) -- pierścień o przekroju rombu w płaszczyźnie XZ
	for j = 0, n - 1 do
		local f0, f1 = j / n * TAU, (j + 1) / n * TAU
		local function pt(f, i)
			local d = V3(cos(f), 0, sin(f))
			return V3(0, 0, z) + (if i == 1 then d * (r - w) elseif i == 2 then d * r + V3(0, h, 0) elseif i == 3 then d * (r + w) else d * r - V3(0, h, 0))
		end
		local fs = (f0 + f1) / 2
		local rdzen = V3(cos(fs) * r, 0, z + sin(fs) * r)
		for i = 1, 4 do
			local k = i % 4 + 1
			local sr = (pt(f0, i) + pt(f0, k) + pt(f1, i) + pt(f1, k)) / 4
			czworo(em, pt(f0, i), pt(f0, k), pt(f1, k), pt(f1, i), sr - rdzen)
		end
	end
end
function S.wskazowka(gruba) -- gruba: godzinowa
	local em = nowa(1.1)
	local w = if gruba then 1.7 else 1
	romb(em, { { 0.20, 0.004, 0.004 }, { 0.17, 0.030 * w, 0.014 }, { 0.10, 0.018 * w, 0.014 }, { -0.42, 0.016 * w, 0.013 } })
	kolko(em, 0, 0.052 * w, 0.022 * w, 0.026, 18)
	kolko(em, -0.50, 0.075 * w, 0.021 * w, 0.018, 22) -- ozdobne oczko jak na arkuszu
	romb(em, { { -0.575, 0.012 * w, 0.012 }, { -0.62, 0.026 * w, 0.015 }, { -0.68, 0.062 * w, 0.017 }, { -0.80, 0.030 * w, 0.012 }, { -1.0, 0.001, 0.001 } })
	return gotowa(em, 0)
end

---------------------------------------------------------------- płyta między dwoma obrysami o tej samej liczbie punktów (XY, grubość w Z)
local function plyta(em, zew, wew, gr, lico, bok)
	local n, z = #zew, V3(0, 0, gr / 2)
	for j = 1, n do
		local k = j % n + 1
		local a, b, c, d = zew[j], zew[k], wew[k], wew[j]
		czworo(em, a + z, b + z, c + z, d + z, Vector3.zAxis, lico)
		czworo(em, a - z, b - z, c - z, d - z, -Vector3.zAxis, lico)
		local sr = (a + b) / 2
		czworo(em, a + z, b + z, b - z, a - z, sr - (c + d) / 2, bok)
		czworo(em, d + z, c + z, c - z, d - z, (c + d) / 2 - sr, bok)
	end
end
local function listwa(em, a, b, w, gr, lico, bok) -- prosta sztabka od a do b
	local k = (b - a).Unit
	local p = V3(-k.Y, k.X, 0) * w
	local z = V3(0, 0, gr / 2)
	czworo(em, a - p + z, a + p + z, b + p + z, b - p + z, Vector3.zAxis, lico)
	czworo(em, a - p - z, a + p - z, b + p - z, b - p - z, -Vector3.zAxis, lico)
	czworo(em, a + p + z, b + p + z, b + p - z, a + p - z, p, bok)
	czworo(em, a - p + z, b - p + z, b - p - z, a - p - z, -p, bok)
end

-- rzymskie cyfry z prostych kresek; środek w zerze, wysokość 1, „góra” w +Y
local RZYM = { "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII" }
local SZER = { I = 0.24, V = 0.62, X = 0.62 }
local function cyfra(em, nr, sr, gora, wys, z, kol)
	local prawo = V3(gora.Y, -gora.X, 0)
	local nap, szer = RZYM[nr], 0
	for i = 1, #nap do szer += SZER[nap:sub(i, i)] end
	local x = -szer / 2
	local function kreska(x0, y0, x1, y1, w)
		local a, b = sr + (prawo * x0 + gora * y0) * wys, sr + (prawo * x1 + gora * y1) * wys
		local k = (b - a).Unit
		local p = V3(-k.Y, k.X, 0) * (w * wys)
		local dz = V3(0, 0, z)
		czworo(em, a - p + dz, a + p + dz, b + p + dz, b - p + dz, V3(0, 0, z), kol)
	end
	for i = 1, #nap do
		local l = nap:sub(i, i)
		local c = x + SZER[l] / 2
		if l == "I" then
			kreska(c, -0.5, c, 0.5, 0.055)
		elseif l == "V" then
			kreska(c - 0.22, 0.5, c, -0.5, 0.06)
			kreska(c + 0.22, 0.5, c, -0.5, 0.035)
		else
			kreska(c - 0.22, 0.5, c + 0.22, -0.5, 0.06)
			kreska(c + 0.22, 0.5, c - 0.22, -0.5, 0.035)
		end
		x += SZER[l]
	end
end

-- pierścień zegarowy tunelu i planszy: promień 1, w XY, z cyframi po obu stronach
function S.pierscien(szer, gr, cyfry)
	local em = nowa(1.15)
	local n = 60
	local zew, wew, zl = {}, {}, {}
	for j = 1, n do
		local f = j / n * TAU
		zew[j], wew[j], zl[j] = V3(cos(f), sin(f), 0), V3(cos(f), sin(f), 0) * (1 - szer), 0
	end
	local a1, a2 = {}, {}
	for j = 1, n do a1[j], a2[j] = zew[j] * (1 - 0.16 * szer), wew[j] * (1 + 0.16 * szer) end
	plyta(em, zew, a1, gr, E(RGB(255, 232, 160)), E(RGB(226, 156, 54))) -- jasne obrzeża, ciemniejszy środek
	plyta(em, a1, a2, gr * 0.72, E(RGB(236, 172, 70)), E(RGB(236, 172, 70)))
	plyta(em, a2, wew, gr, E(RGB(255, 216, 128)), nil)
	for h = 1, 12 do
		local f = pi / 2 - h / 12 * TAU
		local g = V3(cos(f), sin(f), 0)
		local sr = g * (1 - szer / 2)
		if cyfry then
			for _, zn in { 1, -1 } do cyfra(em, h, sr, g, szer * 0.52, zn * (gr * 0.36 + 0.004), E(RGB(255, 244, 206))) end
		else
			for _, zn in { 1, -1 } do
				local p, dz = V3(-g.Y, g.X, 0) * 0.016, V3(0, 0, zn * (gr * 0.36 + 0.004))
				local a, b = sr - g * szer * 0.26, sr + g * szer * 0.26
				czworo(em, a - p + dz, a + p + dz, b + p + dz, b - p + dz, dz, E(RGB(255, 244, 206)))
			end
		end
	end
	return gotowa(em, 0.02)
end
-- cienka obręcz wokół piłki: torus o promieniu 1 w XY
function S.obrecz(r)
	local em = nowa(1.1)
	local N, M = 72, 6
	local v, k = {}, {}
	for i = 0, N - 1 do
		local f = i / N * TAU
		v[i], k[i] = {}, {}
		for j = 0, M - 1 do
			local g = j / M * TAU
			local d = V3(cos(f), sin(f), 0)
			v[i][j] = em:AddVertex(d * (1 + r * cos(g)) + V3(0, 0, r * sin(g)))
			k[i][j] = em:AddColor(E(RGB(255, 206, 104):Lerp(RGB(255, 244, 206), 0.5 + 0.5 * sin(f * 2 + g))), 1)
		end
	end
	for i = 0, N - 1 do
		for j = 0, M - 1 do
			local a, b = (i + 1) % N, (j + 1) % M
			em:SetFaceColors(em:AddTriangle(v[i][j], v[a][j], v[i][b]), { k[i][j], k[a][j], k[i][b] })
			em:SetFaceColors(em:AddTriangle(v[i][b], v[a][j], v[a][b]), { k[i][b], k[a][j], k[a][b] })
		end
	end
	return gotowa(em, 0.02, true)
end
function S.zebatka(n)
	local em = nowa(1.1)
	local zew, wew = {}, {}
	for j = 0, n - 1 do
		for q, x in { { 0.00, 0.80 }, { 0.22, 0.82 }, { 0.32, 1.0 }, { 0.66, 1.0 }, { 0.78, 0.82 } } do
			local f = (j + x[1]) / n * TAU
			table.insert(zew, V3(cos(f), sin(f), 0) * x[2])
			table.insert(wew, V3(cos(f), sin(f), 0) * 0.60)
		end
	end
	local jasny, ciemny = E(RGB(236, 168, 62)), E(RGB(196, 126, 40))
	plyta(em, zew, wew, 0.20, jasny, nil)
	for i = 1, 5 do
		local f = i / 5 * TAU
		listwa(em, V3(cos(f), sin(f), 0) * 0.12, V3(cos(f), sin(f), 0) * 0.63, 0.055, 0.12, ciemny, nil)
	end
	local a, b = {}, {}
	for j = 1, 16 do a[j], b[j] = V3(cos(j / 16 * TAU), sin(j / 16 * TAU), 0) * 0.21, V3(cos(j / 16 * TAU), sin(j / 16 * TAU), 0) * 0.07 end
	plyta(em, a, b, 0.24, E(RGB(255, 220, 130)), nil)
	return gotowa(em, 0)
end

---------------------------------------------------------------- wielka tarcza: lista kawałków { m, c = środek w tarczy, r }
function S.tarcza(R)
	local w = {}
	local function kawalek(obrys, gr, lico, bok, mat, nr, zebra)
		local c = Vector3.zero
		for _, p in obrys do c += p end
		c /= #obrys
		local r = 0
		for _, p in obrys do r = max(r, (p - c).Magnitude) end
		local em = nowa(r + 0.1)
		local z = V3(0, 0, gr / 2)
		for j = 1, #obrys do
			local a, b = obrys[j] - c, obrys[j % #obrys + 1] - c
			local ai, bi = a * 0.955, b * 0.955 -- wąska złota faza dookoła lica
			troj(em, ai + z, bi + z, z, Vector3.zAxis, lico)
			troj(em, ai - z, bi - z, -z, -Vector3.zAxis, if mat == GLAD then RGB(246, 200, 122) else lico) -- mosiężny tył płyty
			czworo(em, a + z * 0.8, b + z * 0.8, bi + z, ai + z, Vector3.zAxis, bok)
			czworo(em, a - z * 0.8, b - z * 0.8, bi - z, ai - z, -Vector3.zAxis, bok)
			czworo(em, a + z * 0.8, b + z * 0.8, b - z * 0.8, a - z * 0.8, (a + b), bok)
		end
		if nr then
			local g = V3(c.X, c.Y, 0).Unit
			cyfra(em, nr, g * (zebra - c:Dot(g)), g, 0.19 * R, gr / 2 + 0.03, RGB(126, 80, 30))
		end
		table.insert(w, { m = L.czesc(em, mat, 0), c = c, r = r })
	end
	local function pierscien(r0, r1, n, obr, gr, lico, bok, mat, cyfry, roz)
		for j = 0, n - 1 do
			local function kat(i, q) return obr + (i + (los(i % n, 300 + n) - 0.5) * roz + (los(i % n, 310 + n + q) - 0.5) * roz * 0.8) / n * TAU end
			local obrys = {}
			for q = 0, 5 do
				local f = mix(kat(j, 1), kat(j + 1, 1), q / 5)
				table.insert(obrys, V3(cos(f), sin(f), 0) * r1)
			end
			for q = 5, 0, -1 do
				local f = mix(kat(j, 2), kat(j + 1, 2), q / 5)
				table.insert(obrys, V3(cos(f), sin(f), 0) * r0)
			end
			local nr = if cyfry then (3 - j - 1) % 12 + 1 else nil
			kawalek(obrys, gr, lico, bok, mat, nr, (r0 + r1) / 2)
		end
	end
	local Z = RGB(226, 158, 62)
	pierscien(0.66 * R, 0.93 * R, 12, -pi / 12, 0.55, RGB(255, 246, 224), Z, GLAD, true, 0.10) -- białe płyty z godzinami
	pierscien(0.34 * R, 0.655 * R, 9, 0.2, 0.42, RGB(255, 234, 198), Z, GLAD, false, 0.55)
	pierscien(0.10 * R, 0.335 * R, 6, 0.6, 0.42, RGB(255, 242, 212), Z, GLAD, false, 0.55)
	pierscien(0.935 * R, 1.03 * R, 12, 0, 0.95, E(RGB(255, 206, 104)), E(RGB(190, 120, 38)), NEON, false, 0.12) -- złota rama
	return w
end
-- odłamek: nieregularna bryłka tarczy
function S.odlamek(i)
	local em = nowa(0.75)
	local n = 5
	local g, d = {}, {}
	for j = 1, n do
		local f = (j + 0.5 * los(j, 400 + i)) / n * TAU
		local r = 0.34 + 0.22 * los(j, 410 + i)
		g[j], d[j] = V3(cos(f) * r, sin(f) * r, 0.13), V3(cos(f + 0.1) * r * 1.12, sin(f + 0.1) * r * 1.12, -0.13)
	end
	local lico, bok = RGB(252, 238, 212), RGB(226, 158, 62)
	for j = 1, n do
		local k = j % n + 1
		troj(em, g[j], g[k], V3(0, 0, 0.13), Vector3.zAxis, lico)
		troj(em, d[j], d[k], V3(0, 0, -0.13), -Vector3.zAxis, lico)
		czworo(em, g[j], g[k], d[k], d[j], g[j] + g[k], bok)
	end
	return L.czesc(em, GLAD, 0)
end
function S.iskra() -- mała złota ośmiościenna iskra, długość 1 wzdłuż Y
	local em = nowa(0.55)
	local P = { V3(0.12, 0, 0), V3(0, 0, 0.12), V3(-0.12, 0, 0), V3(0, 0, -0.12) }
	for i = 1, 4 do
		local a, b = P[i], P[i % 4 + 1]
		troj(em, a, b, V3(0, 0.5, 0), a + b, E(RGB(255, 236, 176)))
		troj(em, a, b, V3(0, -0.5, 0), a + b, E(RGB(255, 190, 80)))
	end
	return gotowa(em, 0)
end

---------------------------------------------------------------- zegarek kieszonkowy: lico w +Z, średnica 1; wieczko osobno (zawias w +Y)
function S.zegarek()
	local function krazek(r, z0, z1, kol, bok, em, n)
		n = n or 26
		for j = 0, n - 1 do
			local a, b = V3(cos(j / n * TAU), sin(j / n * TAU), 0) * r, V3(cos((j + 1) / n * TAU), sin((j + 1) / n * TAU), 0) * r
			troj(em, a + V3(0, 0, z1), b + V3(0, 0, z1), V3(0, 0, z1), Vector3.zAxis, kol)
			troj(em, a + V3(0, 0, z0), b + V3(0, 0, z0), V3(0, 0, z0), -Vector3.zAxis, bok)
			czworo(em, a + V3(0, 0, z0), b + V3(0, 0, z0), b + V3(0, 0, z1), a + V3(0, 0, z1), a + b, if j % 2 == 0 then bok else RGB(206, 140, 48))
		end
	end
	local kop = nowa(0.8)
	krazek(0.5, -0.12, 0.06, RGB(255, 206, 104), RGB(238, 174, 70), kop)
	krazek(0.40, 0.05, 0.075, RGB(255, 250, 236), RGB(255, 250, 236), kop)
	for h = 1, 12 do
		local g = V3(sin(h / 12 * TAU), cos(h / 12 * TAU), 0)
		local p, z = V3(g.Y, -g.X, 0) * 0.018, V3(0, 0, 0.085)
		czworo(kop, g * 0.29 - p + z, g * 0.29 + p + z, g * 0.37 + p + z, g * 0.37 - p + z, Vector3.zAxis, RGB(110, 72, 34))
	end
	for _, d in { { 0, 0.30, 0.018 }, { 0.9, 0.21, 0.026 } } do
		local g = V3(sin(d[1]), cos(d[1]), 0)
		local p, z = V3(g.Y, -g.X, 0) * d[3], V3(0, 0, 0.09)
		czworo(kop, p * -1 + z, p + z, g * d[2] + p + z, g * d[2] - p + z, Vector3.zAxis, RGB(60, 42, 30))
	end
	plyta(kop, (function() local t = {} for j = 1, 14 do t[j] = V3(cos(j / 14 * TAU) * 0.13, 0.62 + sin(j / 14 * TAU) * 0.13, 0) end return t end)(),
		(function() local t = {} for j = 1, 14 do t[j] = V3(cos(j / 14 * TAU) * 0.08, 0.62 + sin(j / 14 * TAU) * 0.08, 0) end return t end)(), 0.06, RGB(238, 174, 70), RGB(206, 140, 48))
	local wie = nowa(0.8)
	krazek(0.5, 0.0, 0.07, RGB(255, 206, 104), RGB(255, 226, 150), wie)
	krazek(0.30, 0.06, 0.10, RGB(255, 222, 140), RGB(238, 174, 70), wie, 18)
	return L.czesc(kop, GLAD, 0), L.czesc(wie, GLAD, 0)
end

---------------------------------------------------------------- liść i ptak
function S.lisc()
	local em = nowa(0.6)
	local P = { { -0.5, 0.02 }, { -0.36, 0.05 }, { -0.24, 0.22 }, { -0.16, 0.16 }, { -0.04, 0.30 }, { 0.06, 0.19 }, { 0.18, 0.25 }, { 0.28, 0.12 }, { 0.5, 0.0 } }
	for i = 1, #P - 1 do
		local a, b = P[i], P[i + 1]
		for _, z in { 1, -1 } do
			local t = if z > 0 then 1 else 0.82
			local k = Color3.new(t, t, t)
			local function q(x, w) return V3(w * z, 0.35 * w - 0.25 * x * x, x) end
			czworo(em, q(a[1], 0), q(b[1], 0), q(b[1], b[2]), q(a[1], a[2]), Vector3.yAxis, k)
		end
	end
	local m = L.czesc(em, NEON, 0)
	m.DoubleSided = true
	return m
end
function S.ptak() -- tułów (przód −Z) i skrzydło (nasada w zerze, rozpostarte w +X)
	local em = nowa(0.8)
	romb(em, { { 0.62, 0.17, 0.012 }, { 0.36, 0.05, 0.04 }, { 0.10, 0.12, 0.11 }, { -0.22, 0.12, 0.12 }, { -0.40, 0.075, 0.08 }, { -0.50, 0.09, 0.09 }, { -0.60, 0.05, 0.05 }, { -0.70, 0.004, 0.004 } }, Color3.new(1, 1, 1))
	local t = L.czesc(em, GLAD, 0)
	local sk = nowa(1.2)
	local P = { { 0, -0.18, 0.20 }, { 0.32, -0.26, 0.22 }, { 0.62, -0.16, 0.26 }, { 0.95, 0.06, 0.34 }, { 1.08, 0.30, 0.36 } }
	for i = 1, #P - 1 do
		local a, b = P[i], P[i + 1]
		local k = 1 - 0.07 * (i % 2)
		czworo(sk, V3(a[1], 0, a[2]), V3(b[1], 0, b[2]), V3(b[1], 0, b[3]), V3(a[1], 0, a[3]), Vector3.yAxis, Color3.new(k, k, k))
	end
	local s = L.czesc(sk, GLAD, 0)
	s.DoubleSided = true
	return t, s
end

---------------------------------------------------------------- wzory płaskie (XZ, promień 1)
local function siatkaKola(em, n, pasy, punkt, barwa)
	local v, k = {}, {}
	for i = 1, pasy do
		v[i], k[i] = {}, {}
		for j = 0, n - 1 do
			local f = j / n * TAU
			v[i][j] = em:AddVertex(punkt(i, f))
			local c, a = barwa(i, f, j)
			k[i][j] = em:AddColor(c, a)
		end
	end
	for i = 1, pasy - 1 do
		for j = 0, n - 1 do
			local q = (j + 1) % n
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i][q], v[i + 1][j]), { k[i][j], k[i][q], k[i + 1][j] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][q], v[i + 1][q]), { k[i + 1][j], k[i][q], k[i + 1][q] })
		end
	end
end
local function wieniec(em, r, w, kr) -- świetlista linia w kształcie okręgu
	local P, A = { -1, -0.45, -0.12, 0.12, 0.45, 1 }, { 0, 0.30, 1, 1, 0.30, 0 }
	siatkaKola(em, 96, 6, function(i, f) return V3(cos(f), 0, sin(f)) * (r + w * P[i]) end,
		function(i) return E(if A[i] == 1 then RGB(255, 238, 186) else S.ZLOTO), A[i] * kr end)
end
function S.fala(w) -- pojedynczy krąg światła
	local em = nowa(1.25)
	wieniec(em, 1, w, 1)
	return gotowa(em, 0.02, true)
end
function S.tarczaPodlogi() -- tarcza na posadzce: dwa okręgi, drobne kreski i dwanaście znaków; dwunasta w −Z
	local em = nowa(1.2)
	wieniec(em, 1.0, 0.030, 1)
	wieniec(em, 0.74, 0.014, 0.85)
	wieniec(em, 0.10, 0.012, 0.9)
	local jas, zl, zero = em:AddColor(E(RGB(255, 238, 186)), 1), em:AddColor(E(S.ZLOTO), 0.9), em:AddColor(E(S.ZLOTO), 0)
	for q = 1, 60 do
		local f = q / 60 * TAU
		local g, p = V3(sin(f), 0, -cos(f)), V3(cos(f), 0, sin(f))
		local godz = q % 5 == 0
		local r0, r1, w = if godz then 0.79 else 0.90, 0.945, if not godz then 0.0035 elseif q % 15 == 0 then 0.020 else 0.012
		local function pas(a, b, ka, kb)
			local A, B, C, D = g * r0 + p * a, g * r1 + p * a, g * r1 + p * b, g * r0 + p * b
			em:SetFaceColors(em:AddTriangle(em:AddVertex(A), em:AddVertex(B), em:AddVertex(C)), { ka, ka, kb })
			em:SetFaceColors(em:AddTriangle(em:AddVertex(A), em:AddVertex(C), em:AddVertex(D)), { ka, kb, kb })
		end
		local k = if godz then jas else zl
		pas(-w, w, k, k)
		pas(-w * 2.4, -w, zero, k)
		pas(w, w * 2.4, k, zero)
	end
	return gotowa(em, 0.02, true)
end
function S.cien()
	local em = nowa(1.3)
	local P, A = { 0, 0.15, 0.35, 0.6, 0.8, 1 }, { 1, 0.9, 0.62, 0.28, 0.09, 0 }
	siatkaKola(em, 48, #P, function(i, f) return V3(cos(f) * P[i], 0, sin(f) * P[i]) end, function(i) return E(RGB(64, 46, 62)), A[i] * 0.46 end)
	return gotowa(em, 0.02, true)
end
-- kula światła (XY, promień 1): zwykłe krycie zamiast dodawania, więc widać ją też na jasnym niebie
function S.luna()
	local em = nowa(1.1)
	local P, A = { 0.001, 0.14, 0.30, 0.50, 0.74, 1 }, { 1, 0.96, 0.66, 0.30, 0.09, 0 }
	siatkaKola(em, 48, #P, function(i, f) return V3(cos(f) * P[i], sin(f) * P[i], 0) end,
		function(i) return Color3.new(1, 0.97, 0.84):Lerp(E(RGB(255, 196, 84)), gladko(0.10, 0.60, P[i])), A[i] end)
	return gotowa(em, 0.02, true)
end
-- plama zatrzymanego czasu na boisku (XZ, promień 1): petrolowy cień z jaśniejszym brzegiem
function S.plama()
	local em = nowa(1.2)
	local P = { { 0.001, 0.62 }, { 0.55, 0.60 }, { 0.86, 0.50 }, { 0.95, 0.62 }, { 0.985, 0.55 }, { 1, 0 } }
	siatkaKola(em, 64, #P, function(i, f) return V3(cos(f) * P[i][1], 0, sin(f) * P[i][1]) end,
		function(i) return E(RGB(8, 58, 66):Lerp(RGB(40, 150, 146), gladko(0.84, 0.96, P[i][1]))), P[i][2] end)
	return gotowa(em, 0.02, true)
end
return S
