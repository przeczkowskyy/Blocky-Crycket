--!nonstrict
-- Kocia armia: tłum. Każdy kot to 5–8 części, pozy liczone raz na typ, ruch zbiorczo (BulkMoveTo).
local W = game:GetService("ReplicatedStorage"):WaitForChild("Armia")
local D, B = require(W:WaitForChild("Dane")), require(W:WaitForChild("Bitwa"))
local Sz = require(script.Parent.Szkielet)
local M = require(script.Parent.Modele)
local E = require(script.Parent.Efekty)
local Dz = require(script.Parent.Dzwiek)
local Szt = require(script.Parent.Sztuczki)
local S = B.S
local A = {}
A.__index = A
local V3 = Vector3.new
local sin, cos, pi, abs, atan2, min, max, floor, rnd, exp = math.sin, math.cos, math.pi, math.abs, math.atan2, math.min, math.max, math.floor, math.random, math.exp
local KOSC = { cialo = 1, glowa = 3, rekaL = 4, rekaP = 7, nogaL = 10, nogaP = 12, ogon = 14 }
local DALEKO = CFrame.new(0, -400, 0)

------------------------------------------------------------------ typ = kot w jednej odmianie
local typy = {}
-- wiekszy: ten sam kot w innej skali (najazd Króla: z daleka zwykły byłby za mały)
local function typ(id, war, wiekszy: number?)
	local kl = id .. war .. (wiekszy or "")
	local t = typy[kl]
	if t then return t end
	local m, d = M.dane.armia[id], D.koty[id]
	local s = (d.skala or 1) * (wiekszy or 1)
	t = { id = id, war = war, d = d, s = s, m = m, cz = {}, dod = {}, stawy = Sz.stawy(m, s), pozy = {}, wolne = {} }
	for nazwa, o in m.cz do
		local k = KOSC[nazwa]
		if k then
			table.insert(t.cz, { o = o, k = k, off = M.przesun(o, s), nazwa = nazwa })
		else
			local q = m.kosci[nazwa]
			local r = t.stawy[Sz.nr[q[1]] or 1]
			table.insert(t.dod, { o = o, nazwa = nazwa, off = M.przesun(o, s), poz = r + V3(q[2], q[3], q[4]) * s })
			if nazwa == "Skrzydla" then t.skrzydla = { k = Sz.nr[q[1]], o = CFrame.new(V3(q[2], q[3], q[4]) * s) } end -- jadą z tułowiem, a nie obok niego
		end
	end
	t.wys = if d.lata then (if id == "plane" then 5.5 elseif id == "angel" then 3.4 else 2.4) else 0
	typy[kl] = t
	return t
end
-- MEGA i GIGA: duży kot (smok, jednorożec) rośnie mniej, bo stałby tuż przed kamerą i zasłaniał pół pola
local function wzrost(id: string, lvl: number): number?
	local m = D.MEGA.skala[lvl]
	return if m then min(m, 2.9 / (D.koty[id].skala or 1)) else nil
end
local swiat = table.create(Sz.N, CFrame.identity)
local function poza(t, klip, f)
	local k = t.pozy[klip]
	if not k then k = {}; t.pozy[klip] = k end
	local w = k[f]
	if w then return w end
	Sz.policz(swiat, CFrame.identity, t.stawy, Sz.pozaKota(t.id, Sz.klip(klip), f), t.s)
	w = {}
	for i, c in t.cz do
		local b = swiat[c.k]
		if c.k == 1 then b = b:Lerp(swiat[2].Rotation + b.Position, 0.55) end
		w[i] = b * c.off
	end
	if t.skrzydla then w.skrzydla = swiat[t.skrzydla.k] * t.skrzydla.o end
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
-- pojedynczy kot poza bitwą, z tej samej puli części: lista do E.odlamek jest w q.cz
function A.sam(id: string, war: number, wiekszy: number?, rodzic: Instance)
	local t = typ(id, war, wiekszy)
	return { t = t, cz = wez(t, rodzic), s = t.s }
