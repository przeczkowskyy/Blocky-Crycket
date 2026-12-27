--!nonstrict
-- Kocia armia: tłum. Każdy kot to 5–8 części, pozy liczone raz na typ, ruch zbiorczo (BulkMoveTo).
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, B = require(W:WaitForChild("Dane")), require(W:WaitForChild("Bitwa"))
local Sz = require(script.Parent.Szkielet)
local M = require(script.Parent.Modele)
local E = require(script.Parent.Efekty)
local Dz = require(script.Parent.Dzwiek)
local S = B.S
local A = {}
A.__index = A
local V3 = Vector3.new
local sin, cos, pi, abs, atan2, min, max, floor, rnd, exp = math.sin, math.cos, math.pi, math.abs, math.atan2, math.min, math.max, math.floor, math.random, math.exp
local KOSC = { cialo = 1, glowa = 3, rekaL = 4, rekaP = 7, nogaL = 10, nogaP = 12, ogon = 14 }
local DALEKO = CFrame.new(0, -400, 0)

------------------------------------------------------------------ typ = kot w jednej odmianie
local typy = {}
local function typ(id, war)
	local kl = id .. war
	local t = typy[kl]
	if t then return t end
	local m, d = M.dane.armia[id], D.koty[id]
	local s = d.skala or 1
	t = { id = id, war = war, d = d, s = s, m = m, cz = {}, dod = {}, stawy = Sz.stawy(m, s), pozy = {}, wolne = {} }
	for nazwa, o in m.cz do
		local k = KOSC[nazwa]
		if k then
			table.insert(t.cz, { o = o, k = k, off = M.przesun(o, s), nazwa = nazwa })
		else
			local q = m.kosci[nazwa]
			local r = t.stawy[Sz.nr[q[1]] or 1]
			table.insert(t.dod, { o = o, nazwa = nazwa, off = M.przesun(o, s), poz = r + V3(q[2], q[3], q[4]) * s })
		end
	end
	t.wys = if d.lata then (if id == "plane" then 5.5 elseif id == "angel" then 3.4 else 2.4) else 0
	typy[kl] = t
	return t
end
local swiat = table.create(Sz.N, CFrame.identity)
local function poza(t, klip, f)
	local k = t.pozy[klip]
	if not k then k = {}; t.pozy[klip] = k end
	local w = k[f]
	if w then return w end
	Sz.policz(swiat, CFrame.identity, t.stawy, Sz.poza(Sz.klip(klip), f), t.s)
	w = {}
	for i, c in t.cz do
		local b = swiat[c.k]
		if c.k == 1 then b = b:Lerp(swiat[2].Rotation + b.Position, 0.55) end
		w[i] = b * c.off
	end
	k[f] = w
	return w
end
local function wez(t, rodzic)
	local l = table.remove(t.wolne)
	if l then return l end
	l = {}
	for _, c in t.cz do
		local p = M.czesc(c.o, t.war, t.s, rodzic)
		p.CastShadow = c.k == 1 or c.k == 3
		table.insert(l, { p = p, off = CFrame.identity })
	end
	for _, c in t.dod do
		local p = M.czesc(c.o, t.war, t.s, rodzic)
		p.CastShadow = false
		table.insert(l, { p = p, off = CFrame.identity })
	end
	return l
end
local function oddaj(t, l)
	for _, c in l do if c.s0 then c.p.Size = c.s0; c.s0 = nil end end
	if #t.wolne < 8 then
		for _, c in l do c.p.CFrame = DALEKO end
		table.insert(t.wolne, l)
	else
		for _, c in l do c.p:Destroy() end
	end
end
-- wczytuje siatki i pierwszą pozę typów z talii, zanim wejdą na tor
function A.przygotuj(lista)
	for _, w in lista do typ(w.id, w.war or 1); M.wczytaj(M.nazwyKota("armia", w.id)) end
end

