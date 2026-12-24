--!native
--!optimize 2
-- Woda bramkarza („Tidal Claw”): łapa z piany z poduszkami i pazurami, ciało fali, para, fala-deska, czapka z wody.
-- Wszystko z obłych brył o barwach w wierzchołkach (światło i połysk są narysowane). Przód każdego modelu patrzy w +Z.
local AssetService = game:GetService("AssetService")
local L = require(script.Parent.Klocki)
local gladko, mix, los = L.gladko, L.mix, L.los
local V3, CF, RGB = Vector3.new, CFrame.new, Color3.fromRGB
local sin, cos, abs, pi, min, max, rad = math.sin, math.cos, math.abs, math.pi, math.min, math.max, math.rad
local TAU = 2 * pi
local W = {}
W.BIEL, W.PIANA_C, W.GLEBIA, W.MORSKI, W.TURKUS, W.JASNY = RGB(255, 255, 255), RGB(158, 186, 236), RGB(6, 82, 116), RGB(10, 142, 164), RGB(40, 204, 208), RGB(178, 255, 246)
W.KOSC, W.KOSC_C = RGB(255, 250, 232), RGB(226, 196, 178)
local SW = V3(-0.45, 0.66, 0.60).Unit -- skąd pada światło na rysowany połysk

local function piana(n)
	local s = n:Dot(SW)
	return W.PIANA_C:Lerp(RGB(232, 246, 255), gladko(-0.75, 0.25, s)):Lerp(W.BIEL, gladko(0.15, 0.75, s))
end
local function woda(n) -- gruba, szklista: ciemna od spodu, jasny brzeg i ostry odblask
	local s = n:Dot(SW)
	local c = W.GLEBIA:Lerp(W.MORSKI, gladko(-0.8, 0.0, s)):Lerp(W.TURKUS, gladko(-0.1, 0.75, s))
	return c:Lerp(W.JASNY, 0.40 * gladko(0.55, 0.98, 1 - abs(n.Z))):Lerp(W.BIEL, 0.95 * gladko(0.90, 0.965, s))
end
local function krople(n) -- luźna woda (krople, jęzory, wiadro): jaśniejsza od fali, żeby odcinała się od nocnego nieba
	local s = n:Dot(SW)
	local c = RGB(26, 146, 178):Lerp(RGB(40, 196, 210), gladko(-0.8, -0.1, s)):Lerp(RGB(104, 238, 236), gladko(-0.1, 0.65, s))
	return c:Lerp(W.JASNY, 0.55 * gladko(0.50, 0.98, 1 - abs(n.Z))):Lerp(W.BIEL, gladko(0.86, 0.93, s))
end
W.piana, W.woda = piana, woda

local function siatka(r) local em = AssetService:CreateEditableMesh() L.naroza(em, r) return em end
local function gotowa(em) return L.czesc(em, Enum.Material.SmoothPlastic, 0) end
local function moc(x, p) return if x < 0 then -((-x) ^ p) else x ^ p end
-- obła bryła: promienie r, p = 2 kula, więcej = zaokrąglona kostka; barwa(normalna, położenie); fald(kierunek) → mnożnik promienia
local function bryla(em, cf, r, p, barwa, nu, nv, fald)
	nu, nv = nu or 24, nv or 14
	local v, k = {}, {}
	local function punkt(f, g)
		local d = V3(cos(g) * cos(f), sin(g), cos(g) * sin(f))
		local q = (abs(d.X) ^ p + abs(d.Y) ^ p + abs(d.Z) ^ p) ^ (-1 / p) * (if fald then fald(d) else 1)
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
local function kepa(em, p, r, barwa, ziarno) -- kępa piany: kula z kilkoma łagodnymi garbami
	bryla(em, CF(p), if typeof(r) == "Vector3" then r else V3(r, r, r), 2, barwa or piana, 16, 10, function(d)
		return 1 + 0.07 * sin(4.2 * d.X + (ziarno or 0)) * cos(3.7 * d.Y + 2 * (ziarno or 0)) + 0.05 * sin(6 * d.Z + 3 * (ziarno or 0))
	end)
