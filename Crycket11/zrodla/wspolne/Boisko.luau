--!optimize 2
-- BOISKO JEDNEGO PASA. Tu jest wszystko, co wspólne: ziemia, murawa z liniami, płot z przejściami, trybuny z kotami, ściany, bramka, piłka i nastroje skilli.
-- Wystrój, barwy i ozdoby każdego pasa leżą w Strefy/<id>.luau (trawa, pustynia, candy). Rysuje klient. Wszystkie trzy pasy stoją naraz.
--   local s = Boisko.nowe(workspace, "trawa")   -- oddaje klatki w czasie budowy; staje w miejscu swojego pasa (Swiat.pas(nr))
--   s:czynne(tak)                               -- piłka gracza i żywa siatka bramki; naraz tylko na jednym pasie
--   s:ustaw(t, radosc), s:ustawPilke(p, obr), s:oddaj(tak), s:nastroj(rodzaj, skad, dokad), s:fala(r1, r2)
--   s:pokaz(tak): chowa pas, s:usun(): zwalnia wszystko
-- UWAGA dla stref: kamera stoi ok. 25 za kotkiem i obraca się dowolnie, więc między z = 47 a łukami (z = 72) przy |x| < 28 nic nie może być wyższe niż płot (2.5).
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local L = require(Wspolne:WaitForChild("Klocki"))
local S = require(Wspolne:WaitForChild("Siatki"))
local Bramka = require(Wspolne:WaitForChild("Bramka"))
local D = require(script.Parent.BoiskoDane)
local LD = require(script.Parent.LobbyDane)
local Swiat = require(script.Parent.Swiat)
local Katalog = require(script.Parent.Katalog)
local Liczby = require(script.Parent.Liczby)
local Strefy = script.Parent:WaitForChild("Strefy")
local Bryly = require(Strefy:WaitForChild("Bryly"))
local O = require(Strefy:WaitForChild("Ozdoby"))
local K = require(Strefy:WaitForChild("Korytarz"))
local los = L.los
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, pi, max, min, abs = math.sin, math.pi, math.max, math.min, math.abs
local WALEC, GLAD = Enum.PartType.Cylinder, Enum.Material.SmoothPlastic
local SZ, DL, TYL = D.SZER, D.DL, D.TYL
local PL, PR, PO = LD.PLOT, LD.PRZEJSCIE, LD.PODWORKO
local ATRAMENT = RGB(62, 40, 120)
local B = {}
B.__index = B
local WZORY = {} -- wzory wspólne dla trzech pasów, liczone raz
local wszystkie = {} -- nr pasa → boisko

---------------------------------------------------------------- murawa
local GR = 0.018 -- wysokość linii nad murawą
local function wzoryMurawy(k)
	k.wzor("linieBramki", function(w) w("l"):plama(CF(0, GR, 0), Bryly.prost(SZ, 0.18, 0.02, 1)):luk(CF(0, GR + 0.004, 0), 10.5, 0.36, 0, pi, 36) end)
	k.wzor("linieSrodka", function(w) w("l"):plama(CF(0, GR, 0), Bryly.prost(SZ, 0.18, 0.02, 1)):luk(CF(0, GR + 0.004, 0), 7.6, 0.36, 0, 2 * pi, 48) end)
	k.wzor("linieStartu", function(w) w("l"):luk(CF(0, GR + 0.004, 0), 7, 0.36, 0, 2 * pi, 44) end)
	k.wzor("rogP", function(w) -- chorągiewka w rogu murawy
		w("kij", RGB(255, 250, 244)):cien(0.8, 1):walec(CF(0, 1.5, 0), 0.09, 3.2, 0.04, 7):kula(CF(0, 3.15, 0), V3(0.3, 0.3, 0.3), 7, 5)
		w("flaga"):cien(0.86, 1):plachta(CF(0, 2.5, 0), { { V3(0, -0.5, 0), V3(0.6, -0.3, 0.12), V3(1.25, -0.06, 0) }, { V3(0, 0.5, 0), V3(0.6, 0.34, 0.12), V3(1.25, 0.06, 0) } })
	end)
	k.wzor("trybuna", function(w) w("t"):cien(0.78, 1):pudlo(CF(0, 0.5, 0), V3(3.1, 1.2, 66), 0.3) end)
