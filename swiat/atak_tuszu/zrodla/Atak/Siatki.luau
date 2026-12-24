--!native
--!optimize 2
-- Siatki efektu Inkborn Dragon: piłka, głowa smoka, krople, kręgi i kleksy tuszu, mgła, pieczęć.
-- Barwy są w wierzchołkach. Wzory płaskie leżą w XZ i mają promień 1, kleks, mgła i pieczęć w XY przodem do +Z.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local DaneSmoka = require(script.Parent.DaneSmoka)
local DanePieczeci = require(script.Parent.DanePieczeci)
local gladko, mix, los = L.gladko, L.mix, L.los
local V3, RGB = Vector3.new, Color3.fromRGB
local sin, cos, pi, min, max = math.sin, math.cos, math.pi, math.min, math.max
local TAU = 2 * pi
local S = {}

-- Neon rozjaśnia barwy: podajemy kolor z ekranu, tu liczymy ten do wpisania (pomiar w references/walka.md).
local EKRAN = { { 0, 0 }, { 17, 20 }, { 38, 42 }, { 68, 62 }, { 165, 98 }, { 205, 112 }, { 226, 140 }, { 242, 154 }, { 255, 184 } }
local function skladowa(x)
	x *= 255
	for i = 2, #EKRAN do
		local a, b = EKRAN[i - 1], EKRAN[i]
		if x <= b[1] then return mix(mix(a[2], b[2], (x - a[1]) / (b[1] - a[1])), x, S.MIESZAJ) / 255 end
	end
	return 0.8
end
S.MIESZAJ = 0.40
local function E(c) return Color3.new(skladowa(c.R), skladowa(c.G), skladowa(c.B)) end
S.E = E
S.TUSZ, S.SREDNI, S.SZARY, S.CYNOBER, S.ZLOTO = RGB(20, 18, 23), RGB(58, 54, 62), RGB(120, 114, 118), RGB(222, 54, 34), RGB(255, 190, 66)

local function nowa(r)
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, r)
	return em
end
local function gotowa(em, przezr, dwie, mat)
	local m = L.czesc(em, mat or Enum.Material.Neon, przezr or 0.02)
	if dwie then m.DoubleSided = true end
	return m
end
S.nowa, S.gotowa = nowa, gotowa
local function sciana(em, ku, a, b, c, ka, kb, kc) -- ściana zwrócona w stronę wektora `ku`
	if (b - a):Cross(c - a):Dot(ku) < 0 then b, c, kb, kc = c, b, kc, kb end
	em:SetFaceColors(em:AddTriangle(em:AddVertex(a), em:AddVertex(b), em:AddVertex(c)), { ka, kb, kc })
end
S.sciana = sciana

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
-- 1 zwykła, 2 z tuszu, 3 same świecące szwy (nakładka na drugą)
function S.pilka(wersja)
	local em = AssetService:CreateEditableMesh()
	local srodki = {}
	for _, p in IKO do table.insert(srodki, { p, 2.327, true }) end
	for _, f in IKO_SC do table.insert(srodki, { (IKO[f[1]] + IKO[f[2]] + IKO[f[3]]).Unit, 2.267, false }) end
	local N, pam = 18, {}
	local R = if wersja == 3 then 0.507 else 0.5
	local function punkt(p)
		p = p.Unit
		local id = string.format("%.4f,%.4f,%.4f", p.X, p.Y, p.Z)
		if not pam[id] then
			local b1, b2, pi5 = -9, -9, false
			for _, s in srodki do
				local w = p:Dot(s[1]) / s[2]
				if w > b1 then b1, b2, pi5 = w, b1, s[3] elseif w > b2 then b2 = w end
			end
			local c, a = nil, 1
			local szew = 1 - gladko(0.0008, 0.0060, b1 - b2)
			if wersja == 1 then
				c = (if pi5 then RGB(44, 42, 50) else RGB(250, 246, 238)):Lerp(RGB(150, 144, 142), szew)
			elseif wersja == 2 then
				c = (if pi5 then RGB(22, 20, 25) else RGB(46, 43, 50)):Lerp(RGB(150, 34, 20), szew)
			else
				local sz = 1 - gladko(0.0010, 0.0105, b1 - b2)
				c, a = E(RGB(232, 48, 24):Lerp(RGB(255, 150, 70), sz ^ 3)), sz ^ 1.4
			end
			pam[id] = { em:AddVertex(p * (R - (if wersja == 3 then 0 else 0.006 * szew))), em:AddColor(c, a) }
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
	if wersja == 3 then return L.czesc(em, Enum.Material.Neon, 0.02) end
	return L.czesc(em, Enum.Material.SmoothPlastic, 0)