end
local function rog(em, pkt, prom, barwa) -- zakrzywiony róg z kółek wzdłuż łamanej
	local n, m = #pkt, 12
	local v, k = {}, {}
	local bok = Vector3.xAxis
	for i = 1, n do
		local st = (pkt[min(n, i + 1)] - pkt[max(1, i - 1)]).Unit
		local g = bok:Cross(st).Unit
		v[i], k[i] = {}, {}
		for j = 0, m - 1 do
			local f = j / m * TAU
			local nn = bok * cos(f) + g * sin(f)
			v[i][j], k[i][j] = em:AddVertex(pkt[i] + nn * prom[i]), em:AddColor(barwa(nn, i / n), 1)
		end
	end
	for i = 1, n - 1 do
		for j = 0, m - 1 do
			local q = (j + 1) % m
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i][q], v[i + 1][j]), { k[i][j], k[i][q], k[i + 1][j] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][q], v[i + 1][q]), { k[i + 1][j], k[i][q], k[i + 1][q] })
		end
	end
end

---------------------------------------------------------------- łapa: nadgarstek w zerze, palce w +Y, poduszki ku +Z; wysokość ok. 2
W.PALCE = { { -0.66, 1.12, 24, 0.94 }, { -0.24, 1.36, 8, 1.06 }, { 0.24, 1.36, -8, 1.06 }, { 0.66, 1.12, -24, 0.94 } } -- staw palca x, y, rozchylenie, wielkość
function W.dlon()
	local em = siatka(1.9)
	bryla(em, CF(0, 0.74, -0.06), V3(0.86, 0.72, 0.40), 2.5, piana, 40, 22, function(d) return 1 + 0.035 * sin(7 * d.X + 1) * cos(6 * d.Y) end)
	for i = 1, 11 do -- piana na brzegach dłoni
		local f = mix(-0.12, 1.12, (i - 1) / 10) * pi
		kepa(em, V3(-cos(f) * 0.78, 0.60 + sin(f) * 0.56, -0.10 + 0.10 * los(i, 3)), 0.20 + 0.09 * los(i, 4), piana, i)
	end
	for i = 1, 9 do -- mankiet z piany przykrywa złączenie z falą
		local f = i / 9 * TAU
		kepa(em, V3(cos(f) * 0.62, 0.02 + 0.10 * los(i, 5), sin(f) * 0.34 - 0.05), 0.24 + 0.10 * los(i, 6), piana, i + 20)
	end
	-- wielka poduszka z trzech płatów
	bryla(em, CF(0, 0.76, 0.26), V3(0.42, 0.34, 0.20), 2.2, woda, 30, 16)
	for _, z in { -1, 1 } do bryla(em, CF(0.27 * z, 0.55, 0.25) * CFrame.Angles(0, 0, rad(-18 * z)), V3(0.27, 0.27, 0.19), 2.1, woda, 24, 14) end
	return gotowa(em)
end
function W.palec() -- staw w zerze
	local em = siatka(1.15)
	bryla(em, CF(0, 0.26, -0.02), V3(0.285, 0.42, 0.31), 2.3, piana, 28, 18, function(d) return 1 + 0.03 * sin(8 * d.X + 2) * cos(7 * d.Y) end)
	for i, p in { V3(-0.21, 0.12, 0.05), V3(0.21, 0.14, 0.05), V3(-0.12, 0.60, 0.06), V3(0.13, 0.59, 0.05), V3(0, 0.42, -0.22) } do kepa(em, p, 0.15 + 0.04 * los(i, 9), piana, i * 3) end
	bryla(em, CF(0, 0.20, 0.23), V3(0.195, 0.235, 0.15), 2.1, woda, 24, 14)
	local pkt, prom = {}, {}
	for i = 0, 9 do -- pazur: wychodzi z czubka palca i zagina się w dół
		local s = i / 9
		local f = mix(0.35, 2.35, s)
		pkt[i + 1] = V3(0, 0.40 + 0.34 * sin(f), 0.16 + 0.36 * (1 - cos(f)) * 0.62 + 0.10 * s)
		prom[i + 1] = 0.108 * (1 - s) ^ 0.75 + 0.004
	end
	rog(em, pkt, prom, function(n, s) return W.KOSC_C:Lerp(W.KOSC, gladko(-0.5, 0.4, n:Dot(SW)) * (0.55 + 0.45 * s)):Lerp(W.BIEL, 0.8 * gladko(0.75, 0.97, n:Dot(SW))) end)
	return gotowa(em)