end
function A.samKrok(q, cf: CFrame, klip: string, f: number, lista, cele)
	local p = poza(q.t, klip, f)
	local n = #p
	for i = 1, n do
		q.cz[i].off = p[i]
		table.insert(lista, q.cz[i].p)
		table.insert(cele, cf * p[i])
	end
	for i, c in q.t.dod do
		local e = q.cz[n + i]
		e.off = (if c.nazwa == "Skrzydla" then p.skrzydla * CFrame.Angles(sin(os.clock() * 42) * 0.3, 0, 0) else CFrame.new(c.poz)) * c.off
		table.insert(lista, e.p)
		table.insert(cele, cf * e.off)
	end
end
function A.samKoniec(q)
	for _, c in q.cz do c.p.LocalTransparencyModifier = 0 end
	oddaj(q.t, q.cz)
end
-- wczytuje siatki i pierwszą pozę typów z talii, zanim wejdą na tor
function A.przygotuj(lista)
	for _, w in lista do typ(w.id, w.war or 1); M.wczytaj(M.nazwyKota("armia", w.id)) end
end

function A.nowa(x0: number, rodzic: Instance, wlasna: boolean)
	return setmetatable({ x0 = x0, u = {}, w = {}, nr = 0, rodzic = rodzic, wlasna = wlasna, stop = 0, szal = false, wiwat = false, cel = nil, polk = {}, wyb = {}, skoki = {}, ile = 0 }, A)
end

-- potwór, którego model jeszcze się nie wgrał, wygląda jak kuchenny krewny
local ZASTEPCA = { kaczuszka = "kurz", krab = "gabka", mrowka = "kurz", slimak = "gabka", kret = "robot", pchla = "kurz", kapsulka = "gabka" }
------------------------------------------------------------------ bańki na kotach
function A:wBanke(id)
	local u = self.u[id]
	if not u or u.banka then return end
	-- przy Królu Mrozie bańka jest bryłą lodu i stoi na podłodze
	local lod = self.lod
	u.banka = { p = if lod then Szt.lod(self.rodzic) else Szt.banka(self.rodzic), t = 0, y = 0, lod = lod }
	E.pyl("mydlo", V3(u.x, u.y + 2, u.z))
	if self.wlasna then Dz.graj("sprezyna", { tempo = 1.5, glosnosc = 0.6, co = 0.06 }) end
end
local function pusc(u) if u.banka then u.banka.p:Destroy(); u.banka = nil end end
-- pękła: kot spada na łapy; gracz = przebita ciosem
function A:pekaBanka(id, gracz)
	local u = self.u[id]
	if not u then return end
	local z = V3(u.x, u.y + 2 * u.s, u.z)
	E.pyl("mydlo", z, { skala = 1.5 * u.s })
	if self.wlasna then
		Dz.graj("pop", { tempo = if gracz then 0.75 else 1.1, glosnosc = 1.2 })
		if gracz then
			E.napis(z + V3(0, 2.5, 0), if u.banka and u.banka.lod then "CRACK!" else "POP!", { waga = 1, kolor = Color3.fromHex("#8CE8FF"), wielkosc = 44, czas = 0.8, wznos = 5 })
			E.pyl("fala", V3(u.x, 0.4, u.z), { skala = 0.55, kolor = Color3.fromHex("#BFF1FF") })
		end
	end
	if u.banka then u.spada = max(0.5, u.banka.y); pusc(u) end
