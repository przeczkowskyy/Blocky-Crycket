--!native
--!optimize 2
-- Złote modele umiejętności bramkarza „Lucky Fortress”: posąg kota szczęścia, łapa-ściana, moneta z kwadratowym otworem, odłamki łapy.
-- Wszystko z obłych brył o barwach w wierzchołkach. Przód każdego modelu patrzy w +Z.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local gladko, mix, los = L.gladko, L.mix, L.los
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, pi, min, max, rad = math.sin, math.cos, math.abs, math.pi, math.min, math.max, math.rad
local TAU = 2 * pi
local Z = {}
local KREM, KREM_C, ZLOTO, ZL_J, ZL_C = RGB(255, 228, 170), RGB(242, 186, 112), RGB(255, 192, 58), RGB(255, 236, 156), RGB(206, 130, 30)
local JADE, JADE_C, KORAL, BRAZ, PAS = RGB(24, 140, 98), RGB(12, 88, 64), RGB(236, 116, 92), RGB(92, 52, 34), RGB(226, 158, 92)
local SW = V3(-0.45, 0.62, 0.64).Unit -- skąd pada światło na rysowany połysk

local function zlota(n) -- złoto: ciemne od spodu, jasny pas od strony światła i na krawędzi widzianej z ukosa
	local s = n:Dot(SW)
	local c = ZL_C:Lerp(ZLOTO, gladko(-0.75, 0.35, s)):Lerp(ZL_J, 0.85 * gladko(0.60, 0.97, s))
	return c:Lerp(ZL_J, 0.35 * gladko(0.62, 0.98, 1 - abs(n.Z)))
end
local function kremowa(n)
	local s = n:Dot(SW)
	return KREM_C:Lerp(KREM, gladko(-0.70, 0.30, s)):Lerp(RGB(255, 252, 240), 0.8 * gladko(0.80, 0.99, s))
end
local function jadeit(n) return JADE_C:Lerp(JADE, gladko(-0.5, 0.5, n:Dot(SW))):Lerp(RGB(120, 220, 170), 0.6 * gladko(0.82, 0.99, n:Dot(SW))) end

-- Odbicie w posadzce to osobna, odwrócona siatka (sam obrót nie zrobi z posągu lustrzanej kopii). `Z.odbicie(budowa)` woła budowę
-- tak, że każdy wierzchołek ma przeciwne Y, a brył jest mniej, bo widać je tylko przez ciemną posadzkę.
local NA_OPAK = false
local ODWR = {}
ODWR.__index = ODWR
function ODWR:AddVertex(p) return self.em:AddVertex(V3(p.X, -p.Y, p.Z)) end
function ODWR:AddColor(k, a) return self.em:AddColor(k, a) end
function ODWR:AddTriangle(a, b, c) return self.em:AddTriangle(a, c, b) end
function ODWR:SetFaceColors(f, k) self.em:SetFaceColors(f, { k[1], k[3], k[2] }) end
local function siatka(r)
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, r)
	return if NA_OPAK then setmetatable({ em = em }, ODWR) else em
end
local function gotowa(em) return L.czesc(if NA_OPAK then em.em else em, Enum.Material.SmoothPlastic, 0) end
function Z.odbicie(budowa)
	NA_OPAK = true
	local w = budowa()
	NA_OPAK = false
	return w