function A.nowa(x0: number, rodzic: Instance, wlasna: boolean)
	return setmetatable({ x0 = x0, u = {}, w = {}, nr = 0, rodzic = rodzic, wlasna = wlasna, stop = 0, szal = false, wiwat = false, cel = nil, polk = {}, wyb = {}, ile = 0 }, A)
end

------------------------------------------------------------------ migawka
function A:migawka(koty, wrogowie, teraz: number, dur: number)
	self.nr += 1
	local nr, x0 = self.nr, self.x0
	for _, k in koty do
		local u = self.u[k.id]
		local x, z = x0 + k.b, -k.p
		if not u then
			local t = typ(k.kot, k.war)
			local s = t.s
			u = { id = k.id, t = t, cz = wez(t, self.rodzic), x = x, z = z, fx = x, fz = z, tx = x, tz = z, t0 = teraz, dur = dur, yaw = 0, cy = 0, y = 0, ciosy = k.ciosy, at = 9, kt = rnd() * 0.4, v = 0, wiek = if nr == 1 then 1 else 0, stan = k.stan, hp = k.hp, gw = k.gw, faza = rnd() * 6, s = s }
			self.u[k.id] = u
			self.ile += 1
			if nr > 1 then
				u.spada = 15
				if self.wlasna then Dz.graj("wyslij", { tempo = 1.25 - 0.3 * min(1, (s - 1) * 1.6) }) end
			end
		else
			u.fx, u.fz, u.tx, u.tz, u.t0, u.dur = u.x, u.z, x, z, teraz, dur
			if k.ciosy ~= u.ciosy then u.ciosy, u.at = k.ciosy, 0 end
			if k.hp < u.hp - 0.02 then u.bol = 0.16 end
			if k.stan == S.ogluszony and u.stan ~= S.ogluszony then E.pyl("gwiazdki", V3(u.x, 5 * u.s, u.z)) end
			if k.stan == S.strach and u.stan ~= S.strach and self.wlasna and rnd() < 0.4 then E.napis(V3(u.x, 5.5, u.z), "!!!", { kolor = Color3.fromHex("#8CFF7A"), wielkosc = 30, czas = 0.7 }); Dz.graj("strach") end
			u.stan, u.hp = k.stan, k.hp
		end
		u.nr = nr
		local dx, dz = u.tx - u.fx, u.tz - u.fz
		local v = math.sqrt(dx * dx + dz * dz) / dur
		u.v = u.v * 0.5 + v * 0.5
		if k.stan == S.cios or k.stan == S.stoi then
			local c = self.cel and self.cel(u.x, u.z)
			if c then u.cy = atan2(-(c.X - u.x), -(c.Z - u.z)) else u.cy = 0 end
		elseif v > 2 then
			u.cy = atan2(-dx, -dz)
		end
	end
	for id, u in self.u do
		if u.nr ~= nr then self.u[id] = nil; self.ile -= 1; self:polegl(u) end
	end
	for _, k in wrogowie do
		local w = self.w[k.id]
		local x, z = x0 + k.b, -k.p
		if not w then
			local o = M.dane.rzeczy[k.co].cz.Cialo
			w = { id = k.id, co = k.co, p = M.czesc(o, nil, 1, self.rodzic), off = M.przesun(o), x = x, z = z, fx = x, fz = z, tx = x, tz = z, t0 = teraz, dur = dur, yaw = pi, cy = pi, ciosy = k.ciosy, at = 9, faza = rnd() * 6, stan = k.stan, wiek = 0 }
			self.w[k.id] = w
			E.pyl("kurz", V3(x, 1, z))
		else
			w.fx, w.fz, w.tx, w.tz, w.t0, w.dur = w.x, w.z, x, z, teraz, dur
			if k.ciosy ~= w.ciosy then w.ciosy, w.at = k.ciosy, 0 end
		end
		w.nr, w.stan, w.hp = nr, k.stan, k.hp
		local dx, dz = w.tx - w.fx, w.tz - w.fz
		if dx * dx + dz * dz > 0.02 then w.cy = atan2(-dx, -dz) end
	end
	for id, w in self.w do
		if w.nr ~= nr then self.w[id] = nil; self:pekl(w) end
	end
