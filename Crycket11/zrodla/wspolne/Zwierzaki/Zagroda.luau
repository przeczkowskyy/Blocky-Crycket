--!native
--!optimize 2
-- Zagroda w lobby: do 10 zwierzaków różnej wielkości chodzi w podskokach, zatrzymuje się, rozgląda i czasem podskakuje z radości.
--   local g = Zagroda.nowa(rodzic, LobbyDane.ZAGRODY[nr])   g:pety({ { uid, id, wariant, rozmiar }, … })   g:ustaw(t, dt)   g:usun()
-- Zwierzaki to koła na płaskiej ziemi: odpychają się od siebie i nie dotykają płotka. Daleko od kamery ruch liczy się rzadziej.
local Zwierzaki = require(script.Parent)
local Katalog = require(script.Parent.Parent:WaitForChild("Katalog"))
local V3, CF, KAT = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, max, min, clamp, sqrt, abs, exp = math.sin, math.cos, math.pi, math.max, math.min, math.clamp, math.sqrt, math.abs, math.exp
local G = {}
G.__index = G
local PLOT = 0.9 -- wolne miejsce przy płotku
local TLOK = 0.48 -- jaką część podłogi mogą zająć zwierzaki; gdy jest ciaśniej, wszystkie są odrobinę mniejsze
local BLISKO, DALEKO = 75, 150 -- studa od kamery

local function losuj(a, b) return a + (b - a) * math.random() end
local function roznica(a, b) return (b - a + pi) % (2 * pi) - pi end

function G.nowa(rodzic, zagroda)
	local LobbyDane = require(script.Parent.Parent:WaitForChild("LobbyDane"))
	local dom = Instance.new("Folder")
	dom.Name = "Zwierzaki"
	dom.Parent = rodzic
	return setmetatable({ dom = dom, cf = LobbyDane.CF * zagroda.cf, hx = zagroda.szer / 2 - PLOT, hz = zagroda.gl / 2 - PLOT, p = {}, dlug = 0, nr = math.random(0, 11), klatka = 0 }, G)
end
function G:usun()
	self.koniec = true
	for _, p in self.p do p.z:usun() end
	self.p = {}
	self.dom:Destroy()
end

-- Zostawia te, które już chodzą, usuwa brakujące, a nowe dokłada po jednym (pierwszy taki model buduje się kilka klatek).
function G:pety(lista)
	local chce = {}
	for i, w in lista do chce[tostring(w.uid or i)] = w end
	for i = #self.p, 1, -1 do
		local p = self.p[i]
		local w = chce[p.uid]
		if w and w.id == p.id and w.wariant == p.wariant and w.rozmiar == p.rozmiar then
			chce[p.uid] = nil
		else
			p.z:usun()
			table.remove(self.p, i)
		end
	end
	self.zmiana = (self.zmiana or 0) + 1
	local moja = self.zmiana
	self:_scisk(lista)
	task.spawn(function()
		for uid, w in chce do
			if self.koniec or self.zmiana ~= moja then return end
			if not Katalog.wg.PETY[w.id] then continue end
			local z = Zwierzaki.nowy(w.id, w.wariant, w.rozmiar)
			if self.koniec or self.zmiana ~= moja then return z:usun() end
			local p = { z = z, uid = uid, id = w.id, wariant = w.wariant, rozmiar = w.rozmiar, k0 = z.k, kat = losuj(-pi, pi), stan = "stoi", czas = losuj(0.2, 2), faza = 0, bieg = 0, skok = 0, patrz = 0, styl = z.styl, wejscie = 0 }
			z:rozmiar(p.k0 * self.sc)
			p.r = z.r
			p.x, p.y = self:_miejsce(p)
			table.insert(self.p, p)
			z:pokaz(true, self.dom)
			task.wait()
		end
	end)
end
-- gdy zwierzaki nie mieszczą się na podłodze, wszystkie maleją tak samo, więc kolosalny zostaje największy
function G:_scisk(lista)
	local pole = 0
	for _, w in lista do
		if Katalog.wg.PETY[w.id] then
			local r = Zwierzaki.dane(w.id).r * Zwierzaki.skala(w.rozmiar)
			pole += pi * r * r
		end
	end
	self.sc = min(1, sqrt(TLOK * 4 * self.hx * self.hz / max(pole, 1)))
	for _, p in self.p do
		p.z:rozmiar(p.k0 * self.sc)
		p.r = p.z.r
	end
end
function G:_miejsce(p, blisko) -- wolne miejsce: najlepsze z kilku losowych
	local nx, nz, naj = 0, 0, -1e9
	local gx, gz = max(0, self.hx - p.r), max(0, self.hz - p.r)
	for _ = 1, 7 do
		local x, z = losuj(-gx, gx), losuj(-gz, gz)
		local luz = 1e9
		for _, q in self.p do
			if q ~= p then luz = min(luz, sqrt((q.x - x) ^ 2 + (q.y - z) ^ 2) - q.r - p.r) end
		end
		luz = min(luz, 1.5)
		if blisko then luz -= 0.05 * sqrt((p.x - x) ^ 2 + (p.y - z) ^ 2) end
		if luz > naj then nx, nz, naj = x, z, luz end
	end
	return nx, nz
