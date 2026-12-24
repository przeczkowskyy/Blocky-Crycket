--!optimize 2
-- Boisko na cukierkowej wyspie w niebie: miętowa trawa w pasy, lukrowy brzeg, lizaki, drzewka z waty, kocia publiczność.
-- Ten sam świat co arena Sonic Fracture. Wszystko rysuje klient; rusza się tylko publiczność, chmury i gwiazdy.
local AssetService = game:GetService("AssetService")
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local L = require(Wspolne:WaitForChild("Klocki"))
local S = require(Wspolne:WaitForChild("Siatki"))
local Bramka = require(Wspolne:WaitForChild("Bramka"))
local D = require(script.Parent.BoiskoDane)
local los = L.los
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi, rad, max, abs = math.sin, math.cos, math.pi, math.rad, math.max, math.abs
local GLAD, NEON = Enum.Material.SmoothPlastic, Enum.Material.Neon
local KULA, WALEC, BLOK = Enum.PartType.Ball, Enum.PartType.Cylinder, Enum.PartType.Block
local C = D.CF
local B = {}
B.__index = B

local ROZ, KREM, BLEKIT, LILA, MIETA, CYTRYNA = RGB(248, 134, 208), RGB(255, 240, 250), RGB(120, 196, 250), RGB(172, 138, 244), RGB(116, 224, 196), RGB(255, 216, 120)
local CUKIERKI = { ROZ, BLEKIT, LILA, CYTRYNA, MIETA }

local function gwiazda(kol, wn) -- zaokrąglona gwiazdka z poświatą (kształt z areny Sonic Fracture)
	local em = AssetService:CreateEditableMesh()
	L.naroza(em, 0.72)
	local N = 40
	local a, c, p, z = em:AddColor(S.E(wn), 1), em:AddColor(S.E(kol), 1), em:AddColor(S.E(kol), 0.35), em:AddColor(S.E(kol), 0)
	local function k(j, d)
		local f = j / N * 2 * pi
		local x = abs((f * 5 / (2 * pi)) % 1 - 0.5) * 2
		return V3(sin(f), cos(f), 0) * (0.25 + 0.25 * x ^ 1.35 * (1 - 0.10 * x ^ 8) + d)
	end
	local function troj(q, w, e, kq, kw, ke) em:SetFaceColors(em:AddTriangle(em:AddVertex(q), em:AddVertex(w), em:AddVertex(e)), { kq, kw, ke }) end
	for j = 0, N - 1 do
		local a0, a1, b0, b1, c0, c1 = k(j, -0.05), k(j + 1, -0.05), k(j, 0), k(j + 1, 0), k(j, 0.12), k(j + 1, 0.12)
		troj(Vector3.zero, a0, a1, a, a, a)
		troj(a0, b0, b1, c, c, c)
		troj(a0, b1, a1, c, c, c)
		troj(b0, c0, c1, p, z, z)
		troj(b0, c1, b1, p, z, p)
	end
	local m = L.czesc(em, NEON, 0.02)
	m.DoubleSided = true
	return m
end