end

---------------------------------------------------------------- głowa smoka (DaneSmoka.luau): {nazwa → część}, jednostka = 1
function S.smok()
	local w = {}
	for nazwa, d in DaneSmoka do
		local em = nowa(1.25)
		local neon = nazwa:find("neon") ~= nil
		local kol, v = {}, {}
		for i, h in d.barwy do
			local c = Color3.fromHex(h)
			kol[i] = em:AddColor(if neon then E(c) else c, 1)
		end
		for i = 1, #d.v, 3 do table.insert(v, em:AddVertex(V3(d.v[i], d.v[i + 1], d.v[i + 2]) / 1000)) end
		for i = 1, #d.t, 4 do
			local c = kol[d.t[i + 3]]
			em:SetFaceColors(em:AddTriangle(v[d.t[i]], v[d.t[i + 1]], v[d.t[i + 2]]), { c, c, c })
		end
		w[nazwa] = L.czesc(em, if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic, 0)
	end
	return w
end

---------------------------------------------------------------- kropla tuszu: czubek w +Y, długość 1; połysk zapisany w barwie
function S.kropla(barwa, polysk)
	local em = nowa(0.55)
	local K, N = { { -0.46, 0.10 }, { -0.40, 0.20 }, { -0.28, 0.285 }, { -0.12, 0.30 }, { 0.04, 0.245 }, { 0.18, 0.165 }, { 0.32, 0.085 }, { 0.44, 0.030 } }, 10
	local sw = V3(-0.45, 0.35, 0.82).Unit
	local v, k = {}, {}
	local function kolor(n)
		local p = max(0, n:Dot(sw))
		return em:AddColor(barwa:Lerp(polysk, 0.35 * p ^ 2 + 0.65 * gladko(0.93, 0.985, p)), 1)
	end
	for i, r in K do
		v[i], k[i] = {}, {}
		for j = 0, N - 1 do
			local f = j / N * TAU
			local n = V3(cos(f), if i < 4 then (i - 4) * 0.45 else (i - 4) * 0.12, sin(f)).Unit
			v[i][j], k[i][j] = em:AddVertex(V3(cos(f) * r[2], r[1], sin(f) * r[2])), kolor(n)
		end
	end
	for i = 1, #K - 1 do
		for j = 0, N - 1 do
			local q = (j + 1) % N
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i + 1][j], v[i][q]), { k[i][j], k[i + 1][j], k[i][q] })
			em:SetFaceColors(em:AddTriangle(v[i][q], v[i + 1][j], v[i + 1][q]), { k[i][q], k[i + 1][j], k[i + 1][q] })
		end
	end
	for _, z in { { 1, -0.5 }, { #K, 0.5 } } do
		local c, kc = em:AddVertex(V3(0, z[2], 0)), kolor(V3(0, z[2], 0).Unit)
		for j = 0, N - 1 do
			local q = (j + 1) % N
			local a, b = j, q
			if z[1] ~= 1 then a, b = b, a end
			em:SetFaceColors(em:AddTriangle(c, v[z[1]][a], v[z[1]][b]), { kc, k[z[1]][a], k[z[1]][b] })
		end
	end
	return L.czesc(em, Enum.Material.SmoothPlastic, 0)
end

---------------------------------------------------------------- wzory płaskie
local function siatkaKola(em, n, pasy, punkt, barwa) -- punkt(i, f), barwa(i, f) → kolor, krycie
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
-- Krąg pociągnięty pędzlem: kilka włosków o własnym kryciu, przerwy tam, gdzie pędzel jest suchy.
function S.krag(ziarno, szer, barwa, suchy)
	local em = nowa(1.25)
	local n, P = 120, 13
	local c0, c1 = E(barwa), E(barwa:Lerp(S.SZARY, 0.45))
	siatkaKola(em, n, P, function(i, f)
		local x = (i - 1) / (P - 1)
		local r = 1 - szer * (1 - x) * (0.72 + 0.28 * sin(f + ziarno) + 0.10 * sin(3 * f + ziarno * 2)) + 0.012 * sin(5 * f + ziarno)
		return V3(cos(f) * r, 0, sin(f) * r)
	end, function(i, f)
		local x = (i - 1) / (P - 1)
		if i == 1 or i == P then return c0, 0 end
		local wl = 0.55 * los(i, ziarno) + 0.45 * (0.5 + 0.5 * sin(f * (2 + 3 * (i % 3 + 1)) + los(i, ziarno + 1) * TAU))
		local s = suchy * (0.45 + 0.55 * (0.5 + 0.5 * sin(f - ziarno * 2.1))) + 0.35 * math.abs(2 * x - 1) ^ 3
		return if los(i, ziarno + 2) > 0.7 then c1 else c0, gladko(s - 0.22, s + 0.14, wl) * 0.96
	end)
	return gotowa(em, 0.02, true)
end
function S.plama(barwa, krycie, twarda) -- kałuża (twardy brzeg) albo miękki cień
	local em = nowa(1.3)
	local P = if twarda then { 0, 0.5, 0.86, 0.94, 1 } else { 0, 0.15, 0.35, 0.6, 0.8, 1 }
	local A = if twarda then { 1, 1, 0.96, 0.75, 0 } else { 1, 0.9, 0.62, 0.28, 0.09, 0 }
	siatkaKola(em, 64, #P, function(i, f)
		local r = P[i] * (if twarda then 1 + 0.05 * sin(3 * f + 1) + 0.035 * sin(7 * f) + 0.02 * sin(11 * f + 2) else 1)
		return V3(cos(f) * r, 0, sin(f) * r)
	end, function(i) return E(barwa), A[i] * krycie end)
	return gotowa(em, 0.02, true)
end
-- Kleks: nierówna plama z długimi wypustkami jak tusz rozbryzgany na mokrym papierze.
function S.kleks(ziarno, barwa)
	local em = nowa(1.75)
	local n, RAM = 240, 15
	local c0, c1 = E(barwa), E(barwa:Lerp(S.SZARY, 0.35))
	local ram = {} -- promienie: kąt, długość, szerokość; na końcu każdego wisi kropla
	for q = 1, RAM do
		local a, b, g = los(q, ziarno), los(q, ziarno + 1), los(q, ziarno + 2)
		ram[q] = { (q + 1.5 * (a - 0.5)) / RAM * TAU, 0.62 + 0.72 * b * b, 0.030 + 0.050 * g, 0.022 + 0.050 * g * (1.2 - 0.6 * b) }
	end
	local R = {}
	for j = 0, n - 1 do
		local f = j / n * TAU
		local r = 0.42 + 0.06 * sin(2 * f + ziarno) + 0.05 * sin(3 * f + ziarno * 3) + 0.03 * sin(7 * f + ziarno)
		for _, x in ram do
			local d = math.abs((f - x[1] + pi) % TAU - pi)
			-- struga: szeroka przy plamie, dalej cienka jak nitka
			r = max(r, min(x[2], 0.42 + (x[2] - 0.42) * math.clamp(1.25 - d / (0.35 * x[3]) * 0.30, 0, 1) - 1.6 * max(0, d - x[3])))
		end
		R[j] = r
	end
	local P = { 0, 0.4, 0.75, 0.95, 1.0 }
	siatkaKola(em, n, #P, function(i, f)
		local r = R[math.floor(f / TAU * n + 0.5) % n]
		r = if i == #P then r + 0.012 else r * P[i]
		return V3(cos(f) * r, sin(f) * r, 0.05 * (1 - P[i]))
	end, function(i, _, j)
		return if los(j // 3, ziarno + 5) > 0.80 then c1 else c0, ({ 1, 1, 0.98, 0.95, 0 })[i]
	end)
	local function kropla(f, r, dl, sz) -- owalna kropla ustawiona wzdłuż promienia
		local kr, bo = V3(cos(f), sin(f), 0), V3(-sin(f), cos(f), 0)
		siatkaKola(em, 14, 4, function(i, g)
			local w = ({ 0, 0.6, 0.86, 1.08 })[i]
			local ku = cos(g)
			return kr * (r + dl * w * ku) + bo * (sz * w * sin(g) * (1 + 0.35 * ku)) + V3(0, 0, 0.04)
		end, function(i) return c0, ({ 1, 1, 0.97, 0 })[i] end)
	end
	for q, x in ram do kropla(x[1], x[2], x[4] * 1.35, x[4]) end
	for q = 1, 46 do -- drobne krople odrywają się od promieni
		local a, b, g = los(q, ziarno + 7), los(q, ziarno + 8), los(q, ziarno + 9)
		local x = ram[q % RAM + 1]
		local r = 0.55 + 0.95 * b
		local w = 0.008 + 0.034 * g * g * (1.5 - 0.6 * r)
		kropla(x[1] + 0.34 * (a - 0.5), r, w * (1.2 + 1.2 * a), w)
	end
	return gotowa(em, 0.02, true)
end
-- Miękki obłok rozwodnionego tuszu.
function S.mgla(ziarno, barwa, krycie)
	local em = nowa(1.35)
	local P = { 0, 0.18, 0.36, 0.54, 0.70, 0.85, 1 }
	siatkaKola(em, 56, #P, function(i, f)
		local r = P[i] * (1 + 0.16 * sin(2 * f + ziarno) + 0.09 * sin(5 * f + ziarno * 2) + 0.05 * sin(9 * f))
		return V3(cos(f) * r, sin(f) * r * 0.72, 0)
	end, function(i, f)
		local a = ({ 0.80, 1, 0.92, 0.70, 0.42, 0.16, 0 })[i]
		return E(barwa), krycie * a * (0.70 + 0.30 * sin(3 * f + i * 1.4 + ziarno))
	end)
	return gotowa(em, 0.02, true)
end

---------------------------------------------------------------- pieczęć: czerwień z arkusza i jaśniejszy papier pod nią (bok = 2)
function S.pieczec()
	local em = nowa(1.15)
	local v = {}
	local k0, k1 = em:AddColor(E(RGB(206, 40, 28)), 1), em:AddColor(E(RGB(226, 62, 40)), 1)
	for i = 1, #DanePieczeci.v, 2 do table.insert(v, em:AddVertex(V3(DanePieczeci.v[i], DanePieczeci.v[i + 1], 0) / 1000)) end
	local t = DanePieczeci.t
	for i = 1, #t, 3 do
		local y = DanePieczeci.v[t[i] * 2]
		local k = if y > 0 then k1 else k0
		em:SetFaceColors(em:AddTriangle(v[t[i]], v[t[i + 1]], v[t[i + 2]]), { k, k, k })
	end
	local czerw = gotowa(em, 0.02, true)
	local tlo = nowa(1.15)
	local n = 64
	siatkaKola(tlo, n, 5, function(i, f)
		local c, s = cos(f), sin(f)
		local q = (math.abs(c) ^ 9 + math.abs(s) ^ 9) ^ (-1 / 9) -- kwadrat o zaokrąglonych rogach
		return V3(c, s, 0) * (q * ({ 0, 0.5, 0.88, 0.935, 0.99 })[i])
	end, function(i) return E(if i < 4 then RGB(250, 222, 200) else RGB(244, 170, 140)), ({ 0.62, 0.62, 0.66, 0.60, 0 })[i] end)
	return czerw, gotowa(tlo, 0.02, true)
end

return S