end

---------------------------------------------------------------- piana i para
function W.kepka(ziarno)
	local em = siatka(1.25)
	kepa(em, V3(0, 0, 0), V3(0.86, 0.74, 0.80), piana, ziarno)
	for i = 1, 5 do
		local f = (i + 0.4 * los(i, ziarno)) / 5 * TAU
		kepa(em, V3(cos(f) * 0.58, -0.05 + 0.30 * (los(i, ziarno + 1) - 0.4), sin(f) * 0.50), 0.40 + 0.14 * los(i, ziarno + 2), piana, ziarno + i)
	end
	return gotowa(em)
end
function W.klab(ziarno) -- kłąb pary: ciepła biel u góry, liliowy cień na dole
	local em = siatka(1.35)
	local function para(n) return RGB(186, 182, 228):Lerp(RGB(240, 238, 254), gladko(-0.9, 0.0, n:Dot(SW))):Lerp(RGB(255, 254, 255), gladko(0.0, 0.6, n:Dot(SW))) end
	kepa(em, V3(0, 0, 0), 0.72, para, ziarno)
	for i = 1, 8 do
		local a, b, c = los(i, ziarno), los(i, ziarno + 1), los(i, ziarno + 2)
		local f, z = (i + a) / 8 * TAU, b * 1.5 - 0.6
		local s = math.sqrt(max(0, 1 - z * z))
		kepa(em, V3(cos(f) * s, z * 0.8, sin(f) * s) * 0.66, 0.30 + 0.24 * c, para, ziarno + i)
	end
	return gotowa(em)
end

---------------------------------------------------------------- mała fala z grzywą: x od −1 do 1, wysokość 1, sunie ku −X... profil w ZY, grzywa zawija się ku +Z
function W.grzbiet()
	local em = siatka(1.6)
	local PR = { { -1.10, 0 }, { -0.86, 0.16 }, { -0.62, 0.42 }, { -0.36, 0.72 }, { -0.06, 0.93 }, { 0.22, 1.00 }, { 0.44, 0.93 }, { 0.54, 0.78 }, { 0.46, 0.66 }, { 0.28, 0.62 }, { 0.12, 0.50 }, { 0.08, 0.34 }, { 0.18, 0.18 }, { 0.40, 0.07 }, { 0.72, 0 } }
	local N = 30
	local v, k = {}, {}
	for i = 0, N do
		local x = 2 * i / N - 1
		local e = (1 - abs(x) ^ 2.6) ^ 0.75
		v[i], k[i] = {}, {}
		for j, p in PR do
			local y = p[2] * e * (1 + 0.06 * sin(x * 9))
			v[i][j] = em:AddVertex(V3(x, y, p[1] * (0.45 + 0.55 * e)))
			local sm = 0.5 + 0.5 * sin(x * 21 + 3 * p[2] + 1.5 * sin(x * 8))
			local c = W.GLEBIA:Lerp(W.TURKUS, gladko(0.0, 0.85, p[2])):Lerp(W.JASNY, 0.65 * sm ^ 6)
			if j >= 5 and j <= 9 then c = c:Lerp(W.BIEL, 0.9) end
			k[i][j] = em:AddColor(c, 1)
		end
	end
	for i = 0, N - 1 do
		for j = 1, #PR - 1 do
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i][j + 1], v[i + 1][j]), { k[i][j], k[i][j + 1], k[i + 1][j] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][j + 1], v[i + 1][j + 1]), { k[i + 1][j], k[i][j + 1], k[i + 1][j + 1] })
		end
	end
	for i = 1, 15 do -- grzywa i piana u stóp
		local x = mix(-0.90, 0.90, (i - 0.5) / 15)
		local e = (1 - abs(x) ^ 2.6) ^ 0.75
		kepa(em, V3(x, 0.92 * e, 0.38 * (0.45 + 0.55 * e)), 0.10 + 0.07 * los(i, 7), piana, i)
		kepa(em, V3(x + 0.04, 0.04, 0.66 * (0.45 + 0.55 * e)), 0.09 + 0.07 * los(i, 8), piana, i + 30)
	end
	local m = gotowa(em)
	m.DoubleSided = true
	return m