end
function A:polegl(u)
	local cf = CFrame.new(u.x, u.y, u.z) * CFrame.Angles(0, u.yaw, 0)
	local t = u.t
	local koniec = function() E.pyl("pop", V3(u.x + (u.lx or 0), 1.5, u.z + (u.lz or 0)), { skala = u.s }); oddaj(t, u.cz) end
	if self.polk[u.id] then
		-- wciągnięty przez Króla: leci prosto w paszczę
		self.polk[u.id] = nil
		local p = self.paszcza and self.paszcza()
		if p then
			E.odlamek(u.cz, cf, { v = (p - cf.Position) / 0.22, g = 0, czas = 0.24, av = V3(14, 6, 9), ziemia = -99, koniec = function() oddaj(t, u.cz) end })
			return
		end
	end
	if self.wyb[u.id] then
		self.wyb[u.id] = nil
		oddaj(t, u.cz)
		return
	end
	if self.wlasna then Dz.graj("kotpada", { tempo = 0.9 + rnd() * 0.35 }) end
	local v = V3((rnd() - 0.5) * 26, 30 + rnd() * 12, 16 + rnd() * 16)
	u.lx, u.lz = v.X * 0.7, v.Z * 0.7
	E.odlamek(u.cz, cf + V3(0, 1, 0), { v = v, av = V3(8 + rnd() * 6, (rnd() - 0.5) * 10, (rnd() - 0.5) * 10), czas = 0.95, ziemia = 1, koniec = koniec })
end
function A:pekl(w)
	local p = V3(w.x, 2, w.z)
	E.pyl("pop", p, { skala = if w.co == "robot" then 1.8 elseif w.co == "gabka" then 1.4 else 1 })
	if self.wlasna then Dz.graj("pop", { tempo = if w.co == "kurz" then 1.5 else 1 }) end
	E.odlamek({ { p = w.p, off = w.off } }, CFrame.new(w.x, 0, w.z), { v = V3((rnd() - 0.5) * 24, 28, -18 - rnd() * 16), czas = 0.7 })
end

