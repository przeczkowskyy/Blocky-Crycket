--!optimize 2
-- BOISKO STREFY. Tu jest wszystko, co wspólne: niebo, wyspa, murawa z liniami, trybuny z kotami, bramka, piłka i nastroje skilli.
-- Wystrój, barwy i ozdoby każdej strefy leżą w Strefy/<id>.luau (trawa, pustynia, candy). Rysuje klient.
--   local s = Boisko.nowe(workspace, "trawa")   -- oddaje klatki w czasie budowy
--   s:ustaw(t, radosc), s:ustawPilke(p, obr), s:oddaj(tak), s:nastroj(rodzaj, skad, dokad), s:fala(r1, r2)
--   s:pokaz(tak): chowa całe boisko razem z niebem, s:usun(): zwalnia wszystko
-- UWAGA dla stref: kamera stoi 21 za kotkiem i 13.5 nad ziemią, więc za z = 47 (|x| < 48) nic nie może być wyższe niż płot (2.5).
--   s.SWIATLO: światło strefy (te same klucze co SWIATLO w init.client.luau) albo nil
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local L = require(Wspolne:WaitForChild("Klocki"))
local S = require(Wspolne:WaitForChild("Siatki"))
local Bramka = require(Wspolne:WaitForChild("Bramka"))
local D = require(script.Parent.BoiskoDane)
local Strefy = script.Parent:WaitForChild("Strefy")
local Bryly = require(Strefy:WaitForChild("Bryly"))
local O = require(Strefy:WaitForChild("Ozdoby"))
local los = L.los
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi, max, min, abs = math.sin, math.cos, math.pi, math.max, math.min, math.abs
local KULA, WALEC, GLAD = Enum.PartType.Ball, Enum.PartType.Cylinder, Enum.Material.SmoothPlastic
local C = D.CF
local SZ, DL, TYL = D.SZER, D.DL, D.TYL
local B = {}
B.__index = B

local W = { x = SZ + 13, z0 = -DL - 13, z1 = TYL + 13 } -- brzegi wyspy
W.sr, W.gl = (W.z0 + W.z1) / 2, (W.z1 - W.z0) / 2
B.WYSPA = W
local PX, PZ0, PZ1 = SZ + 1.6, -DL - 1.2, TYL + 1.2 -- płot

-- Klocki boiska: Bryly.klocki w układzie boiska oraz lizak i wata z samych części (prosty zestaw dla innych plików).
function B.klocki(dom, barwy)
	local k = Bryly.klocki(dom, barwy, C)
	local KREM = RGB(255, 240, 250)
	function k.lizak(p, r, k1, k2)
		k.b(V3(r * 2.8, r * 0.18, r * 0.18), KREM, CF(p + V3(0, r * 1.4, 0)) * KAT(0, 0, pi / 2), WALEC)
		for j = 0, 3 do k.b(V3(r * (0.36 + 0.04 * j), r * (2 - 0.5 * j), r * (2 - 0.5 * j)), if j % 2 == 0 then k1 else k2, CF(p + V3(0, r * 3.2, 0)) * KAT(0, pi / 2, 0), WALEC) end
	end
	function k.wata(p, r, kol)
		k.b(V3(2.6 * r, 0.42 * r, 0.42 * r), RGB(214, 160, 206), CF(p + V3(0, 1.2 * r, 0)) * KAT(0, 0, pi / 2), WALEC)
		for j = 1, 6 do
			local f = j / 6 * 2 * pi
			k.b(V3(1.75, 1.75, 1.75) * r, kol:Lerp(KREM, 0.35 * los(j, 7)), CF(p + V3(cos(f) * 0.8, 2.8 + 0.6 * sin(f * 2), sin(f) * 0.8) * r), KULA)
		end
		k.b(V3(1.7, 1.7, 1.7) * r, kol:Lerp(KREM, 0.4), CF(p + V3(0, 3.7 * r, 0)), KULA)
	end
	return k
end