end
local function moc(x, p) return if x < 0 then -((-x) ^ p) else x ^ p end
-- obła bryła: promienie r, p = 2 kula, więcej = zaokrąglona kostka; barwa(normalna, położenie)
local function bryla(em, cf, r, p, barwa, nu, nv)
	nu, nv = nu or 28, nv or 16
	if NA_OPAK then nu, nv = max(8, 0.6 * nu // 1), max(6, 0.6 * nv // 1) end
	local v, k = {}, {}
	local function punkt(f, g)
		local d = V3(cos(g) * cos(f), sin(g), cos(g) * sin(f))
		local q = (abs(d.X) ^ p + abs(d.Y) ^ p + abs(d.Z) ^ p) ^ (-1 / p)
		local n = V3(moc(d.X, p - 1) / r.X, moc(d.Y, p - 1) / r.Y, moc(d.Z, p - 1) / r.Z).Unit
		local w = cf * (d * q * r)
		return em:AddVertex(w), em:AddColor(barwa(cf:VectorToWorldSpace(n), w), 1)
	end
	for j = 0, nv do
		v[j], k[j] = {}, {}
		local g = -pi / 2 + pi * j / nv
		if j == 0 or j == nv then
			v[j][0], k[j][0] = punkt(0, g)
			for i = 1, nu - 1 do v[j][i], k[j][i] = v[j][0], k[j][0] end
		else
			for i = 0, nu - 1 do v[j][i], k[j][i] = punkt(i / nu * TAU, g) end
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
-- pierścień (obroża, mankiet): promienie w bok i w przód, grubość
local function obrecz(em, cf, rx, rz, gr, barwa)
	local nu, nv, v, k = 40, 10, {}, {}
	for i = 0, nu - 1 do
		v[i], k[i] = {}, {}
		local f = i / nu * TAU
		local kier = V3(cos(f), 0, sin(f))
		for j = 0, nv - 1 do
			local g = j / nv * TAU
			local n = kier * cos(g) + Vector3.yAxis * sin(g)
			v[i][j] = em:AddVertex(cf * (V3(cos(f) * rx, 0, sin(f) * rz) + V3(n.X * gr, n.Y * gr * 1.25, n.Z * gr)))
			k[i][j] = em:AddColor(barwa(cf:VectorToWorldSpace(n)), 1)
		end
	end
	for i = 0, nu - 1 do
		for j = 0, nv - 1 do
			local a, b = (i + 1) % nu, (j + 1) % nv
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i][b], v[a][j]), { k[i][j], k[i][b], k[a][j] })
			em:SetFaceColors(em:AddTriangle(v[a][j], v[i][b], v[a][b]), { k[a][j], k[i][b], k[a][b] })
		end
	end
end