-- Klocki, z których stoi boisko i poczekalnia. barwy: lista { część, kolor }, z której korzysta noc (nil: część nie zmienia barwy).
function B.klocki(dom, barwy)
	local k = {}
	function k.b(rozm, kolor, cf, ksz, mat, przezr)
		local p = Instance.new("Part")
		p.Shape = ksz or BLOK
		p.Size, p.Color, p.Material, p.Transparency = rozm, kolor, mat or GLAD, przezr or 0
		p.CFrame = C * cf
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = dom
		if barwy then table.insert(barwy, { p = p, k = kolor, x = 0 }) end
		return p
	end
	function k.elipsa(rozm, kolor, cf)
		local p = k.b(V3(1, 1, 1), kolor, cf)
		local m = Instance.new("SpecialMesh")
		m.MeshType, m.Scale, m.Parent = Enum.MeshType.Sphere, rozm, p
		return p
	end
	local b = k.b
	function k.lizak(p, r, k1, k2)
		b(V3(r * 2.8, r * 0.18, r * 0.18), KREM, CF(p + V3(0, r * 1.4, 0)) * KAT(0, 0, pi / 2), WALEC)
		for j = 0, 3 do b(V3(r * (0.36 + 0.04 * j), r * (2 - 0.5 * j), r * (2 - 0.5 * j)), if j % 2 == 0 then k1 else k2, CF(p + V3(0, r * 3.2, 0)) * KAT(0, pi / 2, 0), WALEC) end
	end
	function k.wata(p, r, kol)
		b(V3(2.6 * r, 0.42 * r, 0.42 * r), RGB(214, 160, 206), CF(p + V3(0, 1.2 * r, 0)) * KAT(0, 0, pi / 2), WALEC)
		for j = 1, 6 do
			local f = j / 6 * 2 * pi
			b(V3(1.75, 1.75, 1.75) * r, kol:Lerp(KREM, 0.35 * los(j, 7)), CF(p + V3(cos(f) * 0.8, 2.8 + 0.6 * sin(f * 2), sin(f) * 0.8) * r), KULA)
		end
		b(V3(1.7, 1.7, 1.7) * r, kol:Lerp(KREM, 0.4), CF(p + V3(0, 3.7 * r, 0)), KULA)
	end
	return k
end

