--!native
--!optimize 2
-- Siatki pojedynku (kopia z atak_dziewieciu_zyc + woda): piłka, żar, duszki w trzech wersjach, ognista łapa, pieczęć, łuki, kręgi, krople.
-- Barwy są w wierzchołkach. Wzory płaskie leżą w XZ i mają promień 1; łapa i duszki leżą w XY, przodem do +Z.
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


local BIEL = RGB(255, 250, 232)
local ROZ = BIEL -- domyślny rdzeń linii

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
S.IKO = IKO
local IKO_KR, IKO_SC = {}, {}
for i = 1, 12 do
	for j = i + 1, 12 do
		if IKO[i]:Dot(IKO[j]) > 0.4 then
			table.insert(IKO_KR, { i, j })
			for k = j + 1, 12 do
				if IKO[i]:Dot(IKO[k]) > 0.4 and IKO[j]:Dot(IKO[k]) > 0.4 then table.insert(IKO_SC, { i, j, k }) end
			end
		end
	end
end
S.IKO_KRAWEDZIE = IKO_KR
function S.pilka()
	local em = AssetService:CreateEditableMesh()
	local srodki = {}
	for _, p in IKO do table.insert(srodki, { p, 2.327, true }) end
	for _, f in IKO_SC do table.insert(srodki, { (IKO[f[1]] + IKO[f[2]] + IKO[f[3]]).Unit, 2.267, false }) end
	local bialy, szary, granat = RGB(255, 246, 226), RGB(150, 96, 70), RGB(74, 36, 40)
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
			local c = (if pi5 then granat else bialy):Lerp(if pi5 then RGB(255, 170, 80) else szary, szew)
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