---------------------------------------------------------------- moneta: promień 1, kwadratowy otwór
local function moneta(em, cf, r, gr)
	local n = 40
	local function kwadrat(f) local c, s = cos(f), sin(f) return 0.30 / max(abs(c), abs(s)) end
	local P = { { 0, 0.55 }, { 0.10, 0.62 }, { 0.12, 0.42 }, { 0.62, 0.42 }, { 0.66, 0.80 }, { 0.90, 0.88 }, { 1.0, 0.62 } } -- od otworu do brzegu: udział, wysokość
	local B = { ZL_C, ZL_J, RGB(226, 150, 40), RGB(238, 164, 46), ZL_J, ZLOTO, ZL_C }
	local v, k = {}, {}
	for z = 1, 2 do
		local zn = if z == 1 then 1 else -1
		v[z], k[z] = {}, {}
		for q, p in P do
			v[z][q], k[z][q] = {}, {}
			for i = 0, n - 1 do
				local f = i / n * TAU + pi / 4
				local w = mix(kwadrat(f), 1, p[1])
				v[z][q][i] = em:AddVertex(cf * V3(cos(f) * w * r, sin(f) * w * r, zn * p[2] * gr))
				k[z][q][i] = em:AddColor(B[q]:Lerp(RGB(255, 250, 214), if q >= 3 and q <= 4 then 0 else 0.45 * max(0, cos(f - 2.2)) ^ 3), 1)
			end
		end
	end
	local function pas(a, b, ka, kb, odwroc)
		for i = 0, n - 1 do
			local j = (i + 1) % n
			if odwroc then i, j = j, i end
			em:SetFaceColors(em:AddTriangle(a[i], b[i], a[j]), { ka[i], kb[i], ka[j] })
			em:SetFaceColors(em:AddTriangle(a[j], b[i], b[j]), { ka[j], kb[i], kb[j] })
		end
	end
	for z = 1, 2 do
		for q = 1, #P - 1 do pas(v[z][q], v[z][q + 1], k[z][q], k[z][q + 1], z == 2) end
	end
	pas(v[1][#P], v[2][#P], k[1][#P], k[2][#P])
	pas(v[2][1], v[1][1], k[2][1], k[1][1])
end
function Z.moneta() local em = siatka(1.1) moneta(em, CF(), 1, 0.17) return gotowa(em) end

---------------------------------------------------------------- posąg: siedzi, prawa łapa w górze; wysokość ok. 3,9
local GR, GS, GP = V3(1.26, 0.96, 1.0), V3(0, 2.72, 0.05), 2.5 -- głowa: promienie, środek, obłość
Z.SZYJA, Z.NADGARSTEK = V3(0, 1.95, 0), V3(-1.40, 2.42, 0.42)
local function lico(x, y, od) -- punkt na przodzie głowy
	local a = abs(x / GR.X) ^ GP + abs((y - GS.Y) / GR.Y) ^ GP
	return V3(x, y, GS.Z + GR.Z * max(0, 1 - a) ^ (1 / GP) + (od or 0.02))
end
local function kreska(em, pkt, gr, barwa) -- gruba linia na twarzy, zwężona na końcach
	local n, k = #pkt, em:AddColor(barwa, 1)
	local pop
	for i, p in pkt do
		local a, b = pkt[max(1, i - 1)], pkt[min(n, i + 1)]
		local st = (b - a).Unit
		local w = gr * (0.35 + 0.65 * sin(pi * (0.08 + 0.84 * (i - 1) / (n - 1))))
		local bo = Vector2.new(-st.Y, st.X) * w
		local v = { em:AddVertex(lico(p.X + bo.X, p.Y + bo.Y, 0.012)), em:AddVertex(lico(p.X, p.Y, 0.035)), em:AddVertex(lico(p.X - bo.X, p.Y - bo.Y, 0.012)) }
		if pop then
			for q = 1, 2 do
				em:SetFaceColors(em:AddTriangle(pop[q], pop[q + 1], v[q]), { k, k, k })
				em:SetFaceColors(em:AddTriangle(v[q], pop[q + 1], v[q + 1]), { k, k, k })
			end
		end
		pop = v
	end
end
local function luk(x, y, rx, ry, a, b) -- łuk elipsy od kąta a do b
	local t = {}
	for i = 0, 14 do
		local f = rad(mix(a, b, i / 14))
		t[i + 1] = Vector2.new(x + cos(f) * rx, y + sin(f) * ry)
	end
	return t
end
local function kolo(em, x, y, rx, ry, barwa, od) -- płaska plamka na twarzy
	local k = em:AddColor(barwa, 1)
	local s = em:AddVertex(lico(x, y, od))
	local pop, pier
	for i = 0, 26 do
		local f = i / 26 * TAU
		local w = em:AddVertex(lico(x + cos(f) * rx, y + sin(f) * ry, od - 0.006))
		if pop then em:SetFaceColors(em:AddTriangle(s, pop, w), { k, k, k }) end
		pop = w
	end
end
function Z.posag() -- {korpus, glowa, usmiech, szok, ramie, lapka}
	local w = {}
	local em = siatka(3)
	bryla(em, CF(0, 1.02, 0), V3(1.18, 1.10, 1.0), 2.35, function(n, p)
		local c = kremowa(n)
		local pas = gladko(0.10, 0.30, sin(p.Y * 7.5 + 0.6 * p.Z)) * gladko(0.80, 0.98, abs(p.X) / 1.18) -- pręgi na bokach
		return c:Lerp(PAS, 0.85 * pas)
	end, 40, 24)
	for _, z in { -1, 1 } do
		bryla(em, CF(0.56 * z, 0.20, 0.82), V3(0.40, 0.24, 0.42), 2.3, kremowa, 22, 12)
		for q = -1, 1 do bryla(em, CF(0.56 * z + 0.20 * q, 0.22, 1.14), V3(0.12, 0.15, 0.12), 2, kremowa, 12, 8) end
	end
	bryla(em, CF(1.02, 0.98, 0.42) * CFrame.Angles(rad(-18), 0, rad(14)), V3(0.27, 0.62, 0.30), 2.2, kremowa, 20, 14) -- druga łapa leży na brzuchu
	bryla(em, CF(0.92, 0.52, 0.86), V3(0.27, 0.23, 0.26), 2.2, kremowa, 18, 12)
	moneta(em, CF(0, 0.98, 0.99) * CFrame.Angles(rad(-6), 0, 0), 0.56, 0.13)
	obrecz(em, CF(0, 1.98, 0.02), 0.86, 0.74, 0.13, jadeit)
	bryla(em, CF(0, 1.80, 0.90), V3(0.25, 0.25, 0.25), 2, zlota, 22, 14)
	bryla(em, CF(0, 1.77, 0.90), V3(0.262, 0.035, 0.262), 2, function() return ZL_C end, 22, 6)
	bryla(em, CF(0, 1.66, 1.10), V3(0.05, 0.09, 0.05), 2, function() return BRAZ end, 10, 6)
	w.korpus = gotowa(em)

	em = siatka(4)
	bryla(em, CF(GS), GR, GP, function(n, p)
		local c = kremowa(n)
		local pas = 0
		for _, x in { -0.30, 0, 0.30 } do pas = max(pas, (1 - gladko(0.045, 0.085, abs(p.X - x))) * gladko(3.22 + 0.10 * abs(x), 3.32 + 0.10 * abs(x), p.Y) * gladko(-0.35, -0.1, p.Z)) end
		return c:Lerp(PAS, 0.9 * pas)
	end, 44, 26)
	for _, z in { -1, 1 } do -- uszy: obłe trójkąty z koralowym środkiem
		local cf = CF(0.80 * z, 3.46, 0) * CFrame.Angles(0, 0, rad(-16 * z))
		for _, d in { { 0.40, 0.62, 0.26, 0, kremowa }, { 0.25, 0.42, 0.10, 0.17, function() return KORAL end } } do
			local k, v = {}, {}
			for j = 0, 10 do
				local y = j / 10
				local r = (1 - y) ^ 0.72 + 0.10 * (1 - y)
				v[j], k[j] = {}, {}
				for i = 0, 17 do
					local f = i / 18 * TAU
					local n = V3(cos(f), 0.5, sin(f) * 1.4).Unit
					v[j][i] = em:AddVertex(cf * V3(cos(f) * d[1] * r, -0.10 + y * d[2] + (if d[4] > 0 then 0.08 else 0), sin(f) * d[3] * r + d[4]))
					k[j][i] = em:AddColor(d[5](n), 1)
				end
			end
			for j = 0, 9 do
				for i = 0, 17 do
					local q = (i + 1) % 18
					em:SetFaceColors(em:AddTriangle(v[j][i], v[j + 1][i], v[j][q]), { k[j][i], k[j + 1][i], k[j][q] })
					em:SetFaceColors(em:AddTriangle(v[j][q], v[j + 1][i], v[j + 1][q]), { k[j][q], k[j + 1][i], k[j + 1][q] })
				end
			end
		end
	end
	for _, z in { -1, 1 } do -- wąsy i rumieniec są wspólne dla obu min
		for q = 0, 2 do
			local y = 2.66 - 0.15 * q
			kreska(em, { Vector2.new(0.72 * z, y), Vector2.new(0.86 * z, y + 0.012 - 0.012 * q), Vector2.new(1.00 * z, y + 0.02 - 0.03 * q), Vector2.new(1.12 * z, y + 0.02 - 0.055 * q) }, 0.026, PAS)
		end
	end
	w.glowa = gotowa(em)

	em = siatka(4)
	for _, z in { -1, 1 } do kreska(em, luk(0.50 * z, 2.78, 0.25, 0.20, 168, 12), 0.050, BRAZ) end
	kolo(em, 0, 2.60, 0.085, 0.060, KORAL, 0.045)
	for _, z in { -1, 1 } do kreska(em, luk(0.115 * z, 2.50, 0.115, 0.095, 185, 355), 0.030, BRAZ) end
	w.usmiech = gotowa(em)

	em = siatka(4)
	for _, z in { -1, 1 } do
		kolo(em, 0.50 * z, 2.86, 0.215, 0.235, BRAZ, 0.030)
		kolo(em, 0.50 * z, 2.86, 0.165, 0.185, RGB(255, 253, 246), 0.050)
		kolo(em, 0.48 * z, 2.86, 0.060, 0.070, BRAZ, 0.070)
		kreska(em, luk(0.50 * z, 3.13, 0.20, 0.08, 150, 30), 0.034, BRAZ)
	end
	kolo(em, 0, 2.62, 0.085, 0.060, KORAL, 0.045)
	kolo(em, 0, 2.36, 0.150, 0.190, BRAZ, 0.030)
	kolo(em, 0, 2.30, 0.100, 0.100, KORAL, 0.050)
	w.szok = gotowa(em)

	em = siatka(3.4)
	local bark, nad = V3(-0.90, 1.42, 0.22), Z.NADGARSTEK
	bryla(em, CFrame.fromMatrix((bark + nad) / 2, (nad - bark).Unit:Cross(Vector3.zAxis).Unit, (nad - bark).Unit), V3(0.33, 0.80, 0.33), 2.4, function(n, p)
		return kremowa(n):Lerp(PAS, 0.85 * gladko(0.2, 0.4, sin(p.Y * 11)) * gladko(0.2, 0.6, -n.X))
	end, 24, 18)
	w.ramie = gotowa(em)
	em = siatka(1.2) -- środek obrotu w nadgarstku
	bryla(em, CF(0, 0.30, 0.04), V3(0.44, 0.40, 0.38), 2.3, kremowa, 26, 16)
	for q = -1, 1 do bryla(em, CF(0.25 * q, 0.52 - 0.03 * abs(q), 0.24), V3(0.155, 0.20, 0.20), 2.1, kremowa, 16, 10) end
	bryla(em, CF(0, 0.20, 0.36), V3(0.20, 0.15, 0.08), 2.1, function() return KORAL end, 16, 10)
	w.lapka = gotowa(em)
	return w
end

---------------------------------------------------------------- łapa-ściana: stoi palcami do góry, wysokość 2, szerokość ok. 1,7
Z.PALCE = { { -0.60, 1.30, 17 }, { -0.215, 1.58, 5 }, { 0.215, 1.58, -5 }, { 0.60, 1.30, -17 } }
function Z.lapa()
	local em = siatka(2.1)
	bryla(em, CF(0, 0.70, -0.02), V3(0.76, 0.74, 0.31), 3.0, zlota, 44, 24)
	bryla(em, CF(0, 0.66, 0.20), V3(0.50, 0.44, 0.20), 2.2, kremowa, 30, 16)
	for _, z in { -1, 1 } do bryla(em, CF(0.25 * z, 0.47, 0.20), V3(0.28, 0.28, 0.19), 2.1, kremowa, 20, 12) end
	for _, p in Z.PALCE do
		local cf = CF(p[1], p[2], 0) * CFrame.Angles(0, 0, rad(p[3]))
		bryla(em, cf, V3(0.255, 0.38, 0.29), 2.4, zlota, 28, 18)
		bryla(em, cf * CF(0, 0.02, 0.20), V3(0.165, 0.245, 0.14), 2.1, kremowa, 20, 12)
	end
	obrecz(em, CF(0, 0.12, -0.02), 0.62, 0.26, 0.085, jadeit)
	for _, y in { 0.00, 0.24 } do obrecz(em, CF(0, y, -0.02), 0.63, 0.27, 0.035, zlota) end
	return gotowa(em)
end

---------------------------------------------------------------- odłamek łapy: gruba płytka, przód kremowy, boki złote; mieści się w kole o promieniu 1
function Z.odlamek(ziarno)
	local em = siatka(1.2)
	local n = 5 + ziarno % 2
	local kat, prom = {}, {}
	for i = 1, n do kat[i], prom[i] = (i + 0.55 * (los(i, ziarno) - 0.5)) / n * TAU, 0.78 + 0.22 * los(i, ziarno + 9) end
	local W = { { 0.66, 0.34, KREM }, { 0.90, 0.26, ZL_J }, { 1.0, 0.04, ZLOTO }, { 0.96, -0.22, RGB(222, 148, 40) }, { 0.74, -0.36, ZL_C } } -- wielkość, głębokość, barwa
	local function p(q, i, x) -- krawędź lekko obła
		local a = (i - 1) % n + 1
		local b = a % n + 1
		local A, B = V3(cos(kat[a]), sin(kat[a]), 0) * prom[a], V3(cos(kat[b]), sin(kat[b]), 0) * prom[b]
		return (A:Lerp(B, x) * (1 + 0.10 * 4 * x * (1 - x))) * W[q][1] + V3(0, 0, W[q][2])
	end
	local function scianka(a, b, c, ka, kb, kc) em:SetFaceColors(em:AddTriangle(em:AddVertex(a), em:AddVertex(b), em:AddVertex(c)), { ka, kb, kc }) end
	for i = 1, n do
		local t = 0.88 + 0.12 * los(i, ziarno + 4)
		local function b(q) local c = W[q][3] return em:AddColor(Color3.new(c.R * t, c.G * t, c.B * t), 1) end
		local kf, kt = em:AddColor(KREM, 1), em:AddColor(ZL_C, 1)
		for s = 0, 2 do
			local x, y = s / 3, (s + 1) / 3
			scianka(V3(0, 0, 0.38), p(1, i, x), p(1, i, y), kf, kf, kf)
			scianka(V3(0, 0, -0.38), p(5, i, y), p(5, i, x), kt, kt, kt)
			for q = 1, 4 do
				local ka, kb = b(q), b(q + 1)
				scianka(p(q, i, x), p(q + 1, i, x), p(q, i, y), ka, kb, ka)
				scianka(p(q, i, y), p(q + 1, i, x), p(q + 1, i, y), ka, kb, kb)
			end
		end
	end
	return gotowa(em)
end

---------------------------------------------------------------- krąg pędzlem i kropla: jak w strzale „Inkborn Dragon”, ale obrona ma własne
local S = require(script.Parent.Siatki)
local E = S.E
Z.E, Z.kropla = E, S.kropla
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
-- Krąg pociągnięty pędzlem: kilka włosków o własnym kryciu, przerwy tam, gdzie pędzel jest suchy.
function Z.krag(ziarno, szer, barwa, suchy)
	local em = siatka(1.25)
	local n, P = 120, 13
	local c0, c1 = E(barwa), E(barwa:Lerp(RGB(120, 114, 118), 0.45))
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
	local m = L.czesc(em, Enum.Material.Neon, 0.02)
	m.DoubleSided = true
	return m
end
return Z