------------------------------------------------------------------ klatka
local KROK = 30
function A:krok(dt: number, teraz: number, lista, cele)
	local a9 = 1 - exp(-12 * dt)
	for _, u in self.u do
		local t = u.t
		local q = min(if u.szereg then 1 else 1.25, (teraz - u.t0) / u.dur)
		u.x, u.z = u.fx + (u.tx - u.fx) * q, u.fz + (u.tz - u.fz) * q
		if u.szereg then if q < 1 then u.v = u.szereg else u.v, u.cy = 0, 0 end end
		local r = (u.cy - u.yaw + pi) % (2 * pi) - pi
		u.yaw += r * a9
		u.wiek += dt
		u.at += dt
		local st = u.stan
		local klip, f, pochyl, dy, przod = "idle", 0, 0, 0, 0
		if st == S.lot then
			u.lt = (u.lt or 0) + dt
			dy = sin(min(1, u.lt / 0.9) * pi) * 13
			klip, f = "skok", floor(u.lt * KROK) % 16
		else
			u.lt = nil
			if st == S.wciagany then
				klip, f = "spadanie", floor(teraz * 30 + u.id) % 12
				u.wz = min(1, (u.wz or 0) + dt * 0.7)
				dy = u.wz * 5
				pochyl = u.wz * sin(teraz * 9 + u.id) * 1.2
			else
				u.wz = nil
				if st == S.cios then
					local dl = min(0.62, max(0.3, t.d.tempo * 0.95))
					if u.at < dl then
						local v = u.at / dl
						klip, f = "atak", floor(v * 26)
						przod = sin(min(1, v * 1.5) * pi) * 1.3 * u.s
					else
						klip, f = "idle", floor(teraz * 20 + u.id * 3) % 60
					end
				elseif st == S.ogluszony then
					klip, f = "trafienie", 8
					pochyl = sin(teraz * 7 + u.id) * 0.16
				elseif u.v > 2.5 then
					u.kt += dt * max(0.75, min(2.2, u.v / 15)) * (if st == S.strach then 1.4 else 1)
					klip, f = "bieg", floor(u.kt * KROK) % 12
				elseif self.wiwat then
					klip, f = "wiwat", floor(teraz * 30 + u.id * 5) % 30
				else
					klip, f = "idle", floor(teraz * 24 + u.id * 7) % 60
				end
			end
		end
		if u.spada then
			u.spada -= (30 + (15 - u.spada) * 16) * dt
			if u.spada <= 0 then
				u.spada = nil
				E.pyl("kurz", V3(u.x, 0.6, u.z), { skala = u.s })
				if u.s > 1.25 then E.pyl("fala", V3(u.x, 0.3, u.z), { skala = 0.5 * u.s }); if self.wlasna then self.trzask = (self.trzask or 0) + 0.5 end end
			else
				dy += u.spada
				klip, f = "spadanie", floor(teraz * 30) % 12
			end
		end
		if t.wys > 0 and st ~= S.wciagany then
			dy += t.wys + sin(teraz * 3.2 + u.faza) * 0.5
			pochyl += -r * 0.35
			if klip == "bieg" then klip, f = "idle", floor(teraz * 20 + u.id) % 60 end
		elseif t.id == "ghost" then
			dy += 0.6 + sin(teraz * 2.6 + u.faza) * 0.35
		end
		if u.bol then u.bol -= dt; pochyl += sin(u.bol * 60) * 0.18; if u.bol <= 0 then u.bol = nil end end
		u.y = dy
		local cf = CFrame.new(u.x, dy, u.z) * CFrame.Angles(0, u.yaw, pochyl)
		if przod ~= 0 then cf *= CFrame.new(0, 0, -przod) end
		local p = poza(t, klip, f)
		local cz = u.cz
		local n = #p
		for i = 1, n do
			local c = cz[i]
			c.off = p[i]
			table.insert(lista, c.p)
			table.insert(cele, cf * p[i])
		end
		for i, c in t.dod do
			local o
			if c.nazwa == "Orbita" then o = CFrame.new(c.poz) * CFrame.Angles(0.24, teraz * 1.4 + u.faza, 0)
			elseif c.nazwa == "Dysk" then o = CFrame.new(c.poz) * CFrame.Angles(0.2, -teraz * 2.4, 0)
			elseif c.nazwa == "Ogniki" then o = CFrame.new(c.poz + V3(0, sin(teraz * 2.4 + u.faza) * 0.2, 0)) * CFrame.Angles(0, teraz * 1.2, 0)
			else o = CFrame.new(c.poz) end
			o *= c.off
			local e = cz[n + i]
			e.off = o
			table.insert(lista, e.p)
			table.insert(cele, cf * o)
		end
		if self.szal and rnd() < dt * 3 then E.pyl("zloto", V3(u.x, 1.5, u.z), { ile = 0.4 }) end
	end
	for _, w in self.w do
		local q = min(1.25, (teraz - w.t0) / w.dur)
		w.x, w.z = w.fx + (w.tx - w.fx) * q, w.fz + (w.tz - w.fz) * q
		w.yaw += ((w.cy - w.yaw + pi) % (2 * pi) - pi) * a9
		w.at += dt
		w.wiek += dt
		local y, rz, rx, pr = 0, 0, 0, 0
		local f = teraz * 10 + w.faza
		if w.stan == S.ogluszony then rz = sin(teraz * 20) * 0.25; rx = 0.3
		elseif w.co == "kurz" then y = abs(sin(f)) * 1.3; rz = sin(f) * 0.18; rx = cos(f * 2) * 0.12
		elseif w.co == "gabka" then y = abs(sin(f * 0.6)) * 0.8; rz = sin(f * 0.6) * 0.16
		else rz = sin(f * 3) * 0.02; w.obr = (w.obr or 0) + dt * 0 end
		if w.at < 0.3 then pr = sin(w.at / 0.3 * pi) * 2; rx -= sin(w.at / 0.3 * pi) * 0.4 end
		local m = min(1, w.wiek / 0.25)
		table.insert(lista, w.p)
		table.insert(cele, CFrame.new(w.x, y - (1 - m) * 3, w.z) * CFrame.Angles(0, w.yaw, 0) * CFrame.new(0, 0, -pr) * CFrame.Angles(rx, 0, rz) * w.off)
	end