---------------------------------------------------------------- żar: szlifowany okruch o dwóch czubkach, jasne krawędzie
local PAL = {
	{ RGB(255, 214, 110), RGB(255, 150, 50), RGB(255, 240, 180), RGB(236, 70, 36), RGB(255, 180, 80), RGB(255, 226, 150) },
	{ RGB(255, 150, 60), RGB(226, 50, 50), RGB(255, 206, 120), RGB(200, 26, 70), RGB(255, 120, 40), RGB(255, 190, 90) },
	{ RGB(255, 180, 70), RGB(240, 84, 40), RGB(255, 232, 160), RGB(206, 40, 110), RGB(255, 140, 60), RGB(255, 214, 120) },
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

-- Chmura żaru: jedna siatka z setkami drobnych okruchów; w ruchu tylko obrót i skala.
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

---------------------------------------------------------------- wzory płaskie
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

---------------------------------------------------------------- barwy ognia i kształty z gładkiej sumy kół
local ZOLTY, ZLOTO, POMAR, CZERW, KARMIN, MAGENTA = RGB(255, 232, 150), RGB(255, 196, 78), RGB(255, 128, 36), RGB(240, 64, 34), RGB(214, 26, 66), RGB(190, 34, 150)
-- kontur: odległość brzegu od środka w N kierunkach; koła = {x, y, promień}, `m` wygładza ich łączenie
local function kontur(kola, m, N)
	local R = {}
	for i = 0, N - 1 do
		local f = i / N * TAU
		local kx, ky = cos(f), sin(f)
		local r = 0
		for q = 0, 140 do -- najdalszy punkt nadal w środku kształtu
			local x = q / 140 * 1.6
			local d = 9
			for _, k in kola do
				local e = math.sqrt((kx * x - k[1]) ^ 2 + (ky * x - k[2]) ^ 2) - k[3]
				local h = max(m - math.abs(d - e), 0) / m
				d = min(d, e) - h * h * m / 4
			end
			if d < 0 then r = x end
		end
		R[i] = r
	end
	for _ = 1, 3 do -- schodki próbkowania
		local G = {}
		for i = 0, N - 1 do G[i] = (R[(i - 1) % N] + 2 * R[i] + R[(i + 1) % N]) / 4 end
		R = G
	end
	return R
end
-- wypukły kształt z pierścieni {udział promienia, barwa, krycie, druga barwa, siła wzoru}; leży w XY przodem do +Z
local function wypukly(kola, m, wys, pasy, ziarno, plasko)
	local em = nowa(2)
	local N = 72
	local R = kontur(kola, m, N)
	local v, k = {}, {}
	for j, p in pasy do
		v[j], k[j] = {}, {}
		for i = 0, N - 1 do
			local f = i / N * TAU
			local r = R[i] * min(p[1], 1) + max(0, p[1] - 1)
			local z = wys * math.sqrt(max(0, 1 - min(1, p[1]) ^ 2.4))
			local q = V3(cos(f) * r, sin(f) * r, z)
			v[j][i] = em:AddVertex(if plasko then V3(q.X, 0, -q.Y) else q)
			local w = 0
			if p[4] then -- wzór stopionego złota: kilka fal o różnych kierunkach
				w = 0.5 + 0.5 * sin(q.X * 9 + ziarno + 2.2 * sin(q.Y * 7 + ziarno * 2)) * cos(q.Y * 10 - ziarno + 1.8 * sin(q.X * 6))
			end
			local c = if p[4] then p[2]:Lerp(p[4], w ^ 1.5 * p[5]) else p[2]
			k[j][i] = em:AddColor(E(c), p[3])
		end
	end
	for j = 1, #pasy - 1 do
		for i = 0, N - 1 do
			local q = (i + 1) % N
			em:SetFaceColors(em:AddTriangle(v[j][i], v[j + 1][i], v[j][q]), { k[j][i], k[j + 1][i], k[j][q] })
			em:SetFaceColors(em:AddTriangle(v[j][q], v[j + 1][i], v[j + 1][q]), { k[j][q], k[j + 1][i], k[j + 1][q] })
		end
	end
	return gotowa(em, 0.02, true)
end

---------------------------------------------------------------- łapa: poduszki i ciało (jednostka = pół wysokości dłoni)
local PODUSZKA = { { 0, 0.16, 0.30 }, { -0.33, -0.17, 0.23 }, { 0.33, -0.17, 0.23 }, { 0, -0.10, 0.27 } }
local OPUSZEK = { { 0, 0.05, 0.19 }, { 0, -0.05, 0.20 } }
S.PALCE = { { -0.70, 0.36, 30, 0.96 }, { -0.27, 0.78, 9, 1.08 }, { 0.27, 0.78, -9, 1.08 }, { 0.70, 0.36, -30, 0.96 } } -- x, y, obrót, wielkość
local function zloto(sila) return { { 0, ZLOTO, 0.96, POMAR, sila }, { 0.3, ZLOTO, 0.96, POMAR, sila }, { 0.55, ZLOTO, 0.96, CZERW, sila * 0.8 }, { 0.78, ZLOTO, 0.95, POMAR, sila }, { 0.90, ZOLTY, 1 }, { 0.97, ZOLTY, 1 }, { 1, POMAR, 0.9 }, { 1.05, CZERW, 0.45 }, { 1.13, KARMIN, 0 } } end
function S.poduszka() return wypukly(PODUSZKA, 0.22, 0.20, zloto(0.9), 1.7) end
function S.opuszek(nr) return wypukly(OPUSZEK, 0.10, 0.14, zloto(0.9), nr * 2.3) end
local CIALO = { { 0, RGB(250, 92, 30), 0.86, POMAR, 0.8 }, { 0.45, RGB(250, 92, 30), 0.86, POMAR, 0.8 }, { 0.72, POMAR, 0.86, CZERW, 0.7 }, { 0.90, POMAR, 0.90, ZLOTO, 0.8 }, { 0.965, ZLOTO, 0.95 }, { 1, POMAR, 0.80 }, { 1.05, KARMIN, 0.45 }, { 1.17, MAGENTA, 0 } }
function S.dlon() return wypukly({ { 0, 0.08, 0.70 }, { -0.40, -0.12, 0.44 }, { 0.40, -0.12, 0.44 }, { 0, -0.55, 0.46 }, { 0, -0.92, 0.36 } }, 0.35, 0.26, CIALO, 0.6) end
function S.palec() return wypukly({ { 0, 0.04, 0.335 }, { 0, -0.14, 0.31 } }, 0.15, 0.22, CIALO, 3.1) end

---------------------------------------------------------------- duszek: głowa kota (szerokość ok. 1, przodem do +Z)
-- wersja: 1 ognisty, 2 ognisty z położonymi uszami i wielkimi oczami (widzi wodę), 3 mokry, szary i obrażony
function S.duch(wersja)
	local em = nowa(1.15)
	local USZY = if wersja == 1
		then { { 0.55, 0.16 }, { 0.53, 0.36 }, { 0.47, 0.70 }, { 0.33, 0.57 }, { 0.17, 0.43 } }
		-- uszy odchylone na boki muszą zostać osobnymi trójkątami nad okrągłą głową; zlane z czołem wyglądają jak kapelusz
		else { { 0.57, 0.05 }, { 0.72, 0.21 }, { 0.87, 0.38 }, { 0.49, 0.36 }, { 0.27, 0.47 } }
	local K = { { -0.50, -0.26 }, { -0.55, -0.04 } }
	for i = 1, 5 do table.insert(K, { -USZY[i][1], USZY[i][2] }) end
	table.insert(K, { 0, if wersja == 1 then 0.42 else 0.50 })
	for i = 5, 1, -1 do table.insert(K, { USZY[i][1], USZY[i][2] }) end
	for _, q in { { 0.55, -0.04 }, { 0.50, -0.26 }, { 0.34, -0.39 }, { 0, -0.42 }, { -0.34, -0.39 } } do table.insert(K, q) end
	local n, sr = #K, V3(0, -0.04, 0)
	local pasy = if wersja < 3
		then { { 0, RGB(226, 92, 26), 0.95, 0.16 }, { 0.62, RGB(232, 100, 28), 0.95, 0.13 }, { 0.84, RGB(255, 140, 40), 0.95, 0.07 }, { 0.93, ZOLTY, 1, 0.03 }, { 1.0, ZLOTO, 0.95, 0 }, { 1.10, POMAR, 0.40, 0 }, { 1.36, KARMIN, 0, 0 } }
		else { { 0, RGB(166, 170, 204), 1, 0.16 }, { 0.62, RGB(152, 156, 194), 1, 0.13 }, { 0.84, RGB(132, 136, 180), 1, 0.07 }, { 0.93, RGB(206, 210, 236), 1, 0.03 }, { 1.0, RGB(232, 236, 252), 1, 0 }, { 1.06, RGB(150, 160, 214), 0.30, 0 }, { 1.18, RGB(120, 130, 200), 0, 0 } }
	local v, k = {}, {}
	for j, p in pasy do
		v[j], k[j] = {}, em:AddColor(E(p[2]), p[3])
		for i = 1, n do v[j][i] = em:AddVertex(sr + (V3(K[i][1], K[i][2], 0) - sr) * p[1] + V3(0, 0, p[4])) end
	end
	for j = 1, #pasy - 1 do
		for i = 1, n do
			local q = i % n + 1
			-- przodem do +Z: twarz nawinięta odwrotnie rysowała się po oczach i je zakrywała
			em:SetFaceColors(em:AddTriangle(v[j][i], v[j][q], v[j + 1][i]), { k[j], k[j], k[j + 1] })
			em:SetFaceColors(em:AddTriangle(v[j][q], v[j + 1][q], v[j + 1][i]), { k[j], k[j + 1], k[j + 1] })
		end
	end
	local function owal(x, y, rx, ry, z, c0, c1)
		local a, b = em:AddColor(E(c0), 1), em:AddColor(E(c1), 1)
		for i = 0, 11 do
			local f, g = i / 12 * TAU, (i + 1) / 12 * TAU
			sciana(em, Vector3.zAxis, V3(x, y, z + 0.01), V3(x + cos(f) * rx, y + sin(f) * ry, z), V3(x + cos(g) * rx, y + sin(g) * ry, z), a, b, b)
		end
	end
	local function kreska(pkt, gr, c)
		local a = em:AddColor(E(c), 1)
		for i = 1, #pkt - 1 do
			local p, q = pkt[i], pkt[i + 1]
			local d = V3(p[2] - q[2], q[1] - p[1], 0).Unit * gr
			local P, Q = V3(p[1], p[2], 0.205), V3(q[1], q[2], 0.205)
			czworo(em, Vector3.zAxis, P - d, Q - d, Q + d, P + d, a, a, a, a)
		end
	end
	if wersja > 1 then -- wnętrze położonych uszu
		local u = em:AddColor(E(if wersja == 2 then RGB(214, 60, 40) else RGB(232, 150, 180)), 1)
		for _, x in { -1, 1 } do
			sciana(em, Vector3.zAxis, V3(0.58 * x, 0.15, 0.11), V3(0.77 * x, 0.33, 0.07), V3(0.52 * x, 0.32, 0.11), u, u, u)
		end
	end
	if wersja < 3 then
		for _, x in { -0.23, 0.23 } do -- świecące oczy
			if wersja == 1 then
				owal(x, 0.05, 0.10, 0.14, 0.19, RGB(255, 250, 214), ZOLTY)
			else
				owal(x, 0.05, 0.155, 0.175, 0.19, RGB(255, 252, 232), RGB(255, 244, 196))
				owal(x, 0.03, 0.045, 0.055, 0.21, RGB(120, 24, 20), RGB(150, 30, 20))
			end
		end
		local zar = em:AddColor(E(ZOLTY), 1)
		if wersja == 1 then
			for _, z in { -1, 1 } do -- pyszczek
				czworo(em, Vector3.zAxis, V3(0, -0.215, 0.19), V3(z * 0.11, -0.145, 0.19), V3(z * 0.11, -0.18, 0.19), V3(0, -0.255, 0.19), zar, zar, zar, zar)
			end
		else
			owal(0, -0.23, 0.055, 0.060, 0.19, RGB(140, 28, 20), RGB(255, 226, 140))
		end
	else
		local CZ = RGB(44, 42, 74)
		for _, z in { -1, 1 } do -- zamknięte oczy, ściągnięte brwi
			kreska({ { 0.12 * z, 0.045 }, { 0.17 * z, -0.005 }, { 0.24 * z, -0.020 }, { 0.31 * z, 0.000 }, { 0.36 * z, 0.045 } }, 0.022, CZ)
			kreska({ { 0.10 * z, 0.150 }, { 0.32 * z, 0.225 } }, 0.022, CZ)
			owal(0.33 * z, -0.12, 0.055, 0.035, 0.19, RGB(236, 160, 186), RGB(224, 150, 182))
		end
		kreska({ { -0.09, -0.235 }, { -0.05, -0.195 }, { 0, -0.180 }, { 0.05, -0.195 }, { 0.09, -0.235 } }, 0.020, CZ) -- podkówka
		for _, x in { -1, 1 } do -- oklapnięte wąsy
			kreska({ { 0.44 * x, -0.09 }, { 0.62 * x, -0.12 }, { 0.76 * x, -0.20 } }, 0.014, RGB(238, 242, 255))
			kreska({ { 0.42 * x, -0.17 }, { 0.58 * x, -0.23 }, { 0.68 * x, -0.33 } }, 0.014, RGB(238, 242, 255))
		end
		-- woda kapie nierówno: dwie strużki z brody i pojedyncze krople (cztery równe strużki wyglądały jak macki meduzy)
		for _, s in { { -0.24, 0.09 }, { 0.13, 0.16 } } do
			owal(s[1], -0.40 - s[2] * 0.5, 0.045, s[2], 0.05, RGB(150, 236, 240), RGB(90, 206, 222))
			owal(s[1], -0.42 - s[2] * 1.25, 0.062, 0.070, 0.06, RGB(200, 250, 250), RGB(90, 206, 222))
		end
		for _, s in { { -0.86, 0.17, 0.055 }, { 0.84, 0.09, 0.045 }, { -0.10, -0.74, 0.050 } } do
			owal(s[1], s[2], s[3], s[3] * 1.35, 0.05, RGB(200, 250, 250), RGB(90, 206, 222))
		end
	end
	return gotowa(em, 0.02, true)
end

---------------------------------------------------------------- kropla wody: czubek w +Y, długość 1; połysk zapisany w barwie
function S.kropla(barwa, polysk)
	local em = nowa(0.55)
	local KS, N = { { -0.46, 0.10 }, { -0.40, 0.20 }, { -0.28, 0.285 }, { -0.12, 0.30 }, { 0.04, 0.245 }, { 0.18, 0.165 }, { 0.32, 0.085 }, { 0.44, 0.030 } }, 10
	local sw = V3(-0.45, 0.35, 0.82).Unit
	local v, k = {}, {}
	local function kolor(n)
		local p = max(0, n:Dot(sw))
		return em:AddColor(barwa:Lerp(polysk, 0.35 * p ^ 2 + 0.65 * gladko(0.93, 0.985, p)), 1)
	end
	for i, r in KS do
		v[i], k[i] = {}, {}
		for j = 0, N - 1 do
			local f = j / N * TAU
			local n = V3(cos(f), if i < 4 then (i - 4) * 0.45 else (i - 4) * 0.12, sin(f)).Unit
			v[i][j], k[i][j] = em:AddVertex(V3(cos(f) * r[2], r[1], sin(f) * r[2])), kolor(n)
		end
	end
	for i = 1, #KS - 1 do
		for j = 0, N - 1 do
			local q = (j + 1) % N
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i + 1][j], v[i][q]), { k[i][j], k[i + 1][j], k[i][q] })
			em:SetFaceColors(em:AddTriangle(v[i][q], v[i + 1][j], v[i + 1][q]), { k[i][q], k[i + 1][j], k[i + 1][q] })
		end
	end
	for _, z in { { 1, -0.5 }, { #KS, 0.5 } } do
		local c, kc = em:AddVertex(V3(0, z[2], 0)), kolor(V3(0, z[2], 0).Unit)
		for j = 0, N - 1 do
			local a, b = j, (j + 1) % N
			if z[1] ~= 1 then a, b = b, a end
			em:SetFaceColors(em:AddTriangle(c, v[z[1]][a], v[z[1]][b]), { kc, k[z[1]][a], k[z[1]][b] })
		end
	end
	return L.czesc(em, Enum.Material.SmoothPlastic, 0)
end

---------------------------------------------------------------- pieczęć na posadzce, płomienne łuki i kręgi
function S.odcisk(nr) -- płaskie części odcisku łapy: 0 poduszka, 1–4 palce; leżą w XZ, palcami od widza
	return wypukly(if nr == 0 then PODUSZKA else OPUSZEK, 0.2, 0, { { 0, ZLOTO, 0.75 }, { 0.8, ZLOTO, 0.85 }, { 0.93, ZOLTY, 1 }, { 1, ZOLTY, 0.9 }, { 1.05, POMAR, 0.35 }, { 1.16, CZERW, 0 } }, 1, true)
end
function S.kragPieczeci()
	return S.krag({ { 0.70, CZERW, 0 }, { 0.795, POMAR, 0.28 }, { 0.81, ZOLTY, 0.85 }, { 0.826, POMAR, 0.30 }, { 0.93, POMAR, 0.18 }, { 0.955, ZLOTO, 0.7 }, { 0.975, ZOLTY, 1 }, { 0.995, ZLOTO, 0.6 }, { 1.03, POMAR, 0.22 }, { 1.16, CZERW, 0 } }, 96)
end
function S.falaOgnia(n) return S.krag({ { 0.66, KARMIN, 0 }, { 0.80, CZERW, 0.20, 0.6 }, { 0.90, POMAR, 0.50, 0.4 }, { 0.945, ZLOTO, 0.9 }, { 0.962, ZOLTY, 1 }, { 0.978, ZLOTO, 0.7 }, { 1, KARMIN, 0 } }, n or 96) end
function S.plama() return S.krag({ { 0, RGB(255, 150, 60), 0.62 }, { 0.12, RGB(255, 140, 54), 0.52 }, { 0.3, RGB(244, 104, 44), 0.30 }, { 0.6, RGB(220, 60, 50), 0.10 }, { 1, RGB(200, 40, 60), 0 } }, 48) end
-- kręgi wody: wąski jasny grzbiet między ciemniejszymi zboczami; gr = szerokość
function S.kragWody(gr)
	local a, b, c = RGB(16, 120, 160), RGB(70, 214, 222), RGB(226, 255, 252)
	return S.krag({ { 1 - gr, a, 0 }, { 1 - 0.55 * gr, a, 0.40, 0.4 }, { 1 - 0.28 * gr, b, 0.85, 0.2 }, { 1 - 0.14 * gr, c, 1 }, { 1 - 0.04 * gr, b, 0.80 }, { 1 + 0.10 * gr, a, 0 } }, 96)
end
function S.kaluza() return S.krag({ { 0, RGB(30, 150, 180), 0.62 }, { 0.6, RGB(34, 164, 190), 0.62 }, { 0.90, RGB(60, 200, 212), 0.64 }, { 0.955, RGB(190, 248, 250), 0.80, 0.35 }, { 0.985, RGB(255, 255, 255), 0.95, 0.35 }, { 1.01, RGB(90, 210, 226), 0 } }, 96) end
function S.obrecz(c, gr, dziury) return S.krag({ { 1 - gr, c, 0 }, { 1 - 0.8 * gr, c, 0.9, dziury }, { 1 - 0.2 * gr, c, 0.95, dziury }, { 1, c, 0 } }, 96) end
function S.plamaWody() return S.krag({ { 0, RGB(60, 220, 226), 0.55 }, { 0.15, RGB(50, 206, 220), 0.45 }, { 0.35, RGB(30, 170, 206), 0.26 }, { 0.65, RGB(16, 120, 180), 0.10 }, { 1, RGB(10, 80, 150), 0 } }, 48) end
-- Niepełny krąg (łuk od nogi): najszerszy w środku, oba końce ostre. Leży w XZ, promień 1.
function S.luk(nr)
	local em = nowa(1.35)
	local N, KAT = 72, TAU * (0.62 + 0.06 * nr)
	local pasy = { { -1, KARMIN, 0 }, { -0.62, CZERW, 0.30 }, { -0.20, POMAR, 0.72 }, { 0.06, ZLOTO, 0.95 }, { 0.20, ZOLTY, 1 }, { 0.34, ZLOTO, 0.7 }, { 0.62, MAGENTA, 0 } }
	local v, k = {}, {}
	for i = 0, N do
		local s = i / N
		local sz = 0.31 * sin(pi * s) ^ 0.8 * (0.86 + 0.14 * sin(s * 17 + nr))
		local kr = sin(pi * s) ^ 0.7
		v[i], k[i] = {}, {}
		for j, p in pasy do
			v[i][j] = em:AddVertex(naKole((s - 0.5) * KAT, 0.94 + p[1] * sz))
			k[i][j] = em:AddColor(E(p[2]), p[3] * kr)
		end
	end
	for i = 0, N - 1 do
		for j = 1, #pasy - 1 do
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i + 1][j], v[i][j + 1]), { k[i][j], k[i + 1][j], k[i][j + 1] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i + 1][j + 1], v[i][j + 1]), { k[i + 1][j], k[i + 1][j + 1], k[i][j + 1] })
		end
	end
	return gotowa(em, 0.02, true)