function B.nowe(rodzic)
	local dom = Instance.new("Folder")
	dom.Name = "Boisko"
	local s = setmetatable({ dom = dom, kibice = {}, chmury = {}, gwiazdy = {}, radosc = 0, barwy = {} }, B)
	local kl = B.klocki(dom, s.barwy)
	local b, elipsa, lizak, wata = kl.b, kl.elipsa, kl.lizak, kl.wata
	local G, SR = RGB(58, 74, 190), RGB(122, 104, 226)
	local niebo = S.niebo(230, -230, 230, { { 0, RGB(120, 92, 214) }, { 0.36, RGB(186, 104, 214) }, { 0.5, RGB(236, 128, 206) }, { 0.60, RGB(150, 104, 222) }, { 0.74, RGB(84, 88, 212) }, { 1, G } }, true)
	-- środek nieba leży daleko za bramką, bo przezroczyste siatki rysują się od najdalszego środka: efekty zostają przed nim
	niebo.Name, niebo.Size, niebo.CFrame, niebo.Parent = "Niebo", niebo.Size * 2.4, C * CF(0, 0, -260), dom
	s.niebo = niebo
	-- nieba na czas skilla czekają za zwykłym: ono przygasa, a one się odsłaniają
	s.nieba = {}
	for nazwa, g in {
		noc = { { 0, RGB(26, 18, 62) }, { 0.40, RGB(44, 28, 96) }, { 0.5, RGB(112, 52, 146) }, { 0.56, RGB(58, 34, 118) }, { 0.70, RGB(32, 24, 84) }, { 1, RGB(18, 14, 48) } },
		papier = { { 0, RGB(150, 128, 98) }, { 0.46, RGB(176, 152, 116) }, { 0.5, RGB(204, 180, 142) }, { 0.58, RGB(186, 160, 122) }, { 1, RGB(140, 114, 84) } },
	} do
		local m = S.niebo(230, -230, 230, g, true)
		m.Name, m.Size, m.CFrame, m.Transparency, m.Parent = "Niebo_" .. nazwa, m.Size * 2.5, C * CF(0, 0, -260), 1, dom
		s.nieba[nazwa] = m
	end

	-- wyspa: trawa w pasy, lukrowy brzeg, warstwy ciasta pod spodem
	local SZ, DL = D.SZER, D.DL
	local JASNA, CIEMNA = RGB(122, 222, 140), RGB(98, 204, 126)
	local W, H = SZ + 13, DL + 13 -- połowa wyspy
	b(V3(2 * W, 1, 2 * H), RGB(110, 214, 132), CF(0, -0.56, 0))
	for i = 0, 9 do
		local dz = 2 * DL / 10
		b(V3(2 * SZ, 0.08, dz), if i % 2 == 0 then JASNA else CIEMNA, CF(0, -0.04, -DL + dz * (i + 0.5)))
	end
	for _, q in { { V3(2 * W + 2.4, 1.5, 2.4), CF(0, -0.95, H) }, { V3(2 * W + 2.4, 1.5, 2.4), CF(0, -0.55, -H) }, { V3(2.4, 1.5, 2 * H), CF(W, -0.55, 0) }, { V3(2.4, 1.5, 2 * H), CF(-W, -0.55, 0) } } do b(q[1], KREM, q[2]) end
	for i = 0, 43 do -- krople lukru spływające z brzegu
		local f = i / 44 * 4
		local bok, u = math.floor(f), f % 1 * 2 - 1
		local p = if bok == 0 then V3(u * W, 0, H + 1.1) elseif bok == 1 then V3(u * W, 0, -H - 1.1) elseif bok == 2 then V3(W + 1.1, 0, u * H) else V3(-W - 1.1, 0, u * H)
		local dl = 1.4 + 2.6 * los(i, 3)
		b(V3(dl, 1.5, 1.5), KREM, CF(p + V3(0, -0.9 - dl / 2 + 0.4, 0)) * KAT(0, 0, pi / 2), WALEC)
		b(V3(1.5, 1.5, 1.5), KREM, CF(p + V3(0, -0.9 - dl + 0.4, 0)), KULA)
	end
	for j = 1, 6 do
		local x = 1 - 0.13 * j
		b(V3(2 * W * x, 5, 2 * H * x), (if j % 2 == 1 then RGB(238, 146, 206) else RGB(188, 128, 226)):Lerp(RGB(112, 92, 200), j / 8), CF(0, 1.4 - 4.4 * j, 0))
	end

	-- linie boiska
	local BIEL = RGB(255, 250, 255)
	local function linia(rozm, cf) b(rozm, BIEL, cf) end
	linia(V3(2 * SZ, 0.03, 0.36), CF(0, 0.015, -DL + 1))
	linia(V3(2 * SZ, 0.03, 0.36), CF(0, 0.015, DL - 1))
	linia(V3(0.36, 0.03, 2 * DL - 2), CF(SZ - 0.2, 0.015, 0))
	linia(V3(0.36, 0.03, 2 * DL - 2), CF(-SZ + 0.2, 0.015, 0))
	local function luk(sr, r, od, do_, n)
		for i = 0, n - 1 do
			local f = od + (do_ - od) * (i + 0.5) / n
			linia(V3(r * abs(do_ - od) / n * 1.04, 0.03, 0.36), CF(sr + V3(cos(f) * r, 0.018, sin(f) * r)) * KAT(0, pi / 2 - f, 0))
		end
	end
	luk(V3(0, 0, -DL + 1), 10.5, 0, pi, 30)
	luk(D.PILKA * V3(1, 0, 1), 7, 0, 2 * pi, 44)
	for i, k in { ROZ, KREM, ROZ } do b(V3(0.05 + 0.02 * i, 2.6 - 0.7 * i, 2.6 - 0.7 * i), k, CF(D.PILKA.X, 0.01, D.PILKA.Z) * KAT(0, 0, pi / 2), WALEC) end

	-- płotek z cukrowych lasek: słupki w paski i wstążka
	local function plotek(a, c, n)
		for i = 0, n do
			local p = a:Lerp(c, i / n)
			for j = 0, 3 do b(V3(0.5, 0.62, 0.62), if j % 2 == 0 then ROZ else KREM, CF(p + V3(0, 0.25 + 0.5 * j, 0)) * KAT(0, 0, pi / 2), WALEC) end
			b(V3(0.9, 0.9, 0.9), CUKIERKI[i % 5 + 1], CF(p + V3(0, 2.3, 0)), KULA)
		end
		local sr, dl = (a + c) / 2, (c - a).Magnitude
		b(V3(0.26, 0.42, dl), KREM, CFrame.lookAt(sr + V3(0, 1.35, 0), c + V3(0, 1.35, 0)))
	end
	local PX, PZ = SZ + 1.6, DL + 1.2
	plotek(V3(-PX, 0, PZ), V3(-PX, 0, -PZ), 11)
	plotek(V3(PX, 0, PZ), V3(PX, 0, -PZ), 11)
	for _, z in { -1, 1 } do plotek(V3(z * PX, 0, PZ), V3(z * 6.4, 0, PZ), 4) end -- przerwa na bramę z poczekalni
	plotek(V3(-PX, 0, -PZ - 1.4), V3(-9.5, 0, -PZ - 1.4), 3)
	plotek(V3(PX, 0, -PZ - 1.4), V3(9.5, 0, -PZ - 1.4), 3)

	-- lizaki, drzewka z waty, żelki
	for _, z in { -1, 1 } do
		lizak(V3(z * 14, 0, -H + 5), 2.6, ROZ, KREM)
		lizak(V3(z * 24, 0, -H + 3.4), 3.4, BLEKIT, KREM)
		lizak(V3(z * (W - 4), 0, 22), 2.2, LILA, KREM)
		wata(V3(z * 19, 0, -H + 4), 1.7, RGB(250, 150, 220))
		wata(V3(z * (W - 4.5), 0, -H + 6), 2.3, RGB(150, 200, 250))
		wata(V3(z * (W - 4.5), 0, 30), 2.0, RGB(250, 160, 226))
	end
	-- świecący łuk za bramką
	for warstwa = 0, 1 do
		local r = 17 - warstwa * 1.5
		for i = 0, 23 do
			local f = (i + 0.5) / 24 * pi
			b(V3(if warstwa == 0 then 2.0 else 0.5, r * pi / 24 * 1.08, if warstwa == 0 then 2.0 else 2.3), if warstwa == 1 then RGB(150, 232, 250) else ({ ROZ, KREM, BLEKIT, KREM })[i % 4 + 1],
				CF(cos(f) * r, sin(f) * r - 0.5, -H + 1) * KAT(0, 0, f), nil, if warstwa == 1 then NEON else GLAD)
		end
	end

	-- kocia publiczność: głowy na ławkach po obu stronach, podskakują, a po golu szaleją
	for _, z in { -1, 1 } do
		for rz = 0, 1 do
			b(V3(3.0, 1.0 + 1.5 * rz, 34), if rz == 0 then LILA else RGB(146, 116, 226), CF(z * (SZ + 5.6 + 3 * rz), 0.5 + 0.75 * rz, -4))
			for i = 1, 7 do
				local nr = #s.kibice + 1
				local futro = ({ RGB(244, 150, 66), RGB(250, 240, 236), RGB(116, 108, 140), RGB(250, 190, 210), RGB(160, 200, 246), RGB(236, 200, 130) })[(nr * 5) % 6 + 1]
				local baza = C * CF(z * (SZ + 5.6 + 3 * rz), 1.0 + 1.5 * rz, -4 + (i - 4) * 4.7 + 1.4 * los(nr, 5)) * KAT(0, z * pi / 2, 0)
				local cz = {}
				local function k(rozm, kolor, cf, ksz)
					local p = b(rozm, kolor, CF(), ksz)
					table.insert(cz, { p = p, cf = cf })
				end
				k(V3(1.7, 1.1, 1.3), CUKIERKI[nr % 5 + 1], CF(0, 0.55, 0))
				k(V3(2.3, 1.8, 1.7), futro, CF(0, 1.95, 0))
				for _, x in { -1, 1 } do
					k(V3(0.7, 0.7, 0.4), futro, CF(0.72 * x, 2.95, 0) * KAT(0, 0, pi / 4))
					k(V3(0.26, 0.42, 0.1), RGB(40, 28, 52), CF(0.52 * x, 2.02, -0.87))
				end
				k(V3(0.9, 0.5, 0.1), KREM, CF(0, 1.55, -0.87))
				s.kibice[nr] = { baza = baza, cz = cz, f = los(nr, 9) * 6, w = 0.8 + 0.5 * los(nr, 10) }
			end
		end
	end

	-- tło: chmury pod wyspą i dookoła, latające wyspy, gwiazdki
	local function chmura(p, r, n, ton)
		for j = 1, n do
			local a, d, e = los(j + ton, 111), los(j + ton, 112), los(j + ton, 113)
			local u = (j - 0.5) / n * 2 - 1
			local q = r * (0.42 + 0.30 * a) * (1 - 0.45 * u * u)
			elipsa(V3(2.6 * q, 1.84 * q, 2 * q), RGB(255, 186, 232):Lerp(RGB(200, 150, 250), 0.1 + 0.7 * d), CF(p + V3(u * r * 2.1, q * 0.55 + r * 0.35 * e * (1 - u * u), (e - 0.5) * r * 0.8)))
		end
	end
	for i = 1, 15 do
		local a, c = los(i, 114), los(i, 115)
		local f = pi * (0.02 + 0.96 * (i - 0.5) / 15)
		chmura(V3(cos(f) * 168, -22 + 8 * c, -sin(f) * 168), 17 + 10 * a, 6, i * 9)
	end
	for i, w in { V3(-92, 60, -165), V3(-30, 84, -180), V3(46, 72, -170), V3(112, 78, -150) } do chmura(w, 9 + 5 * los(i, 116), 5, 200 + i * 9) end
	for i, w in { { V3(-62, 24, -96), 11 }, { V3(66, 30, -104), 12 }, { V3(-24, 44, -140), 8 }, { V3(28, 38, -128), 7 }, { V3(-100, 46, -120), 12 }, { V3(104, 52, -128), 11 } } do
		local c, r = w[1], w[2]
		elipsa(V3(r * 2.1, r * 0.5, r * 1.8), RGB(126, 220, 186), CF(c))
		elipsa(V3(r * 2.0, r * 0.5, r * 1.7), RGB(250, 170, 224), CF(c - V3(0, r * 0.12, 0)))
		for j = 1, 5 do
			local a, rr = los(i, j + 70), r * (1.3 - 0.20 * j)
			b(V3(rr, r * 0.5, rr * 0.9), RGB(184, 138, 226):Lerp(RGB(116, 100, 200), j / 6), CF(c + V3((a - 0.5) * r * 0.4, -r * 0.28 * j, 0)) * KAT(0.1 * a, a * 6, 0.1))
		end
		lizak(c + V3(r * 0.45, r * 0.2, 0), r * 0.22, CUKIERKI[i % 5 + 1], KREM)
		wata(c + V3(-r * 0.4, r * 0.2, 0), r * 0.20, if i % 2 == 0 then RGB(250, 160, 226) else RGB(150, 206, 250))
	end
	local wz = { gwiazda(RGB(255, 206, 120), RGB(255, 250, 220)), gwiazda(RGB(255, 120, 214), RGB(255, 214, 246)), gwiazda(RGB(110, 226, 255), RGB(214, 246, 255)) }
	for i, w in { { V3(-34, 20, -58), 5 }, { V3(33, 22, -60), 5.5 }, { V3(-13, 31, -90), 6 }, { V3(17, 35, -96), 5 }, { V3(56, 34, -84), 7 }, { V3(-58, 38, -84), 7 }, { V3(2, 46, -110), 6 } } do
		local m = wz[i % 3 + 1]:Clone()
		m.Name, m.Size, m.Parent = "Gwiazda", m.Size * w[2], dom
		s.gwiazdy[i] = { m = m, p = w[1], f = i * 1.7 }
	end
	for _, m in wz do m:Destroy() end

	-- bramka z żywą siatką i piłka z miękkim cieniem
	s.domBramki = Instance.new("Folder")
	s.domBramki.Name, s.domBramki.Parent = "Bramka", dom
	s.bramka = Bramka.nowa(s.domBramki, C * D.BRAMKA)
	local pm = S.pilka()
	pm.Name, pm.Parent = "Pilka", dom
	s.pilka = { m = pm, b = pm.Size * (2 * D.RP) }
	s.cien = b(V3(0.04, 1.7, 1.7), RGB(38, 62, 96), CF(0, 0.05, 0), WALEC, nil, 0.6)
	dom.Parent = rodzic
	return s
