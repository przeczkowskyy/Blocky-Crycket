--!nonstrict
-- Kocia armia: duży kot z pełnym szkieletem (kot gracza, koty z pudeł, koty śpiące w domu).
local Sz = require(script.Parent.Szkielet)
local M = require(script.Parent.Modele)
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D = require(W:WaitForChild("Dane"))
local Kot = {}
Kot.__index = Kot
local sin, clamp, floor = math.sin, math.clamp, math.floor
local N = Sz.N

-- jak trzymać przedmiot w prawej łapie: skala, przesunięcie w górę trzonka, obrót
local CHWYT = {
	spoon = { 0.62, 1.15, -1.25, 0 }, slipper = { 0.62, 0.5, -1.3, 0 }, duck = { 0.42, 0.7, -0.5, 0 }, fish = { 0.52, 1.35, -1.25, 0 },
	laserek = { 0.6, 0.75, -1.35, 0 }, opener = { 0.55, 1.2, -1.25, 0 }, dot = { 0.7, 0.7, 0, 0 },
}

function Kot.nowy(id: string, o)
	o = o or {}
	local d = M.dane.koty[id]
	local s = o.skala or 1
	local folder = Instance.new(if o.model then "Model" else "Folder")
	folder.Name = "kot_" .. id
	local k = setmetatable({
		id = id, s = s, d = d, folder = folder, cz = {}, stawy = Sz.stawy(d, s), w = table.create(N, CFrame.identity), poza = table.create(N, CFrame.identity),
		klipN = nil, klipP = nil, t = math.random() * 2, przejscie = 1, pred = 1, mrug = 2 + math.random() * 3, czas = 0, skok = 0, war = o.war or 1, dodatki = {}, korona = nil, rzecz = nil,
	}, Kot)
	for nazwa, c in d.cz do
		local nr = Sz.nr[nazwa]
		local p = M.czesc(c, o.war, s, folder)
		p.CastShadow = nazwa == "Head" or nazwa == "UpperTorso" or nazwa == "LowerTorso"
		local e = { p = p, nr = nr, off = M.przesun(c, s), size = p.Size, nazwa = nazwa }
		if nazwa == "OkoL" or nazwa == "OkoP" then
			e.nr = Sz.nr.Head
			e.off = CFrame.new(Vector3.new(if nazwa == "OkoL" then -0.42 else 0.42, 0.9, -(d.okoZ or 0.755)) * s) * e.off
			e.oko = true
		elseif not nr then
			local q = d.kosci[nazwa]
			e.nr = Sz.nr[q[1]] or 1
			e.baza = CFrame.new(Vector3.new(q[2], q[3], q[4]) * s)
			e.dod = nazwa
		end
		table.insert(k.cz, e)
	end
	if o.przedmiot then k:trzymaj(o.przedmiot) end
	if o.korona then k:zalozKorone() end
	folder.Parent = o.rodzic or workspace
	k:klip(o.klip or "idle", { od = 1 })
	return k
end
function Kot:trzymaj(id: string?)
	if id == self.przedmiot then return end
	self.przedmiot = id
	if self.rzecz then self.rzecz.p:Destroy(); self.rzecz = nil end
	if not id then return end
	local n = if id == "laser" then "laserek" else id
	local d = M.dane.rzeczy[n]
	local g = CHWYT[n]
	if not d or not g then return end
	local s = g[1] * self.s
	local c = d.cz.Rzecz
	local p = M.czesc(c, nil, s, self.folder)
	self.rzecz = { p = p, off = CFrame.Angles(g[3], g[4], 0) * CFrame.new(0, g[2] * self.s, 0) * M.przesun(c, s) }
end
function Kot:zalozKorone()
	if self.korona then return end
	local c = M.dane.rzeczy.korona.cz.Rzecz
	local s = 0.5 * self.s
	self.korona = { p = M.czesc(c, nil, s, self.folder), off = CFrame.new(0, 2.02 * self.s, 0) * CFrame.Angles(0, 0, -0.12) * M.przesun(c, s) }
end
-- klip: o.od = natychmiast (bez przejścia), o.pred = tempo, o.raz = po końcu wróć do o.potem
function Kot:klip(nazwa: string, o)
	o = o or {}
	if self.klipNazwa == nazwa and not o.odNowa then
		if o.pred then self.pred = o.pred end
		return
	end
	if self.klipN and not o.od then
		self.klipP, self.tP = self.klipN, self.t
		self.przejscie, self.czasP = 0, o.przejscie or 0.14
	else
		self.przejscie = 1
	end
	self.klipNazwa, self.klipN, self.t = nazwa, Sz.klip(nazwa), o.t or 0
	self.pred, self.raz, self.potem = o.pred or 1, o.raz or not Sz.klip(nazwa).petla, o.potem
	self.koniecKlipu = false
end
local GORA = { "UpperTorso", "Head", "LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand" }
for i, g in GORA do GORA[i] = Sz.nr[g] :: any end
-- machnięcie w biegu: klip tylko na górnej połowie ciała
function Kot:gora(nazwa: string, pred: number?)
	self.nakl = { k = Sz.klip(nazwa), t = 0, pred = pred or 1 }