end
------------------------------------------------------------------ migawka
function A:migawka(koty, wrogowie, teraz: number, dur: number)
	self.nr += 1
	local nr, x0 = self.nr, self.x0
	local urosl = {} -- koty, które w tej migawce stały się MEGA albo GIGA
	for _, k in koty do
		local u = self.u[k.id]
		local x, z = x0 + k.b, -k.p
		local lvl = k.lvl or 0
		if u and lvl ~= u.lvl then
			-- trzy w jednym: te same części w większej skali
			oddaj(u.t, u.cz)
			u.t = typ(k.kot, k.war, wzrost(k.kot, lvl))
			u.cz, u.s, u.lvl, u.rosnie = wez(u.t, self.rodzic), u.t.s, lvl, 0.5
			urosl[k.kot] = u
		end
		if not u then
			local t = typ(k.kot, k.war, wzrost(k.kot, lvl))
			local s = t.s
			u = { id = k.id, t = t, cz = wez(t, self.rodzic), x = x, z = z, fx = x, fz = z, tx = x, tz = z, t0 = teraz, dur = dur, yaw = 0, cy = 0, y = 0, ciosy = k.ciosy, at = 9, kt = rnd() * 0.4, v = 0, wiek = if nr == 1 then 1 else 0, stan = k.stan, hp = k.hp, gw = k.gw, faza = rnd() * 6, s = s, lvl = lvl }
			self.u[k.id] = u
			self.ile += 1
			if nr > 1 and k.stan ~= S.lot then
				u.spada = 15
				if self.wlasna then Dz.graj("wyslij", { tempo = 1.25 - 0.3 * min(1, (s - 1) * 1.6) }) end
			end
		else
			u.fx, u.fz, u.tx, u.tz, u.t0, u.dur = u.sx or u.x, u.sz or u.z, x, z, teraz, dur
			if k.ciosy ~= u.ciosy then u.ciosy, u.at = k.ciosy, 0 end
			if k.hp < u.hp - 0.02 then u.bol = 0.16 end
			if k.stan == S.ogluszony and u.stan ~= S.ogluszony then E.pyl("gwiazdki", V3(u.x, 5 * u.s, u.z)) end
			if k.stan == S.strach and u.stan ~= S.strach and self.wlasna and rnd() < 0.4 then E.napis(V3(u.x, 5.5, u.z), "!!!", { kolor = Color3.fromHex("#8CFF7A"), wielkosc = 30, czas = 0.7 }); Dz.graj("strach") end
			u.stan, u.hp = k.stan, k.hp
		end
		u.nr, u.aura, u.tar = nr, k.aura, k.tarcza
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
		if u.nr ~= nr then
			self.u[id] = nil
			self.ile -= 1
			local g = urosl[u.t.id]
			if g and u.lvl < g.lvl then self:wlec(u, g) else self:polegl(u) end
		end
	end
	for _, k in wrogowie do
		local w = self.w[k.id]
		local x, z = x0 + k.b, -k.p
		if not w then
			local o = (M.dane.rzeczy[k.co] or M.dane.rzeczy[ZASTEPCA[k.co]]).cz.Cialo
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
-- dwa koty wskakują w trzeciego i robi się MEGA
function A:wlec(u, g)
	pusc(u)
	local t = u.t
	E.odlamek(u.cz, CFrame.new(u.x, u.y, u.z) * CFrame.Angles(0, u.yaw, 0), { v = V3(g.x - u.x, 3, g.z - u.z) / 0.2, g = 0, czas = 0.2, av = V3(0, 18, 0), ziemia = -99, koniec = function() E.pyl("pop", V3(g.x, 2 * g.s, g.z), { skala = 1.2 }); oddaj(t, u.cz) end })
end
function A:polegl(u)
	local cf = CFrame.new(u.x, u.y, u.z) * CFrame.Angles(0, u.yaw, 0)
	local t = u.t
	pusc(u)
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
	E.pyl("pop", p, { skala = if w.co == "robot" then 1.8 elseif w.co == "gabka" or w.co == "krab" then 1.4 else 1, kolor = if w.co == "kaczuszka" then Color3.fromHex("#FFE46B") elseif w.co == "krab" then Color3.fromHex("#FF8A6B") else nil })
	if self.wlasna then
		if w.co == "kaczuszka" then Dz.graj("boing", { tempo = 2, glosnosc = 0.5, co = 0.05 }) end
		Dz.graj("pop", { tempo = if w.co == "kurz" or w.co == "kaczuszka" then 1.5 else 1 })
	end
	E.odlamek({ { p = w.p, off = w.off } }, CFrame.new(w.x, 0, w.z), { v = V3((rnd() - 0.5) * 24, 28, -18 - rnd() * 16), czas = 0.7 })
end