end

-- Księżyc: ciepła tarcza z kraterami i miękka łuna; leży w XY, promień 1.
function S.ksiezyc(jasny, ciemny, luna, nazwa)
	local em = nowa(2.3)
	local KR = { { -0.35, 0.30, 0.24 }, { 0.28, 0.42, 0.16 }, { 0.10, -0.05, 0.30 }, { -0.48, -0.30, 0.18 }, { 0.50, -0.20, 0.20 }, { 0.05, -0.58, 0.17 }, { -0.10, 0.66, 0.12 }, { 0.64, 0.22, 0.10 } }
	local J, C = jasny or RGB(255, 226, 170), ciemny or RGB(226, 178, 128)
	local PR = { 0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.97, 1.0, 1.02, 1.25, 1.6, 2.2 }
	local LUNA = { [13] = 0.34, [14] = 0.17, [15] = 0.07, [16] = 0 }
	local v, k = {}, {}
	for j, r in PR do
		v[j], k[j] = {}, {}
		for i = 0, 63 do
			local p = V3(cos(i / 64 * TAU) * r, sin(i / 64 * TAU) * r, 0)
			v[j][i] = em:AddVertex(p)
			if LUNA[j] then
				k[j][i] = em:AddColor(E(luna or RGB(255, 190, 130)), LUNA[j])
			else
				local m = 0
				for _, q in KR do m = max(m, 1 - gladko(q[3] * 0.65, q[3] * 1.1, (p - V3(q[1], q[2], 0)).Magnitude)) end
				k[j][i] = em:AddColor(E(J:Lerp(C, min(1, 0.75 * m + 0.35 * r ^ 4))), 1)
			end
		end
	end
	for j = 1, #PR - 1 do
		for i = 0, 63 do
			local q = (i + 1) % 64
			em:SetFaceColors(em:AddTriangle(v[j][i], v[j + 1][i], v[j][q]), { k[j][i], k[j + 1][i], k[j][q] })
			em:SetFaceColors(em:AddTriangle(v[j][q], v[j + 1][i], v[j + 1][q]), { k[j][q], k[j + 1][i], k[j + 1][q] })
		end
	end
	local m = gotowa(em, 0.02, true)
	m.Name = nazwa or "Ksiezyc"
	return m
end
function S.niebo(r, dol, gora, pasy, dookola) -- dookola: pełny walec, inaczej tylko połowa przed kamerą
	local em, A, R = nowa(r), 40, 28
	local v, k = {}, {}
	for j = 0, A do
		v[j], k[j] = {}, {}
		local f = if dookola then 2 * pi * (j / A) else pi + pi * (j / A)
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
	return gotowa(em, 0, true)
end

return S