end
function Kot:skaluj(m: number)
	if self.mn == m then return end
	self.mn = m
	for _, c in self.cz do c.p.Size = c.size * math.max(m, 0.02) end
	if self.rzecz then self.rzecz.size = self.rzecz.size or self.rzecz.p.Size; self.rzecz.p.Size = self.rzecz.size * math.max(m, 0.02) end
end
local function klatka(id, k, t)
	local f = t * 30
	if k.petla then f %= k.dl else f = math.min(f, k.dl) end
	local a = floor(f)
	return Sz.pozaKota(id, k, a), Sz.pozaKota(id, k, math.min(a + 1, k.dl)), f - a
end
-- cf = miejsce na podłodze pod kotem, przód −Z. Listy zbiorczego przesuwania są opcjonalne
function Kot:krok(dt: number, cf: CFrame, lista, cele)
	self.czas += dt
	self.t += dt * self.pred
	local kl = self.klipN
	if self.raz and self.t * 30 >= kl.dl then
		self.koniecKlipu = true
		if self.potem then self:klip(self.potem); kl = self.klipN end
	end
	local a, b, u = klatka(self.id, kl, self.t)
	local poza = self.poza
	if self.przejscie < 1 then
		self.przejscie = math.min(1, self.przejscie + dt / self.czasP)
		self.tP += dt
		local e, g, v = klatka(self.id, self.klipP, self.tP)
		local m = self.przejscie
		m = m * m * (3 - 2 * m)
		for i = 1, N do poza[i] = e[i]:Lerp(g[i], v):Lerp(a[i]:Lerp(b[i], u), m) end
	else
		for i = 1, N do poza[i] = a[i]:Lerp(b[i], u) end
	end
	local nk = self.nakl
	if nk then
		nk.t += dt * nk.pred
		local dl = nk.k.dl / 30
		if nk.t >= dl then
			self.nakl = nil
		else
			local e, g, v = klatka(self.id, nk.k, nk.t)
			local m = math.min(1, nk.t / 0.05, (dl - nk.t) / 0.12)
			for _, i in GORA do poza[i] = poza[i]:Lerp(e[i :: any]:Lerp(g[i :: any], v), m) end
		end
	end
	local s, mn = self.s, self.mn or 1
	local w = self.w
	Sz.policz(w, cf, self.stawy, poza, s)
	-- mruganie
	self.mrug -= dt
	if self.mrug < 0 then self.mrug = 2.2 + math.random() * 3.6 end
	local oko = if self.zamknij then 0.1 elseif self.mrug < 0.13 then math.max(0.08, math.abs(self.mrug - 0.065) / 0.065) else 1
	local t = self.czas
	for _, c in self.cz do
		local x = w[c.nr]
		if c.dod then
			x = w[c.nr].Rotation + (w[c.nr] * c.baza.Position)
			if c.dod == "Orbita" then x = CFrame.new(x.Position) * CFrame.Angles(0.24, t * 1.1, 0)
			elseif c.dod == "Dysk" then x = CFrame.new(x.Position) * CFrame.Angles(0.2, -t * 2, 0)
			elseif c.dod == "Skrzydla" then x *= CFrame.Angles(sin(t * 42) * 0.3, 0, 0)
			elseif c.dod == "Ogniki" then x = CFrame.new(x.Position + Vector3.new(0, sin(t * 2.4) * 0.16, 0)) * CFrame.Angles(0, t * 0.9, 0)
			elseif c.dod == "Plomien" then x = x * CFrame.new(0, 0, 0) end
			if c.dod == "Plomien" then c.p.Size = c.size * Vector3.new(1, 1, 0.85 + 0.3 * math.abs(sin(t * 31))) * mn end
		end
		x *= c.off
		if mn ~= 1 then x = x.Rotation + cf.Position:Lerp(x.Position, mn) end
		if c.oko and (oko ~= 1 or c.zm) then
			c.p.Size = c.size * Vector3.new(1, oko, 1) * mn
			c.zm = oko ~= 1
		end
		if lista then
			table.insert(lista, c.p)
			table.insert(cele, x)
		else
			c.p.CFrame = x
		end
	end
	for _, r in { self.rzecz or false, self.korona or false } do
		if r then
			local x = w[if r == self.rzecz then Sz.nr.RightHand else Sz.nr.Head] * r.off
			if mn ~= 1 then x = x.Rotation + cf.Position:Lerp(x.Position, mn) end
			if lista then table.insert(lista, r.p); table.insert(cele, x) else r.p.CFrame = x end
		end
	end
end
-- wysokość i szerokość kota w spoczynku (w studach)
function Kot:granice(): (number, number)
	self:krok(0, CFrame.new(0, -400, 0))
	local wys, szer = 0, 0
	for _, c in self.cz do
		local cf, s = c.p.CFrame, c.p.Size / 2
		local r, u, l = cf.RightVector, cf.UpVector, cf.LookVector
		wys = math.max(wys, cf.Y + 400 + math.abs(r.Y) * s.X + math.abs(u.Y) * s.Y + math.abs(l.Y) * s.Z)
		szer = math.max(szer, math.abs(cf.X) + math.abs(r.X) * s.X + math.abs(u.X) * s.Y + math.abs(l.X) * s.Z)
	end
	return wys, szer * 2
end
function Kot:kosc(nazwa: string): CFrame return self.w[Sz.nr[nazwa]] end
function Kot:zniszcz() self.folder:Destroy() end
Kot.D = D
return Kot