------------------------------------------------------------------ rozstaw: kto stoi w kimś, ten odsuwa się na bok (tylko obraz, walka liczy się po staremu)
local lu = {}
function A:rozsun(dt: number)
	self.rt = (self.rt or 0) + dt
	if self.rt < 0.033 then return end
	local d = min(0.1, self.rt)
	self.rt = 0
	table.clear(lu)
	for _, u in self.u do
		if u.stan ~= S.lot and u.stan ~= S.wciagany and not u.banka and not u.szereg and not u.spada and u.sx then table.insert(lu, u) end
	end
	local a, luz = min(1, d * 9), 1 - min(1, d * 1.6)
	for i, u in lu do
		local x, z, px, pz = u.sx + (u.ox or 0), u.sz + (u.oz or 0), 0, 0
		for j, w in lu do
			if j ~= i then
				local dx, dz = x - w.sx - (w.ox or 0), z - w.sz - (w.oz or 0)
				local m = 1.35 * (u.s + w.s)
				local o = dx * dx + dz * dz
				if o < m * m then
					o = math.sqrt(o)
					if o < 0.1 then dx, dz, o = if u.id > w.id then 0.1 else -0.1, 0, 0.1 end
					local sila = (m - o) / o * w.s / (u.s + w.s)
					px += dx * sila
					pz += dz * sila * 0.55
				end
			end
		end
		-- gdy zrobi się luźno, wraca na swoje miejsce; nie wychodzi poza tor
		local brzeg = 15.5 - abs(u.sx - self.x0)
		u.nx = math.clamp((u.ox or 0) * luz + px * a, if u.sx < self.x0 then -max(0, brzeg) else -6, if u.sx > self.x0 then max(0, brzeg) else 6)
		u.nz = math.clamp((u.oz or 0) * luz + pz * a, -4, 4)
	end
	for _, u in lu do u.ox, u.oz = u.nx, u.nz end