end
-- p: środek piłki w układzie boiska, obr: jej obrót
function B:ustawPilke(p, obr)
	self.pilka.m.Size, self.pilka.m.CFrame = self.pilka.b, C * CF(p) * obr
	local g = 1.7 / (1 + max(0, p.Y - D.RP) * 0.10)
	self.cien.Size = V3(0.04, g, g)
	self.cien.CFrame = C * CF(p.X, 0.055, p.Z) * KAT(0, 0, pi / 2)
end
-- Na czas skilla bramkę i piłkę rysuje pojedynek (te same miejsca), więc te z boiska znikają.
function B:oddaj(tak)
	local gdzie = if tak then nil else self.dom
	self.domBramki.Parent, self.pilka.m.Parent, self.cien.Parent = gdzie, gdzie, gdzie
end
-- NASTRÓJ: od kotka rozlewa się noc (albo papier u smoka), a po wyniku od bramki wracają zwykłe barwy. Boisko zostaje to samo.
local NASTROJE = {
	noc = function(k) return Color3.new(0.030 + 0.30 * k.R, 0.024 + 0.25 * k.G, 0.085 + 0.50 * k.B) end,
	papier = function(k)
		local j = 0.52 + 0.50 * (0.30 * k.R + 0.55 * k.G + 0.15 * k.B)
		return Color3.new(math.min(1, 0.96 * j), math.min(1, 0.87 * j), math.min(1, 0.70 * j)):Lerp(k, 0.06)
	end,
}
local BRZEG = 14 -- szerokość brzegu fali barw
function B:nastroj(rodzaj, skad, dokad) -- skad, dokad: punkty w świecie, z których rusza noc i z których wraca dzień
	self.rodzaj = rodzaj
	local f = NASTROJE[rodzaj]
	for _, b in self.barwy do
		local p = b.p.Position
		b.a, b.b, b.n = (p - skad).Magnitude, (p - dokad).Magnitude, f(b.k)
	end