end

function G:_ruch(p, dt)
	p.czas -= dt
	local k = p.z.k
	if p.stan == "stoi" then
		if p.czas <= 0 then
			local c = math.random()
			if c < 0.62 then
				p.stan, p.cx, p.cy = "idzie", self:_miejsce(p, true)
				p.czas = 7
			elseif c < 0.80 then
				p.stan, p.czas, p.obrot = "radosc", 0.85, if math.random() < 0.4 then 2 * pi else 0
			else
				p.czas = losuj(1.2, 3)
				p.cel = p.kat + losuj(-1.4, 1.4)
			end
		elseif p.cel then
			local d = roznica(p.kat, p.cel)
			p.kat += d * (1 - exp(-3 * dt))
			if abs(d) < 0.05 then p.cel = nil end
		end
	elseif p.stan == "idzie" then
		local dx, dz = p.cx - p.x, p.cy - p.y
		local d = sqrt(dx * dx + dz * dz)
		if d < 0.35 + 0.2 * k or p.czas <= 0 then
			p.stan, p.czas, p.cel = "stoi", losuj(1.2, 4.2), p.kat + losuj(-0.9, 0.9)
		else
			local r = roznica(p.kat, math.atan2(-dx, -dz))
			p.kat += clamp(r * 6, -4.2, 4.2) * dt
			local wprzod = clamp(cos(r), 0, 1)
			local h = if p.styl == "dwa" or p.styl == "owad" then 0.8 else (if (Zwierzaki.podskok(p.faza)) > 0 then 1.30 else 0.10) -- stopy nie ślizgają się przy lądowaniu
			local v = 2.5 * sqrt(k) * wprzod * h * p.bieg * min(1, d)
			p.x -= sin(p.kat) * v * dt
			p.y -= cos(p.kat) * v * dt
		end
	else -- radość: wysoki podskok, czasem z obrotem
		if p.czas <= 0 then p.stan, p.czas, p.skok = "stoi", losuj(0.8, 2.6), 0 end
	end
	local x = if p.stan == "radosc" then clamp(1 - p.czas / 0.85, 0, 1) else 0
	p.skok = if x > 0.18 then 4 * ((x - 0.18) / 0.82) * (1 - (x - 0.18) / 0.82) * 0.75 * sqrt(k) else 0
	p.zgniot = if x > 0 and x <= 0.18 then sin(pi * x / 0.18) else 0
	p.kreci = if x > 0.18 then (p.obrot or 0) * (x - 0.18) / 0.82 else 0
	p.bieg += ((if p.stan == "idzie" then 1 else 0) - p.bieg) * (1 - exp(-7 * dt))
	if p.bieg > 0.01 then p.faza += dt * Zwierzaki.tempo(k) else p.faza = 0 end
	p.wejscie = min(1, p.wejscie + dt * 2.5)
end
function G:_rozsun() -- nikt nie stoi w nikim: lżejszy ustępuje bardziej
	local n = #self.p
	for i = 1, n - 1 do
		local a = self.p[i]
		for j = i + 1, n do
			local b = self.p[j]
			local dx, dz = b.x - a.x, b.y - a.y
			local m = a.r + b.r + 0.12
			local d2 = dx * dx + dz * dz
			if d2 < m * m then
				local d = sqrt(d2)
				if d < 1e-3 then dx, dz, d = cos(i), sin(i), 1 end
				local w = b.r * b.r / (a.r * a.r + b.r * b.r)
				local e = (m - min(d, m)) * 0.5
				a.x -= dx / d * e * w
				a.y -= dz / d * e * w
				b.x += dx / d * e * (1 - w)
				b.y += dz / d * e * (1 - w)
				-- idący na kogoś szuka innej drogi
				if a.stan == "idzie" and a.czas < 6 then a.czas = min(a.czas, 0.35) end
				if b.stan == "idzie" and b.czas < 6 then b.czas = min(b.czas, 0.35) end
			end
		end
	end
	for _, p in self.p do
		local gx, gz = max(0, self.hx - p.r), max(0, self.hz - p.r)
		p.x, p.y = clamp(p.x, -gx, gx), clamp(p.y, -gz, gz)
	end
end

function G:ustaw(t, dt)
	if #self.p == 0 then return end
	self.dlug += dt
	self.klatka += 1
	local kam = workspace.CurrentCamera
	local od = kam.CFrame:PointToObjectSpace(self.cf.Position)
	local d = od.Magnitude
	local co = if d < BLISKO then 1 elseif d < DALEKO then 3 else 10
	if od.Z > 16 then co = 15 end -- za plecami kamery
	if (self.klatka + self.nr) % co ~= 0 then return end
	dt = min(self.dlug, 0.4)
	self.dlug = 0
	for _, p in self.p do self:_ruch(p, dt) end
	self:_rozsun()
	for _, p in self.p do
		local w = p.wejscie
		p.z:ustaw(self.cf * CF(p.x, 0, p.y) * KAT(0, p.kat + p.kreci, 0), {
			t = t, bieg = p.bieg, faza = p.faza, zgniot = p.zgniot, skok = p.skok + (1 - w) * (1 - w) * 2.2,
		})
	end
end
return G