end
------------------------------------------------------------------ klatka
local KROK = 30
function A:krok(dt: number, teraz: number, lista, cele)
	local a9 = 1 - exp(-12 * dt)
	if self.wlasna then self:rozsun(dt) end
	for _, u in self.u do
		local t = u.t
		local q = min(if u.szereg then 1 else 1.25, (teraz - u.t0) / u.dur)
		u.sx, u.sz = u.fx + (u.tx - u.fx) * q, u.fz + (u.tz - u.fz) * q
		if u.ox then
			local w = min(1, dt * 14)
			u.wx, u.wz2 = (u.wx or 0) + (u.ox - (u.wx or 0)) * w, (u.wz2 or 0) + (u.oz - (u.wz2 or 0)) * w
			u.x, u.z = u.sx + u.wx, u.sz + u.wz2
		else
			u.x, u.z = u.sx, u.sz
		end
		if u.szereg then if q < 1 then u.v = u.szereg else u.v, u.cy = 0, 0 end end
		local r = (u.cy - u.yaw + pi) % (2 * pi) - pi
		u.yaw += r * a9
		u.wiek += dt
		u.at += dt
		local st = u.stan
		local klip, f, pochyl, dy, przod = "idle", 0, 0, 0, 0
		if st == S.lot then
			u.lt = (u.lt or 0) + dt
			local sk = self.skoki[u.id] -- trafiona karta: szybki skok prosto na wieżę
			dy = sin(min(1, u.lt / (sk or 0.9)) * pi) * (if sk then 9 else 13)
			klip, f = "skok", floor(u.lt * KROK) % 16
			if sk then if t.id == "frog" then E.pyl("krople", V3(u.x, dy + 1, u.z), { kolor = Color3.fromHex("#8CDB5E") }) else E.pyl("zloto", V3(u.x, dy + 1.5, u.z), { ile = 0.5 }) end end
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
		local bn = u.banka
		if bn then
			-- wisi w bańce i powoli się przekręca
			bn.t += dt
			bn.y = if bn.lod then 0.2 else 4.6 * (1 - exp(-5 * bn.t)) + sin(teraz * 2.1 + u.faza) * 0.5
			dy += bn.y
			klip, f = "spadanie", if bn.lod then 4 else floor(teraz * 9 + u.id) % 12
			if not bn.lod then
				pochyl += sin(teraz * 1.5 + u.faza) * 0.55
				u.yaw += dt * 1.6
			end
		end
		if t.wys > 0 and st ~= S.wciagany then
			dy += t.wys + sin(teraz * 3.2 + u.faza) * 0.5
			pochyl += -r * 0.35
			if klip == "bieg" then klip, f = "idle", floor(teraz * 20 + u.id) % 60 end
		elseif t.id == "ghost" then
			dy += 0.6 + sin(teraz * 2.6 + u.faza) * 0.35
		end
		-- wzmocniony kot sypie iskrami, osłonięty puszcza niebieskie bańki
		if self.wlasna then
			if u.aura and rnd() < dt * 1.3 then E.pyl("zloto", V3(u.x, dy + 0.8, u.z), { ile = 0.3, kolor = Color3.fromHex("#FFA23C") }) end
			if u.tar and rnd() < dt * 1.6 then E.pyl("banki", V3(u.x, dy + 2, u.z), { ile = 0.4, kolor = Color3.fromHex("#8CD8FF") }) end
		end
		if u.bol then u.bol -= dt; pochyl += sin(u.bol * 60) * 0.18; if u.bol <= 0 then u.bol = nil end end
		-- przyjęcie urodzinowe: podskoki; taco: salto po nokaucie; rekin: kłapnięcie
		if u.impreza then
			u.impreza -= dt
			dy += abs(sin(teraz * 9 + u.faza)) * 1.1
			if rnd() < dt * 1.6 then E.pyl("konfetti", V3(u.x, u.y + 3 * u.s, u.z), { ile = 0.15, kolor = Color3.fromHSV(rnd(), 0.6, 1) }) end
			if u.impreza <= 0 then u.impreza = nil end
		end
		local obrot
		if u.rosnie then
			-- właśnie urósł: podskok z obrotem i tąpnięcie przy lądowaniu
			u.rosnie -= dt
			local v = 1 - max(0, u.rosnie) / 0.5
			dy += sin(v * pi) * 5 * u.s
			obrot = CFrame.Angles(0, v * 2 * pi, 0)
			if u.rosnie <= 0 then
				u.rosnie = nil
				E.pyl("fala", V3(u.x, 0.4, u.z), { skala = 0.8 * u.s, kolor = Color3.fromHex("#FFE46B") })
				if self.wlasna then self.trzask = (self.trzask or 0) + 0.4 * u.s end
			end
		elseif u.wstaje then
			u.wstaje -= dt
			local v = 1 - max(0, u.wstaje) / 0.6
			dy += sin(v * pi) * 7
			obrot = CFrame.new(0, 1.8 * u.s, 0) * CFrame.Angles(-v * 2 * pi, 0, 0) * CFrame.new(0, -1.8 * u.s, 0)
			if u.wstaje <= 0 then u.wstaje = nil end
		elseif u.chaps then
			u.chaps -= dt
			local v = 1 - max(0, u.chaps) / 0.35
			przod += sin(v * pi) * 3.4
			obrot = CFrame.Angles(-sin(v * pi) * 0.55, 0, 0)
			if u.chaps <= 0 then u.chaps = nil end
		end
		u.y = dy
		local cf = CFrame.new(u.x, dy, u.z) * CFrame.Angles(0, u.yaw, pochyl)
		if przod ~= 0 then cf *= CFrame.new(0, 0, -przod) end
		if obrot then cf *= obrot end
		if bn then
			local sr = (5.9 + sin(teraz * 7 + u.faza) * 0.22) * u.s * min(1, 0.3 + bn.t * 5)
			bn.p.Size = if bn.lod then V3(4.4, 5.6 * min(1, 0.2 + bn.t * 6), 4.4) * u.s else V3(sr, sr * (1 + sin(teraz * 5 + u.faza) * 0.04), sr)
			table.insert(lista, bn.p)
			table.insert(cele, if bn.lod then CFrame.new(u.x, bn.p.Size.Y / 2 + 0.3, u.z) * CFrame.Angles(0, u.yaw + 0.3, 0) else CFrame.new(u.x, dy + 1.9 * u.s, u.z))
		end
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
			elseif c.nazwa == "Skrzydla" then o = p.skrzydla * CFrame.Angles(sin(teraz * 42 + u.faza) * 0.3, 0, 0)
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
		local y, rz, rx, pr, bok = 0, 0, 0, 0, 0
		local f = teraz * 10 + w.faza
		if w.stan == S.ogluszony then rz = sin(teraz * 20) * 0.25; rx = 0.3
		elseif w.co == "kurz" then y = abs(sin(f)) * 1.3; rz = sin(f) * 0.18; rx = cos(f * 2) * 0.12
		elseif w.co == "kaczuszka" then y = abs(sin(f * 1.1)) * 0.7; rz = sin(f * 1.1) * 0.3
		elseif w.co == "krab" then y = abs(sin(f * 1.6)) * 0.25; rz = sin(f * 1.6) * 0.09; bok = 0.9 + sin(teraz * 1.3 + w.faza) * 0.25 -- kraby chodzą bokiem
		elseif w.co == "gabka" then y = abs(sin(f * 0.6)) * 0.8; rz = sin(f * 0.6) * 0.16
		elseif w.co == "mrowka" then y = abs(sin(f * 2.2)) * 0.25; rz = sin(f * 2.2) * 0.12; bok = sin(f * 0.7) * 0.2
		elseif w.co == "slimak" then rx = sin(f * 0.5) * 0.07; y = abs(sin(f * 0.5)) * 0.12
		elseif w.co == "kret" then rz = sin(f * 0.9) * 0.14; y = abs(sin(f * 0.9)) * 0.4
		elseif w.co == "pchla" then y = abs(sin(f * 0.8)) * 4.2; rx = cos(f * 0.8) * 0.35
		elseif w.co == "kapsulka" then rz = sin(f) * 0.3; y = abs(sin(f)) * 0.7
		else rz = sin(f * 3) * 0.02; w.obr = (w.obr or 0) + dt * 0 end
		if w.at < 0.3 then pr = sin(w.at / 0.3 * pi) * 2; rx -= sin(w.at / 0.3 * pi) * 0.4 end
		local m = min(1, w.wiek / 0.25)
		table.insert(lista, w.p)
		table.insert(cele, CFrame.new(w.x, y - (1 - m) * 3, w.z) * CFrame.Angles(0, w.yaw, 0) * CFrame.new(0, 0, -pr) * CFrame.Angles(rx, bok, rz) * w.off)
	end