end
-- wygrana: koty ustawiają się w szeregach za kotem gracza, przodem do kamery; małe z przodu, wielkie z tyłu
function A:szereg(x: number, z: number, teraz: number)
	local l = {}
	for _, u in self.u do table.insert(l, u) end
	table.sort(l, function(a, b) if a.s ~= b.s then return a.s < b.s end; return a.id < b.id end)
	local rz, wRz, zR = 0, 0, z + 5.5
	for i, u in l do
		local ileW = if u.s > 1.25 then 4 else 5
		if wRz >= ileW or (wRz > 0 and rz ~= ileW) then wRz = 0; zR += 5.2 * (if u.s > 1.25 then 1.35 else 1) end
		rz = ileW
		local zostalo = min(ileW, #l - i + 1 + wRz)
		local tx = x + (wRz - (zostalo - 1) / 2) * (if ileW == 4 then 7 else 5.2) + (if zR > z + 6 and zostalo == ileW then ((i // 5) % 2) * 1.4 else 0)
		wRz += 1
		u.fx, u.fz, u.tx, u.tz = u.x, u.z, tx, zR
		local d = math.sqrt((u.tx - u.fx) ^ 2 + (u.tz - u.fz) ^ 2)
		u.t0, u.dur, u.szereg, u.stan, u.spada = teraz, 0.25 + d / 40, d / (0.25 + d / 40), S.bieg, nil
		u.cy = if d > 1.5 then atan2(-(u.tx - u.fx), -(u.tz - u.fz)) else 0
	end
end
-- przegrana: Król się budzi i wciąga wszystko, co zostało
function A:odlec()
	for id, u in self.u do
		self.u[id] = nil
		local t, cz = u.t, u.cz
		E.odlamek(cz, CFrame.new(u.x, u.y, u.z) * CFrame.Angles(0, u.yaw, 0), { v = V3((self.x0 - u.x) * 0.6, 34 + rnd() * 16, -46 - rnd() * 30), g = 14, av = V3(rnd() * 14, rnd() * 9, rnd() * 9), czas = 1.1 + rnd() * 0.4, ziemia = -9, koniec = function() oddaj(t, cz) end })
	end
	self.ile = 0
end
function A:gdzie(id): Vector3?
	local u = self.u[id]
	if u then return V3(u.x, u.y + 1.8 * u.s, u.z) end
	local w = self.w[id]
	if w then return V3(w.x, 2, w.z) end
	return nil
end
function A:kot(id) return self.u[id] end
-- najbliższy potwór (dla kota gracza)
function A:potworObok(poz: Vector3, r: number)
	local naj, o = nil, r
	for _, w in self.w do
		local d = math.sqrt((w.x - poz.X) ^ 2 + (w.z - poz.Z) ^ 2)
		if d < o then naj, o = w, d end
	end
	return naj, o
end
function A:wyczysc()
	for _, u in self.u do oddaj(u.t, u.cz) end
	for _, w in self.w do w.p:Destroy() end
	table.clear(self.u)
	table.clear(self.w)
	table.clear(self.polk)
	table.clear(self.wyb)
	self.nr, self.ile, self.wiwat, self.szal = 0, 0, false, false
end
return A