end

---------------------------------------------------------------- woda na głowie po wiadrze: płaska czapka z naciekami; środek nad czołem, jednostka = kość głowy kota
function W.czapka()
	local em = siatka(1.5)
	bryla(em, CF(0, 0.05, 0), V3(1.12, 0.34, 1.04), 2.5, krople, 34, 12)
	for i = 1, 11 do
		local f = (i + 0.3 * los(i, 5)) / 11 * TAU
		local x, z = cos(f) * 1.06, sin(f) * 0.99
		if z < -0.35 and abs(x) < 0.62 then continue end -- nos i oczy zostają odkryte
		local dl = if z < -0.35 then 0.13 + 0.12 * los(i, 6) else 0.30 + 0.42 * los(i, 6) -- z przodu krótkie, żeby było widać minę
		bryla(em, CF(x, -dl * 0.75, z), V3(0.17, dl, 0.15), 2, krople, 12, 10)
		bryla(em, CF(x, -dl * 1.55, z), V3(0.20, 0.22, 0.19), 2, krople, 12, 10)
	end
	return gotowa(em)
end
function W.kula() -- wielka kropla: wiadro wody i krople unoszące się do księżyca
	local em = siatka(1.05)
	bryla(em, CF(), V3(1, 1, 1), 2, krople, 26, 16)
	return gotowa(em)
end
-- gruba łza rozbryzgu: ostry ogon w zerze, okrągły koniec w +Y, lekko zagięta ku +Z; długość ok. 1
function W.lza()
	local em = siatka(1.2)
	local pkt, prom = {}, {}
	local p, kat = V3(0, 0, 0), -0.12
	for i = 1, 24 do
		local s = (i - 1) / 23
		pkt[i] = p
		kat += 0.62 / 23
		p += V3(0, cos(kat), sin(kat)) / 23
		prom[i] = if s < 0.72 then 0.27 * (0.02 + 0.98 * (s / 0.72) ^ 1.5) else 0.27 * math.sqrt(max(0.0001, 1 - ((s - 0.72) / 0.28) ^ 2))
	end
	rog(em, pkt, prom, function(n, u) return krople((n + V3(0, 1.6 * gladko(0.72, 1, u), 0)).Unit) end)
	return gotowa(em)
end
function W.perla()
	local em = siatka(1.05)
	bryla(em, CF(), V3(1, 1, 1), 2, function(n)
		local s = n:Dot(SW)
		return RGB(150, 196, 226):Lerp(RGB(236, 246, 255), gladko(-0.7, 0.2, s)):Lerp(RGB(255, 236, 240), 0.5 * gladko(0.3, 0.9, 1 - abs(n.Z))):Lerp(W.BIEL, gladko(0.80, 0.95, s))
	end, 18, 12)
	return gotowa(em)
end