end
-- wygrana: koty ustawiają się w szeregach za kotem gracza, przodem do kamery; małe z przodu, wielkie z tyłu
function A:szereg(x: number, z: number, teraz: number)
	local l = {}
	-- niedobitki pękają, żeby nie stały wśród zwycięzców
	for id, w in self.w do self.w[id] = nil; self:pekl(w) end
	for id, u in self.u do if u.banka then self:pekaBanka(id) end; table.insert(l, u) end
	table.sort(l, function(a, b) if a.s ~= b.s then return a.s < b.s end; return a.id < b.id end)
	-- rząd mieści tyle kotów, ile wejdzie na szerokość toru; MEGA i GIGA zajmują więcej miejsca
	local rzedy, rzad, szer = {}, {}, 0
	for _, u in l do
		local w = 4.7 * u.s
		if #rzad > 0 and szer + w > 27 then table.insert(rzedy, rzad); rzad, szer = {}, 0 end
		table.insert(rzad, { u = u, w = w })
		szer += w
	end
	if #rzad > 0 then table.insert(rzedy, rzad) end
	local zR = z + 3
	for nr, r in rzedy do
		local suma, s = 0, 0
		for _, q in r do suma += q.w; s = max(s, q.u.s) end
		zR += 2.6 * s
		local x1 = x - suma / 2 + (if nr % 2 == 0 and suma < 24 then 1.4 else 0)
		for _, q in r do
			local u, tx = q.u, x1 + q.w / 2
			x1 += q.w
			u.fx, u.fz, u.tx, u.tz, u.ox, u.wx, u.wz2 = u.x, u.z, tx, zR, nil, nil, nil
			local d = math.sqrt((u.tx - u.fx) ^ 2 + (u.tz - u.fz) ^ 2)
			u.t0, u.dur, u.szereg, u.stan, u.spada = teraz, 0.25 + d / 40, d / (0.25 + d / 40), S.bieg, nil
			u.cy = if d > 1.5 then atan2(-(u.tx - u.fx), -(u.tz - u.fz)) else 0
		end
		zR += 2.6 * s
	end
end
-- przegrana: Król się budzi i wciąga wszystko, co zostało
function A:odlec()
	for id, u in self.u do
		self.u[id] = nil
		pusc(u)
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
	for _, u in self.u do pusc(u); oddaj(u.t, u.cz) end
	for _, w in self.w do w.p:Destroy() end
	table.clear(self.u)
	table.clear(self.w)
	table.clear(self.polk)
	table.clear(self.wyb)
	table.clear(self.skoki)
	self.nr, self.ile, self.wiwat, self.szal = 0, 0, false, false
end
return A