end
local function murawa(k, st)
	local n = 14 -- pasy z dwóch kawałków, żeby fala barw szła płynnie
	local dz = (TYL + DL) / n
	for i = 0, n - 1 do
		for _, x in { -1, 1 } do k.b(V3(SZ, 0.2, dz), st.pasy[i % 2 + 1], CF(x * SZ / 2, -0.1, -DL + dz * (i + 0.5))) end
	end
	local kol = { l = st.linie }
	k.daj("linieBramki", CF(0, 0, -DL + 1), nil, kol)
	k.daj("linieSrodka", CF(0, 0, (TYL - DL) / 2), nil, kol)
	k.daj("linieStartu", CF(D.PILKA * V3(1, 0, 1)), nil, kol)
	k.b(V3(2 * SZ, 0.03, 0.36), st.linie, CF(0, GR - 0.015, TYL - 1))
	local dl = (TYL + DL - 2) / 4
	for _, x in { -1, 1 } do for i = 0, 3 do k.b(V3(0.36, 0.03, dl), st.linie, CF(x * (SZ - 0.2), GR - 0.015, -DL + 1 + dl * (i + 0.5))) end end
	for i, kolor in st.punkt do k.b(V3(0.05 + 0.02 * i, 2.6 - 0.7 * i, 2.6 - 0.7 * i), kolor, CF(D.PILKA.X, 0.01, D.PILKA.Z) * KAT(0, 0, pi / 2), WALEC) end
	for _, x in { -1, 1 } do for _, z in { -DL + 1, TYL - 1 } do k.daj("rogP", CF(x * (SZ - 0.2), 0, z) * KAT(0, if x > 0 then pi - 0.4 else 0.4, 0), if z > 0 then 0.72 else nil, { flaga = st.flaga or st.koszulki[1] }) end end
end

---------------------------------------------------------------- płot: gotowe odcinki (słupki i przęsła w jednej siatce), długość wzdłuż Z
-- st.slupek(w, cf, nr) i st.przeslo(w, a, b) rysują do warstw; plotX3 to trzy przęsła ze słupkami na obu końcach, plotB: cztery bez ostatniego słupka
local function wzoryPlotu(k, id, st)
	for nazwa, q in { B = { 4, 6.3, false }, X1 = { 1, 4, true }, X2 = { 2, 5.3, true }, X3 = { 3, 6, true } } do
		k.wzor("plot" .. nazwa .. id, function(w)
			local n, d = q[1], q[2]
			local z0 = n * d / 2
			for i = 0, n do
				if i < n or q[3] then st.slupek(w, CF(0, 0, z0 - i * d), i) end
				if i < n then st.przeslo(w, V3(0, 0, z0 - i * d), V3(0, 0, z0 - (i + 1) * d)) end
			end
		end)
	end
end
local PLOTY = { B = 25.2, X1 = 4, X2 = 10.6, X3 = 18 }
local function plot(k, id, nr, zl) -- odcinki gasną z daleka, każdy osobno
	local ostatni = nr == #LD.Z
	local function daj(co, a, b)
		Swiat.drobne(k.daj("plot" .. co .. id, CFrame.lookAt((a + b) / 2, b), V3(1, 1, (b - a).Magnitude / PLOTY[co])).cz, (a.Z + b.Z) / 2 + zl)
		k.cien(CFrame.lookAt((a + b) / 2, b), 0.9, (b - a).Magnitude / 2 + 0.6, 0.26)
	end
	for _, x in { -1, 1 } do
		for i = 0, 4 do daj("B", V3(x * PL.x, 0, LD.OD - 25.2 * i), V3(x * PL.x, 0, LD.OD - 25.2 * (i + 1))) end
		daj(if nr == 1 then "X2" else "X1", V3(x * PL.x, 0, PL.z1), V3(x * PL.wejscie[nr], 0, PL.z1))
		if ostatni then
			daj("X3", V3(x * PL.x, 0, PL.z0), V3(x * PO.x, 0, PL.z0))
		else
			daj("X1", V3(x * PL.x, 0, PL.z0), V3(x * (PR.x + PR.szer / 2), 0, PL.z0))
			daj("X1", V3(x * (PR.x - PR.szer / 2), 0, PL.z0), V3(x * PO.x, 0, PL.z0))
		end
		daj("X3", V3(x * PO.x, 0, PL.z0), V3(x * PO.x, 0, PO.z))
	end
	daj("X3", V3(-PO.x, 0, PO.z), V3(PO.x, 0, PO.z))