---------------------------------------------------------------- ciało fali: gruby strumień po krzywej, jedyna żywa siatka wody
local N, M = 30, 40
local Cialo = {}
Cialo.__index = Cialo
function W.cialo(dom)
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, 100)
	local v = {}
	local k = {}
	for i = 0, N do
		v[i], k[i] = {}, {}
		local u = i / N
		for j = 0, M - 1 do
			local f = j / M * TAU
			v[i][j] = em:AddVertex(V3(i * 0.01, j * 0.01, 0))
			-- smugi prądu biegną wzdłuż fali i lekko się wiją
			local a = sin(5 * f + 2.4 * sin(u * 5 + 1) + 0.8 * sin(3 * f - u * 9))
			local b = sin(9 * f - 3.0 * sin(u * 4) + u * 7)
			local przod = 0.5 + 0.5 * sin(f) -- strona widoczna z boiska
			local c = W.GLEBIA:Lerp(W.MORSKI, gladko(-0.6, 0.5, a + 0.6 * przod - 0.2))
			c = c:Lerp(W.TURKUS, 0.85 * gladko(0.25, 0.95, a) * (0.4 + 0.6 * przod) + 0.35 * u)
			c = c:Lerp(W.JASNY, 0.95 * gladko(0.86, 0.99, a)):Lerp(W.JASNY, 0.75 * gladko(0.90, 1.0, b))
			c = c:Lerp(W.BIEL, math.clamp(gladko(0.80, 1.0, u + 0.05 * a) + 0.95 * gladko(0.09, 0.0, u + 0.03 * a), 0, 1))
			k[i][j] = em:AddColor(c, 1)
		end
	end
	for i = 0, N - 1 do
		for j = 0, M - 1 do
			local q = (j + 1) % M
			em:SetFaceColors(em:AddTriangle(v[i][j], v[i][q], v[i + 1][j]), { k[i][j], k[i][q], k[i + 1][j] })
			em:SetFaceColors(em:AddTriangle(v[i + 1][j], v[i][q], v[i + 1][q]), { k[i + 1][j], k[i][q], k[i + 1][q] })
		end
	end
	local s = setmetatable({ em = L.zywa(em), v = v, C = {}, W = {}, G = {}, A = {}, B = {} }, Cialo)
	s.m = L.czesc(s.em, Enum.Material.SmoothPlastic, 1, true)
	s.m.Name, s.m.DoubleSided, s.m.Parent = "Fala", true, dom
	return s
end
function Cialo:schowaj() if self.m.Transparency < 1 then self.m.Transparency = 1 end end
-- tor(u) → środek; szer(u) → pół szerokości, pół grubości; bok: kierunek szerokości; t: czas (woda faluje)
function Cialo:pokaz(tor, szer, bok, t)
	self.m.Transparency = 0
	local C, Wb, G, A, B = self.C, self.W, self.G, self.A, self.B
	for i = 0, N do
		C[i] = tor(i / N)
		A[i], B[i] = szer(i / N)
	end
	for i = 0, N do
		local st = (C[min(N, i + 1)] - C[max(0, i - 1)])
		st = if st.Magnitude > 1e-4 then st.Unit else Vector3.yAxis
		local w = (bok - st * bok:Dot(st)).Unit
		Wb[i], G[i] = w, w:Cross(st)
	end
	local em, v = self.em, self.v
	for i = 0, N do
		local u = i / N
		for j = 0, M - 1 do
			local f = j / M * TAU
			local c, s = cos(f), sin(f)
			local r = 1 + 0.055 * sin(5 * f + 2.4 * sin(u * 5 + 1)) + 0.045 * sin(3 * f + u * 11 - t * 6.5)
			em:SetPosition(v[i][j], C[i] + Wb[i] * (A[i] * r * c) + G[i] * (B[i] * r * s))
		end
	end
end
-- punkt na powierzchni: u wzdłuż, f kąt (π/2 = strona boiska)
function Cialo:punkt(u, f, od)
	local x = math.clamp(u, 0, 1) * N
	local i = min(N - 1, x // 1)
	x -= i
	local function p(q) return self.C[q] + self.W[q] * ((self.A[q] + (od or 0)) * cos(f)) + self.G[q] * ((self.B[q] + (od or 0)) * sin(f)) end
	return p(i):Lerp(p(i + 1), x)
end
return W