end
function B:fala(r1, r2) -- promień nocy i promień powrotu dnia
	if r1 == self.r1 and r2 == self.r2 then return end
	self.r1, self.r2 = r1, r2
	for _, b in self.barwy do
		local x = math.clamp((r1 - b.a) / BRZEG, 0, 1) * (1 - math.clamp((r2 - b.b) / BRZEG, 0, 1))
		if abs(x - b.x) > 0.012 or (x ~= b.x and (x == 0 or x == 1)) then
			b.x = x
			b.p.Color = b.k:Lerp(b.n, x)
		end
	end
	local x = math.clamp((r1 - 20) / 90, 0, 1) * (1 - math.clamp((r2 - 20) / 90, 0, 1))
	self.niebo.Transparency = x
	for nazwa, m in self.nieba do m.Transparency = if nazwa == self.rodzaj and x > 0 then 0 else 1 end
	return x
end
-- radosc: 0–1, jak bardzo skacze publiczność
function B:ustaw(t, radosc)
	for _, k in self.kibice do
		local h = abs(sin(t * (2.2 * k.w + 4.5 * radosc) + k.f)) * (0.16 + 1.5 * radosc)
		local cf = k.baza * CF(0, h, 0) * KAT(0, 0, 0.05 * sin(t * 1.7 * k.w + k.f) * (1 + 2 * radosc))
		for _, c in k.cz do c.p.CFrame = cf * c.cf end
	end
	for _, g in self.gwiazdy do g.m.CFrame = C * CF(g.p + V3(0, 0.8 * sin(t * 0.9 + g.f), 0)) * KAT(0, 0, 0.22 * sin(t * 0.7 + g.f)) end
end
return B