end

---------------------------------------------------------------- trybuny
local function trybuny(s, k, st)
	local koty = k.zbierz(function()
		for _, x in { -1, 1 } do
			for rz = 0, 1 do
				for i = 1, 11 do
					local nr = #s.kibice + 1
					local cf = CF(x * (SZ + 5.4 + 3 * rz), if rz == 0 then 1.05 else 2.45, 12 + (i - 6) * 5.8 + 1.4 * los(nr, 5) + 2.2 * rz - 1.1) * KAT(0, x * pi / 2, 0)
					local o = k.daj("kibic", cf, 0.94 + 0.14 * los(nr, 8), { futro = st.futra[(nr * 5) % #st.futra + 1], koszulka = st.koszulki[nr % #st.koszulki + 1] })
					s.kibice[nr] = { baza = cf, cz = o.cz, f = los(nr, 9) * 6, w = 0.8 + 0.5 * los(nr, 10) }
				end
			end
		end
	end)
	Swiat.drobne(koty, LD.Z[s.nr] + 12)
	for _, x in { -1, 1 } do
		for rz = 0, 1 do k.daj("trybuna", CF(x * (SZ + 5.6 + 3 * rz), 0, 12), V3(1, 1 + 1.3 * rz, 1), { t = st.trybuny[rz + 1] }) end
		k.cien(CF(x * (SZ + 7), 0, 12), 5.4, 35, 0.3)
	end
end

---------------------------------------------------------------- wejście na pas: łuki obok bramki poprzedniego pasa, nad każdym nazwa i wymagana siła
local function wejscie(s, k, st, nr)
	local wpis, zl = Katalog.STREFY[nr], LD.Z[nr]
	local z = LD.KROK + PR.luk -- łuk stoi za bramką poprzedniego pasa, czyli z tyłu tego
	for _, x in { -1, 1 } do
		local cf = CF(x * PR.x, 0, z) * KAT(0, pi, 0) -- przodem do gracza, który nadchodzi z +Z
		local gui
		local cz = k.zbierz(function()
			k.daj("brama" .. wpis.id, cf)
			gui = K.szyld(k, cf * CF(0, st.szyld.y, st.szyld.z), 12.4, 2.3, st.szyld.tlo, wpis.nazwa, RGB(255, 250, 250), nil)
			table.move(K.szyld(k, cf * CF(0, st.szyld.y - 2.35, st.szyld.z + 0.1), 7.4, 1.6, ATRAMENT, "POWER " .. Liczby.skrot(wpis.sila), RGB(255, 226, 150), "POWER " .. Liczby.skrot(Katalog.STREFY[nr - 1].sila)), 1, 2, 2, gui)
			-- z powrotem: dokąd prowadzi przejście od tej strony
			table.move(K.szyld(k, cf * CF(0, st.szyld.y - 0.4, -st.szyld.z) * KAT(0, pi, 0), 11, 2.0, ATRAMENT, Katalog.STREFY[nr - 1].nazwa, RGB(255, 250, 250), nil), 1, 1, 4, gui)
		end)
		local p = V3(x * PR.x, 0, z + zl)
		local bryly = { { p + V3(-9, 7.6, -2.6), p + V3(9, 15, 2.6) } }
		for _, n in { -6.6, 6.6 } do table.insert(bryly, { p + V3(n - 2, -1, -2.2), p + V3(n + 2, 9, 2.2) }) end
		Swiat.zaslona(cz, bryly, gui)
		for _, n in { -6.6, 6.6 } do k.cien(cf * CF(n, 0, 0), 3.2, 3, 0.36) end
		-- ścieżka: od przerwy w płocie poprzedniego pasa, pod łukiem, na nowe boisko
		k.daj("sciezka", CF(x * PR.x, 0, LD.KROK - 44.5), nil, { brzeg = st.sciezka[1], droga = st.sciezka[2], lapy = st.sciezka[3] })
		k.daj("sciezka", CF(x * PR.x, 0, 63.4), V3(1, 1, 0.8), { brzeg = st.sciezka[1], droga = st.sciezka[2], lapy = st.sciezka[3] })
	end
end

---------------------------------------------------------------- bramka: na czynnym pasie jedna żywa (edytowalna siatka), na pozostałych takie same, tylko zapieczone
local zywa, stala
local function bramki() -- wołane w czasie budowy, bo czeka na miejsce na siatkę
	if stala then return end
	stala = {}
	local function nowa()
		local dom = Instance.new("Folder")
		dom.Name = "BramkaGry"
		return Bramka.nowa(dom, CF()), dom
	end
	local b, dom = nowa()
	b.siatka:Destroy()
	local m = L.czesc(b.em, GLAD, 0.02) -- ta sama siatka, tylko już nie do edytowania; zwalnia edytowalną
	m.Name, m.DoubleSided, m.CFrame, m.Parent = "Siatka", true, CF(), dom
	for _, p in dom:GetChildren() do table.insert(stala, { p = p, cf = p.CFrame }) end
	b, dom = nowa()
	local cz = {}
	for _, p in dom:GetChildren() do table.insert(cz, { p = p, cf = p.CFrame }) end
	zywa = { b = b, dom = dom, cz = cz }
end
local function postawZywa(s) -- żywa bramka na pasie s
	local cf = Swiat.pas(s.nr) * D.BRAMKA
	zywa.b.cf = cf
	for _, q in zywa.cz do q.p.CFrame = cf * q.cf end
end

local WYSOKIE = { drzewo = { 1.9, 6.2 }, wata = { 1.6, 4.7 }, palma = { 2, 7.4 } } -- połowa szerokości i wysokość: gdy zasłonią kotka, robią się przezroczyste
local MALE = { kwiaty = true, trawka = true, pianka = true, krzak = true, siano = true, owca = true, skala = true, kaktus = true, parasol = true, jablka = true, lizak = true, pochodnia = true }
function B.nowe(rodzic, strefa)
	local wpis = Katalog.wg.STREFY[strefa]
	if not wpis then
		warn("Boisko: brak strefy " .. tostring(strefa) .. ", stawiam candy")
		wpis = Katalog.wg.STREFY.candy
	end
	local id, nr = wpis.id, wpis.nr
	local st = require(Strefy:WaitForChild(id))
	Swiat.postaw(rodzic)
	local dom = Instance.new("Folder")
	dom.Name = "Boisko_" .. id
	local function uklad() return Swiat.pas(nr) end
	local s = setmetatable({ dom = dom, rodzic = rodzic, strefa = id, nr = nr, kibice = {}, ruch = {}, barwy = {}, radosc = 0 }, B)
	local k = Bryly.klocki(dom, s.barwy, uklad, nil, WZORY)
	s.kl = k
	s.odlacz = { Swiat.dodaj({ cz = k.cz, cf = k.cf, uklad = uklad }) } -- od razu, bo świat może się przesunąć w trakcie budowy
	wzoryMurawy(k)
	wzoryPlotu(k, id, st)
	K.wzory(k, { st.mur, "wieza", "krawedz", "sciezka", "ramka" })
	O.daj(k, { "kibic", "chmura", "wzgorze" })
	O.daj(k, st.ozdoby)
	st.wzory(k)

	local ostatni = nr == #LD.Z
	local z0 = if ostatni then LD.KONIEC - 4 else LD.DO
	k.b(V3(230, 3, LD.OD - z0), st.ziemia, CF(0, -1.62, (LD.OD + z0) / 2)) -- ziemia całego pasa, także za ścianami
	k.daj("krawedz", CF(0, 0, LD.OD), nil, { ziemia = st.ziemia, brzeg = st.brzeg })
	murawa(k, st)
	plot(k, id, nr, LD.Z[nr])
	trybuny(s, k, st)
	K.boki(k, st.mur, LD.DO, LD.OD, LD.Z[nr])
	for _, x in { -1, 1 } do k.daj("wieza", CF(x * (LD.HX + 1), 0, LD.OD), nil, st.wieza) end
	if nr > 1 then wejscie(s, k, st, nr) end
	local drobne = {} -- małe ozdoby w pasmach co 40 studów, żeby gasły po kolei
	st.buduj({
		s = s, k = k, D = D, LD = LD, K = K, wpis = wpis, sila = Liczby.skrot(wpis.sila), zl = LD.Z[nr], -- zl: o ile dodać do z, żeby dostać układ lobby
		rusza = function(o, f) table.insert(s.ruch, { cz = o.cz, f = f }) end, -- f(t) → CFrame w układzie boiska
		-- drobiazgi widać tylko z bliska: f stawia je w okolicy z
		drobne = function(z, f) Swiat.drobne(k.zbierz(f), LD.Z[nr] + z) end,
		-- ozdoba na ziemi z cieniem
		daj = function(n, x, z, sk, obr, kol, cien, y)
			if cien then k.cien(CF(x, 0, z), cien * sk, cien * sk) end
			local o = k.daj(n, CF(x, (y or 0) - 0.1, z) * KAT(0, obr or 0, 0), sk, kol)
			if MALE[n] and (sk or 1) < 2.2 then
				local i = math.floor(z / 40)
				drobne[i] = drobne[i] or {}
				table.move(o.cz, 1, #o.cz, #drobne[i] + 1, drobne[i])
			elseif WYSOKIE[n] and abs(x) < LD.HX then
				local q = WYSOKIE[n]
				K.zaslona(o.cz, V3(x, y or 0, z + LD.Z[nr]), q[1] * sk, q[2] * sk, q[1] * sk)
			end
			return o
		end,
	})
	for i, cz in drobne do Swiat.drobne(cz, LD.Z[nr] + 40 * i + 20) end
	k.cienie(st.cien, "cienie" .. id)

	-- bramka i piłka z miękkim cieniem
	bramki()
	s.domBramki, s.stala = Instance.new("Folder"), Instance.new("Folder")
	s.domBramki.Name, s.domBramki.Parent, s.stala.Name, s.stala.Parent = "Bramka", dom, "Stala", s.domBramki
	for _, q in stala do
		local p, cf = q.p:Clone(), D.BRAMKA * q.cf
		p.CFrame, p.Parent = Swiat.pas(nr) * cf, s.stala
		table.insert(k.cz, p)
		table.insert(k.cf, cf)
		table.insert(s.barwy, { p = p, k = p.Color, x = 0 })
	end
	B.wzorPilki = B.wzorPilki or S.pilka()
	local pm = B.wzorPilki:Clone()
	pm.Name, pm.Parent = "Pilka", dom
	s.pilka = { m = pm, b = pm.Size * (2 * D.RP) }
	s.cien = k.b(V3(0.04, 1.7, 1.7), st.cien, CF(0, 0.05, 0), WALEC, GLAD, 0.6)
	s.jest, s.gra = true, false
	s:ustawPilke(D.PILKA, CF())
	table.insert(s.odlacz, Swiat.dodaj(function()
		s:ustawPilke(s.pp, s.po)
		if s.gra then postawZywa(s) end
		if s.t then s:ustaw(s.t, s.radosc) end -- kibice i ruchome ozdoby w tej samej chwili ruchu, bez mrugnięcia
	end))
	wszystkie[nr] = s
	dom.Parent = rodzic
	return s
end
function B:czynne(tak) -- na czynnym pasie gracz ma piłkę, a siatka ugina się od strzału
	tak = tak == true
	if self.gra == tak then return end
	if tak then for _, x in wszystkie do x:czynne(false) end end
	self.gra = tak
	if tak then
		postawZywa(self)
		self.bramka = zywa.b
	else
		self.bramka = nil
		self:ustawPilke(D.PILKA, CF()) -- piłka wraca na środek i czeka
	end
	zywa.dom.Parent = if tak then self.domBramki else nil
	self.stala.Parent = if tak then nil else self.domBramki
end
function B:pokaz(tak) -- cały pas; w pamięci zostaje
	tak = tak == true
	if self.jest == tak then return end
	self.jest = tak
	self.dom.Parent = if tak then self.rodzic else nil
end
function B:usun()
	self:czynne(false)
	self.jest = false
	for _, f in self.odlacz do f() end
	if wszystkie[self.nr] == self then wszystkie[self.nr] = nil end
	for _, x in { self.domBramki, self.pilka.m, self.cien, self.dom } do x:Destroy() end -- na czas skilla bramka i piłka stoją poza folderem
	for _, x in { self.barwy, self.kibice, self.ruch } do table.clear(x) end
	Swiat.sprzataj()
end

-- p: środek piłki w układzie boiska, obr: jej obrót
function B:ustawPilke(p, obr)
	local C = Swiat.pas(self.nr)
	self.pp, self.po = p, obr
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
-- Woła się tylko na czynnym pasie; przebarwia też pasy za bramką i niebo.
local NASTROJE = {
	noc = function(k) return Color3.new(0.030 + 0.30 * k.R, 0.024 + 0.25 * k.G, 0.085 + 0.50 * k.B) end,
	papier = function(k)
		local j = 0.52 + 0.50 * (0.30 * k.R + 0.55 * k.G + 0.15 * k.B)
		return Color3.new(min(1, 0.96 * j), min(1, 0.87 * j), min(1, 0.70 * j)):Lerp(k, 0.06)
	end,
}
local BRZEG = 14 -- szerokość brzegu fali barw
local DALEKO = 150 -- dalej fala przyspiesza: następne pasy przebarwiają się tuż po niebie
local function odl(p, q)
	local d = (p - q).Magnitude
	return if d < DALEKO then d else min(284, DALEKO + (d - DALEKO) * 0.3) -- fala kończy się na 300
end
function B:nastroj(rodzaj, skad, dokad) -- skad, dokad: punkty w świecie, z których rusza noc i z których wraca dzień
	self.rodzaj, self.grupy = rodzaj, {}
	local f = NASTROJE[rodzaj]
	for nr = self.nr, #LD.Z do
		local s = wszystkie[nr]
		if not s then continue end
		table.insert(self.grupy, s.barwy)
		for _, b in s.barwy do
			local p = b.p.Position
			b.a, b.b, b.n = odl(p, skad), odl(p, dokad), f(b.k)
		end
	end
end
function B:fala(r1, r2) -- promień nocy i promień powrotu dnia
	if r1 == self.r1 and r2 == self.r2 then return end
	self.r1, self.r2 = r1, r2
	for _, barwy in self.grupy or {} do
		for _, b in barwy do
			if b.a then
				local x = math.clamp((r1 - b.a) / BRZEG, 0, 1) * (1 - math.clamp((r2 - b.b) / BRZEG, 0, 1))
				if abs(x - b.x) > 0.012 or (x ~= b.x and (x == 0 or x == 1)) then
					b.x = x
					b.p.Color = b.k:Lerp(b.n, x)
				end
			end
		end
	end
	local x = math.clamp((r1 - 20) / 90, 0, 1) * (1 - math.clamp((r2 - 20) / 90, 0, 1))
	Swiat.nastroj(self.rodzaj, x)
	return x
end
-- radosc: 0–1, jak bardzo skacze publiczność. Wołaj co klatkę na każdym pasie: daleki od gracza sam nic nie robi.
function B:ustaw(t, radosc)
	self.t, self.radosc = t, radosc
	local zl = LD.Z[self.nr]
	if not self.jest or not Swiat.blisko(zl + LD.DO, zl + LD.OD) then return end
	local C = Swiat.pas(self.nr)
	local cz, cf = {}, {}
	for _, k in self.kibice do
		local h = abs(sin(t * (2.2 * k.w + 4.5 * radosc) + k.f)) * (0.16 + 1.5 * radosc)
		local q = C * k.baza * CF(0, h, 0) * KAT(0, 0, 0.05 * sin(t * 1.7 * k.w + k.f) * (1 + 2 * radosc))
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