---------------------------------------------------------------- części wspólne
local function wyspa(w, st)
	local ob = Bryly.prost(W.x, W.gl, 9, 7, 2.6)
	w("obrzeze", st.obrzeze):placek(CF(), ob, { { -0.6, -1.6 }, { 0, -1.2 }, { 0.12, -0.6 }, { -0.1, -0.2 }, { -0.6, -0.085 } })
	-- brzeg: lukier, darń albo piasek spływający z krawędzi
	local function kropla(_, i) return -1.7 - st.krople * (0.5 + 0.5 * sin(i * 1.05)) ^ 2 * (0.55 + 0.45 * los(i // 6, 3)) end
	w("brzeg", st.brzeg):cien(0.84, 1):placek(CF(), ob, { { -0.6, -1.9 }, { 0.5, kropla }, { 1.1, function(o, i) return kropla(o, i) + 0.45 end }, { 1.25, -1.2 }, { 0.95, -0.5 }, { 0.3, -0.36 }, { -0.4, -0.5 } }, false)
	for i, q in { { -0.6, -6.5, 0, -1.2 }, { -4.8, -12, -3.8, -6.1 }, { -10.5, -18, -9, -11 }, { -19, -26, -16, -17 } } do
		w("warstwa" .. i, st.warstwy[i]):cien(0.72, 1):placek(CF(), ob, { { q[1] - 2, q[2] - 0.6 }, { q[1] - 0.4, q[2] }, { q[3], q[2] + 1.6 }, { q[3], q[4] } })
	end
end
local GR = 0.018 -- wysokość linii nad murawą
local function linie(k, kol)
	k.wzor("linieBramki", function(w)
		w("l", kol):plama(CF(0, GR, 0), Bryly.prost(SZ, 0.18, 0.02, 1)):luk(CF(0, GR + 0.004, 0), 10.5, 0.36, 0, pi, 36)
	end)
	k.wzor("linieSrodka", function(w)
		w("l", kol):plama(CF(0, GR, 0), Bryly.prost(SZ, 0.18, 0.02, 1)):luk(CF(0, GR + 0.004, 0), 7.6, 0.36, 0, 2 * pi, 48)
	end)
	k.wzor("linieStartu", function(w) w("l", kol):luk(CF(0, GR + 0.004, 0), 7, 0.36, 0, 2 * pi, 44) end)
	k.daj("linieBramki", CF(0, 0, -DL + 1))
	k.daj("linieSrodka", CF(0, 0, (TYL - DL) / 2))
	k.daj("linieStartu", CF(D.PILKA * V3(1, 0, 1)))
	k.b(V3(2 * SZ, 0.03, 0.36), kol, CF(0, GR - 0.015, TYL - 1))
	local dl = (TYL + DL - 2) / 4
	for _, x in { -1, 1 } do for i = 0, 3 do k.b(V3(0.36, 0.03, dl), kol, CF(x * (SZ - 0.2), GR - 0.015, -DL + 1 + dl * (i + 0.5))) end end
end
local function rogi(k, kol) -- chorągiewki w rogach murawy
	k.wzor("rogP", function(w)
		w("kij", RGB(255, 250, 244)):cien(0.8, 1):walec(CF(0, 1.5, 0), 0.09, 3.2, 0.04, 7):kula(CF(0, 3.15, 0), V3(0.3, 0.3, 0.3), 7, 5)
		w("flaga", kol):cien(0.86, 1):plachta(CF(0, 2.5, 0), { { V3(0, -0.5, 0), V3(0.6, -0.3, 0.12), V3(1.25, -0.06, 0) }, { V3(0, 0.5, 0), V3(0.6, 0.34, 0.12), V3(1.25, 0.06, 0) } })
	end)
	for _, x in { -1, 1 } do for _, z in { -DL + 1, TYL - 1 } do k.daj("rogP", CF(x * (SZ - 0.2), 0, z) * KAT(0, if x > 0 then pi - 0.4 else 0.4, 0), if z > 0 then 0.72 else nil) end end
end
-- płot dookoła murawy: slupek(p, nr) i przeslo(a, b, nr); za bramką zostaje przerwa na obrony
local function plot(co, slupek, przeslo)
	local nr = 0
	local function bok(a, b)
		local n = max(1, math.round((b - a).Magnitude / co))
		for i = 0, n do
			nr += 1
			slupek(a:Lerp(b, i / n), nr)
			if i < n then przeslo(a:Lerp(b, i / n), a:Lerp(b, (i + 1) / n), nr) end
		end
	end
	for _, x in { -1, 1 } do
		bok(V3(x * PX, 0, PZ1), V3(x * PX, 0, PZ0))
		bok(V3(x * (PX - co * 0.5), 0, PZ0 - 1.4), V3(x * 9.5, 0, PZ0 - 1.4))
	end
	for _, x in { -1, 1 } do bok(V3(x * (PX - co * 0.5), 0, PZ1), V3(x * 13, 0, PZ1)) end -- środek pusty: stoi tam kamera gracza
end
local function trybuny(s, k, st)
	k.wzor("trybuna", function(w) w("t", RGB(255, 255, 255)):cien(0.78, 1):pudlo(CF(0, 0.5, 0), V3(3.1, 1.2, 66), 0.3) end)
	for _, x in { -1, 1 } do
		for rz = 0, 1 do
			k.daj("trybuna", CF(x * (SZ + 5.6 + 3 * rz), 0, 12), V3(1, 1 + 1.3 * rz, 1), { t = st.trybuny[rz + 1] })
			for i = 1, 11 do
				local nr = #s.kibice + 1
				local cf = CF(x * (SZ + 5.4 + 3 * rz), if rz == 0 then 1.05 else 2.45, 12 + (i - 6) * 5.8 + 1.4 * los(nr, 5) + 2.2 * rz - 1.1) * KAT(0, x * pi / 2, 0)
				local o = k.daj("kibic", cf, 0.94 + 0.14 * los(nr, 8), { futro = st.futra[(nr * 5) % #st.futra + 1], koszulka = st.koszulki[nr % #st.koszulki + 1] })
				s.kibice[nr] = { baza = C * cf, cz = o.cz, f = los(nr, 9) * 6, w = 0.8 + 0.5 * los(nr, 10) }
			end
		end
	end
	for _, x in { -1, 1 } do k.cien(CF(x * (SZ + 7), 0, 12), 5.4, 35, 0.3) end
end

function B.nowe(rodzic, strefa)
	strefa = strefa or "candy"
	local plik = Strefy:FindFirstChild(strefa) or Strefy:WaitForChild(strefa, 5)
	if not plik then
		warn("Boisko: brak strefy " .. strefa .. ", stawiam candy")
		plik = Strefy:WaitForChild("candy")
	end
	local st = require(plik)
	local dom = Instance.new("Folder")
	dom.Name = "Boisko"
	local s = setmetatable({ dom = dom, rodzic = rodzic, strefa = strefa, kibice = {}, ruch = {}, barwy = {}, radosc = 0, SWIATLO = st.SWIATLO }, B)
	local k = B.klocki(dom, s.barwy)
	s.kl = k
	k.wzor("wyspa", function(w) wyspa(w, st) end)
	O.daj(k, { "kibic", "chmura" })
	O.daj(k, st.ozdoby)
	st.wzory(k)

	-- środek nieba leży daleko za bramką, bo przezroczyste siatki rysują się od najdalszego środka: efekty zostają przed nim
	local pasy = st.niebo
	if st.jasne then -- jasne nieba: barwy z ekranu przeliczone na Neon, inaczej wychodzą białe
		pasy = {}
		for i, q in st.niebo do pasy[i] = { q[1], S.E(q[2]) } end
	end
	local niebo = S.niebo(230, -230, 230, pasy, true)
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

	-- wyspa i murawa w pasy (każdy z dwóch kawałków, żeby fala barw szła płynnie)
	k.daj("wyspa", CF(0, 0, W.sr))
	local n = 14
	local dz = (TYL + DL) / n
	for i = 0, n - 1 do
		for _, x in { -1, 1 } do k.b(V3(SZ, 0.08, dz), st.pasy[i % 2 + 1], CF(x * SZ / 2, -0.04, -DL + dz * (i + 0.5))) end
	end
	linie(k, st.linie)
	for i, kol in st.punkt do k.b(V3(0.05 + 0.02 * i, 2.6 - 0.7 * i, 2.6 - 0.7 * i), kol, CF(D.PILKA.X, 0.01, D.PILKA.Z) * KAT(0, 0, pi / 2), WALEC) end
	rogi(k, st.flaga or st.koszulki[1])
	trybuny(s, k, st)
	st.buduj({ s = s, k = k, D = D, W = W, C = C, plot = plot, rusza = function(o, f) table.insert(s.ruch, { cz = o.cz, f = f }) end })
	k.cienie(st.cien or RGB(38, 62, 96))

	-- bramka z żywą siatką i piłka z miękkim cieniem
	s.domBramki = Instance.new("Folder")
	s.domBramki.Name, s.domBramki.Parent = "Bramka", dom
	s.bramka = Bramka.nowa(s.domBramki, C * D.BRAMKA)
	local pm = S.pilka()
	pm.Name, pm.Parent = "Pilka", dom
	s.pilka = { m = pm, b = pm.Size * (2 * D.RP) }
	s.cien = k.b(V3(0.04, 1.7, 1.7), RGB(38, 62, 96), CF(0, 0.05, 0), WALEC, GLAD, 0.6)
	s.jest = true
	s:ustaw(0, 0)
	dom.Parent = rodzic
	return s
end
function B:pokaz(tak) -- całe boisko z niebem; w pamięci zostaje
	tak = tak == true
	if self.jest == tak then return end
	self.jest = tak
	self.dom.Parent = if tak then self.rodzic else nil
end
function B:usun()
	self.jest = false
	if self.bramka and self.bramka.em then self.bramka.em:Destroy() end
	self.kl.zwolnij()
	for _, x in { self.domBramki, self.pilka.m, self.cien, self.dom } do x:Destroy() end -- na czas skilla bramka i piłka stoją poza folderem
	for _, x in { self.barwy, self.kibice, self.ruch, self.nieba } do table.clear(x) end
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
local DALEKO = 190 -- dalekie wzgórza i chmury przebarwiają się razem, tuż po niebie
function B:nastroj(rodzaj, skad, dokad) -- skad, dokad: punkty w świecie, z których rusza noc i z których wraca dzień
	self.rodzaj = rodzaj
	local f = NASTROJE[rodzaj]
	for _, b in self.barwy do
		local p = b.p.Position
		b.a, b.b, b.n = min(DALEKO, (p - skad).Magnitude), min(DALEKO, (p - dokad).Magnitude), f(b.k)
	end
end
function B:fala(r1, r2) -- promień nocy i promień powrotu dnia
	if r1 == self.r1 and r2 == self.r2 then return end
	self.r1, self.r2 = r1, r2
	for _, b in self.barwy do
		if b.a then
			local x = math.clamp((r1 - b.a) / BRZEG, 0, 1) * (1 - math.clamp((r2 - b.b) / BRZEG, 0, 1))
			if abs(x - b.x) > 0.012 or (x ~= b.x and (x == 0 or x == 1)) then
				b.x = x
				b.p.Color = b.k:Lerp(b.n, x)
			end
		end
	end
	local x = math.clamp((r1 - 20) / 90, 0, 1) * (1 - math.clamp((r2 - 20) / 90, 0, 1))
	self.niebo.Transparency = x
	for nazwa, m in self.nieba do m.Transparency = if nazwa == self.rodzaj and x > 0 then 0 else 1 end
	return x
end
-- radosc: 0–1, jak bardzo skacze publiczność
function B:ustaw(t, radosc)
	if not self.jest then return end
	local cz, cf = {}, {}
	for _, k in self.kibice do
		local h = abs(sin(t * (2.2 * k.w + 4.5 * radosc) + k.f)) * (0.16 + 1.5 * radosc)
		local q = k.baza * CF(0, h, 0) * KAT(0, 0, 0.05 * sin(t * 1.7 * k.w + k.f) * (1 + 2 * radosc))
		for _, p in k.cz do
			table.insert(cz, p)
			table.insert(cf, q)
		end
	end
	for _, r in self.ruch do
		local q = C * r.f(t)
		for _, p in r.cz do
			table.insert(cz, p)
			table.insert(cf, q)
		end
	end
	workspace:BulkMoveTo(cz, cf, Enum.BulkMoveMode.FireCFrameChanged)
end
return B
