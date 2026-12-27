--!nonstrict
-- Kocia armia: rachunek jednej bitwy na torze. Bez API Robloxa, więc ten sam plik liczy na serwerze i w próbach (luau.exe).
-- Tor: p = postęp (0 = start, 236 = Król), b = bok. Serwer woła krok(dt) 10 razy na sekundę i zbiera b.zd (zdarzenia).
local D = require("./Dane")
local T = D.TOR
local min, max, abs, sqrt, floor, cos, sin = math.min, math.max, math.abs, math.sqrt, math.floor, math.cos, math.sin
local B = {}
B.__index = B

-- stany kota (idą w migawce do klienta)
B.S = { bieg = 0, cios = 1, ogluszony = 2, strach = 3, kropka = 4, lot = 5, stoi = 6, wciagany = 7 }
local S = B.S

------------------------------------------------------------------ siła etapu
function B.skala(etap: number)
	local pi = D.pietro(etap)
	if pi then etap = D.SEN.a + D.SEN.x * pi end -- piętro snu jest tak trudne jak baza o ułamkowym numerze
	local n, z = etap - 1, D.SKALA
	local pozno = max(0, etap - 10) -- od drugiego świata bazy rosną wolniej, ale zaczynają wyżej
	local dalej = max(0, etap - z.dalej)
	local skok = min(1, dalej) -- we śnie piętra mają ułamkowe numery, więc skok wchodzi stopniowo
	return {
		hp = z.hp * z.hpX ^ (n - pozno) * (if pozno > 0 then z.hpSwiat * z.hpX2 ^ (pozno - 1) else 1) * (z.hpX4 / z.hpX2) ^ dalej * z.hpSwiat4 ^ skok,
		-- strzały wież mają rosnąć tak jak życie kotów: od czwartej bazy szybciej, po czternastej znów wolniej
		sila = z.sila * z.silaX ^ min(n, 3) * z.silaX2 ^ min(max(0, n - 3), 10) * z.silaX3 ^ max(0, n - 13) * (z.silaX4 / z.silaX3) ^ dalej * z.silaSwiat4 ^ skok,
		rybki = z.ryb * z.rybX ^ n,
	}
end
-- cena jednego kubka z półki zależy od tego, jak daleko gracz doszedł, więc zawsze kosztuje tyle samo grania
function B.cenaPolki(rekord: number): number
	local c = B.skala(min(D.OSTATNI, max(1, rekord))).rybki * D.POLKA.cena
	local z = 10 ^ max(0, floor(math.log10(c)) - 1)
	return floor(c / z + 0.5) * z
end
B.opis = D.opis
-- skąd rusza armia: zwykle z progu, a gdy pierwszy rząd stoi dalej (wielki boss we śnie), z bliska
function B.start(opis): number return max(T.start, (if opis.p then opis.p[1] else T.rzedy[1]) - 62) end

------------------------------------------------------------------ graty na drodze
-- Układ zależy tylko od numeru bazy, więc serwer i klient liczą go osobno i nic nie trzeba przesyłać.
function B.graty(etap: number)
	local l, z = {}, etap * 7919 + 17
	local function los() z = z * 16807 % 2147483647; return z / 2147483647 end
	for _ = 1, 4 do los() end
	local opis = B.opis(etap)
	local rodzaje = D.GRATY[min(D.swiat(etap), #D.GRATY)]
	local rz = opis.p or T.rzedy
	local koniec = if opis.boss and D.jak(opis.boss) == "krol" then T.baza - 32 elseif opis.mini then (opis.pMini or T.mini) - 11 elseif opis.bezKlatki then rz[#opis.rzedy] - 9 else T.baza - 15
	local p, ost = B.start(opis) + 20, 0
	while p < koniec do
		local wolne = true
		for r = 1, #opis.rzedy do if rz[r] and abs(p - rz[r]) < 9.5 then wolne = false end end
		if wolne then
			local x = los()
			local ile = if x < 0.35 then 2 elseif x < 0.85 then 3 else 1
			for i = 1, ile do
				local nr = floor(los() * #rodzaje) + 1
				if nr == ost then nr = nr % #rodzaje + 1 end
				ost = nr
				local bok = (i - (ile + 1) / 2) * (if ile == 3 then 8.5 else 11) + (los() - 0.5) * 5
				table.insert(l, { co = rodzaje[nr], p = p + (los() - 0.5) * 4, b = min(12.5, max(-12.5, bok)), yaw = los() * 6.28 })
			end
		end
		p += 10.5
	end
	return l
end
function B.premiaSerii(n: number): number return D.SERIA.premia * min(1, n / D.SERIA.naPelna) end

------------------------------------------------------------------ nowa bitwa
-- o: { etap, talia = { { id, gw, war } }, sila, limit, regen, los = function() -> [0,1) }; we śnie także mnoz (moce), energia i rybki
function B.nowa(o)
	local opis = B.opis(o.etap)
	local sk = B.skala(o.etap)
	if o.rybki then sk.rybki = o.rybki end
	local rz, pocz = opis.p or T.rzedy, B.start(opis)
	local b = setmetatable({
		etap = o.etap, opis = opis, sk = sk, los = o.los or math.random,
		t = 0, koniec = nil, start = pocz, czas = opis.czas or (D.CZAS + (if opis.boss then 30 else 0)),
		talia = o.talia, mn = o.mnoz or {}, sila = o.sila or 1, limit = o.limit or D.ARMIA0, regen = o.regen or D.ENERGIA.regen,
		naMega = o.mnoz and o.mnoz.mega or D.MEGA.ile,
		energia = o.energia or D.ENERGIA.start, szal = o.szal or 0, szalT = 0,
		koty = {}, wrogowie = {}, budynki = {}, pociski = {}, bohaterowie = {}, zd = {}, traf = {},
		id = 0, rzad = 1, fala = {}, razemHp = 0, zadane = 0, rybki = 0, wyslane = 0, rzucone = 0, polegle = 0, zbite = 0, rozbite = 0, szalow = 0, cel = nil, celT = 0,
		kropka = nil, stop = 0, -- stop: zatrzymany czas wież (Galaxy Cat)
		kaluze = {}, padli = {}, -- plamy pasty do zębów: { p, b, r, t }; polegli czekają na lekarza
		graty = B.graty(o.etap), gratow = 0, seria = 0, seriaT = 0, seriaMaks = 0, zloty = nil,
		st = {}, pary = {}, paraTempo = 1, paraKryt = 0, mega = 0, najLvl = 0, perfekty = 0, slabeDmg = 0, kotyDmg = 0, -- st: kto ile zrobił, do raportu po walce
	}, B)
	-- klasy, które gracz wziął: bossowie boją się tylko ich, więc zawsze jest właściwa odpowiedź
	b.klasyT = {}
	for _, w in b.talia do
		local kl = D.koty[w.id].klasa
		if kl ~= "leczy" and kl ~= "wzmacnia" and not table.find(b.klasyT, kl) then table.insert(b.klasyT, kl) end
	end
	b.gratow = #b.graty
	if o.etap >= D.ZLOTY.odBazy and b.los() < (o.zloty or D.ZLOTY.szansa) then
		-- złota puszka stoi z boku, w połowie drogi: trzeba po nią podbiec samemu
		b.zloty = { p = pocz + 30 + floor(b.los() * (if opis.bezKlatki then 2 else 3)) * 46, b = if b.los() < 0.5 then -13 else 13 }
	end
	b.rzedyP = {} -- p każdego rzędu, razem z mini-bossem i klatką
	for r, rzad in opis.rzedy do
		local p = rz[r] or T.baza
		b.rzedyP[r] = p
		local ile = #rzad
		for i, typ in rzad do
			local bok = if ile == 1 then 0 elseif ile == 2 then (i - 1.5) * 15 else (i - 2) * 10.5
			b:budynek(typ, p, bok, r)
		end
	end
	b.ostatni = #opis.rzedy + 1
	if opis.boss and D.jak(opis.boss) == "krol" then
		b.ostatni = #opis.rzedy
		b.rzedyP[b.ostatni] = T.baza
		for _, x in b.budynki do
			if x.jak == "krol" then x.p = T.baza - 14; x.p0 = x.p end
		end
	else
		if opis.mini then
			b.rzedyP[b.ostatni] = opis.pMini or T.mini
			b:mini(opis.mini, b.ostatni)
			b.ostatni += 1
		end
		if opis.bezKlatki then b.ostatni -= 1 else
			b.rzedyP[b.ostatni] = T.baza
			local kl = b:budynek("baza", T.baza, 0, b.ostatni)
			-- po wielkim bossie klatka pęka szybko: największa chwila już była
			if opis.boss then b.razemHp -= kl.max * 0.6; kl.max *= 0.4; kl.hp = kl.max end
		end
	end
	for i, w in opis.potwory do b.fala[i] = { co = w.co, ile = w.ile, odstep = w.odstep, t = 3 + i * 2 } end
	return b
end

function B:nr()
	self.id = self.id % 65000 + 1
	return self.id
end
function B:zdarz(...)
	table.insert(self.zd, { ... })
end
function B:budynek(typ, p, bok, rzad)
	local d = D.budynki[typ]
	local hp = d.hp * self.sk.hp
	local x = { id = self:nr(), typ = typ, jak = D.jak(typ), p = p, b = bok, r = d.r, hp = hp, max = hp, sila = d.sila * self.sk.sila, co = d.co, zasieg = d.zasieg, rzad = rzad, cd = 1 + self.los() * 1.2, ogl = 0, bud = true, faza = nil, ft = 0, slaby = d.slaby }
	if not d.slaby then self:zmienSlabosc(x) end
	table.insert(self.budynki, x)
	self.razemHp += hp
	return x
end
-- boss, mini-boss i klatka: co kilka sekund boją się innej klasy z talii gracza
function B:zmienSlabosc(x)
	local l = self.klasyT
	x.slT = D.SLABOSC.zmiana * (0.8 + self.los() * 0.4)
	if #l == 0 then x.slaby = nil; return end
	local i = floor(self.los() * #l) + 1
	if l[i] == x.slaby and #l > 1 then i = i % #l + 1 end
	x.slaby = l[i]
end
function B:mini(m, rzad)
	local M, c = D.MINI, m[3]
	local x = self:budynek(m[1], self.rzedyP[rzad], 0, rzad)
	self.razemHp -= x.max
	x.max *= M.hp * (if c == "gruby" then 1.6 else 1)
	x.hp = x.max
	self.razemHp += x.max
	x.mini, x.nazwa, x.cecha, x.skala = true, m[2], c, M.skala
	x.r *= 1.35
	x.sila *= M.sila
	x.zasieg *= 1.15
	if c == "szybki" then x.co *= 0.5 end
	if c == "tarcza" then x.tarcza = x.max * 0.45; x.tarczaMax = x.tarcza end
	x.matkaT = 2.5
	self:zmienSlabosc(x)
	return x
end

------------------------------------------------------------------ koty
function B:staty(w)
	local k = D.koty[w.id]
	local m, mn = self.sila * D.GWIAZDKA ^ (w.gw or 0) * D.odmiany[(w.war or 1)].moc, self.mn
	return k, k.hp * m * (mn.hp or 1) * (mn.klHp and mn.klHp[k.klasa] or 1), k.dmg * m * (mn.dmg or 1) * (mn.klDmg and mn.klDmg[k.klasa] or 1)
end
function B:startP()
	return max(self.start, self.rzedyP[min(self.rzad, self.ostatni)] - 50)
end
function B:wstawKota(w, p, bok, ponad)
	if (#self.koty >= self.limit and not ponad) or self.koniec then return nil end
	local k, hp, dmg = self:staty(w)
	local j = {
		id = self:nr(), kot = w.id, d = k, gw = w.gw or 0, war = w.war or 1, p = p or (self:startP() + self.los() * 5), b = bok or (self.los() * 18 - 9),
		lvl = 0, hp = hp, max = hp, dmg = dmg, cd = 0.1 + self.los() * 0.3, nr = 0, stan = S.bieg, ciosy = 0, ogl = 0, strach = 0, um = 1 + self.los(), pierwszy = true, cel = nil, kier = 1, ped = 0,
	}
	table.insert(self.koty, j)
	return j
end
-- darmowy oddział na start: kolejne koty z talii, tyle ile pół armii (albo dopełnienie do „ile”, gdy część już stoi)
function B:oddzial(ile: number?)
	local n = #self.talia
	if n == 0 then return end
	-- najwyżej dwa takie same: trzeciego dokłada już gracz i od razu ma MEGA
	for i = #self.koty + 1, min(ile or max(2, floor(self.limit / 2)), n * (self.naMega - 1)) do
		local rz = floor((i - 1) / 5)
		self:wstawKota(self.talia[(i - 1) % n + 1], self.start + 6 - rz * 3.6, ((i - 1) % 5 - 2) * 4.2 + self.los())
	end
end
-- sen: koty, które przeżyły poprzednie piętro, wchodzą na następne trochę podleczone; l = { { id, gw, war, lvl, f } }
function B:wracaja(l)
	for i, w in l do
		local rz = floor((i - 1) / 5)
		local j = self:wstawKota(w, self.start + 6 - rz * 3.6, ((i - 1) % 5 - 2) * 4.2 + self.los(), true)
		if j then
			local x = D.MEGA.x ^ w.lvl
			j.lvl, j.max, j.dmg = w.lvl, j.max * x, j.dmg * x
			j.hp = j.max * min(1, max(0.1, w.f + D.SEN.leczy))
		end
	end
end
-- kto zostaje na następne piętro
function B:ocalale()
	local l = {}
	for _, k in self.koty do
		if k.hp > 0 then table.insert(l, { id = k.kot, gw = k.gw, war = k.war, lvl = k.lvl, f = min(1, k.hp / k.max) }) end
	end
	table.sort(l, function(a, c) return a.lvl > c.lvl end)
	return l
end
-- ile takich samych kotów czeka na trzeciego
function B:doPary(id, lvl)
	local n = 0
	for _, k in self.koty do if k.kot == id and k.lvl == lvl and k.hp > 0 then n += 1 end end
	return n
end
-- trzy takie same koty → jeden MEGA, trzy MEGA → GIGA. Rośnie ten, który stoi najdalej; zwraca go
function B:lacz(id)
	local g
	for lvl = 0, #D.MEGA.skala - 1 do
		if self:doPary(id, lvl) < self.naMega then return g end
		local l = {}
		for _, k in self.koty do if k.kot == id and k.lvl == lvl and k.hp > 0 then table.insert(l, k) end end
		table.sort(l, function(a, c) return a.p > c.p end)
		local idy = {}
		g = l[1]
		for i = 2, self.naMega do
			table.insert(idy, l[i].id)
			table.remove(self.koty, table.find(self.koty, l[i]))
		end
		g.lvl = lvl + 1
		g.max *= D.MEGA.x
		g.hp, g.dmg = g.max, g.dmg * D.MEGA.x
		g.ogl, g.strach, g.niesie, g.kropkaT, g.banka, g.um = 0, 0, nil, nil, nil, 0.4
		self.mega += 1
		self.najLvl = max(self.najLvl, g.lvl)
		self:statyst(id).mega = max(self:statyst(id).mega, g.lvl)
		self.szal = min(100, self.szal + 6)
		self:seriaPlus(5)
		self:zdarz("mega", g.id, g.lvl, idy)
	end
	return g
end
-- żywa wieża w obecnym rzędzie, która boi się tej klasy (najbliżej kota gracza)
function B:boiSie(klasa, uid)
	local h = uid and self.bohaterowie[uid]
	local naj, o = nil, math.huge
	for _, x in self.budynki do
		if x.hp > 0 and x.rzad == self.rzad and x.slaby == klasa then
			local q = if x == self.cel then -1 elseif h and h.jest then self:doBudynku(h, x) else abs(x.b)
			if q < o then naj, o = x, q end
		end
	end
	return naj
end
-- trafiona karta: kot wskakuje prosto na wieżę
function B:perfekt(j, x)
	local P = D.PERFEKT
	self.perfekty += 1
	self:seriaPlus(3)
	self.szal = min(100, self.szal + 2)
	self:zdarz("perfekt", j.id, x.id, P.czas)
	if not j.lotT then
		j.stan, j.lotT, j.lotCel = S.lot, P.czas, { p = x.p - x.r - 3, b = min(T.bok, max(-T.bok, x.b + self.los() * 8 - 4)) }
	end
	self:pocisk(P.czas, function()
		if j.hp <= 0 then return end
		if j.lotCel and j.p < j.lotCel.p then j.p, j.b = j.lotCel.p, j.lotCel.b end
		if x.hp > 0 then
			self:bije(j, x, j.dmg / j.d.tempo * P.sekund, true)
			if x.hp > 0 then x.ogl = max(x.ogl, if x.jak == "krol" then 0.15 else 0.4) end
		end
		self:blisko(self.wrogowie, j.p, j.b, 9, function(w) w.ogl = 0.6; self:bije(j, w, j.dmg * 2) end)
	end)
end
function B:statyst(id)
	local s = self.st[id]
	if not s then s = { dmg = 0, slabe = 0, leczy = 0, boost = 0, bierze = 0, mega = 0, ile = 0 }; self.st[id] = s end
	return s
end
function B:wyslij(nr, uid)
	local w = self.talia[nr]
	if not w or self.koniec then return false, "brak" end
	local koszt = D.koty[w.id].koszt
	if self.energia < koszt then return false, "energia" end
	local j
	-- pełna armia rzuca kotem, chyba że to trzeci taki sam: wtedy wchodzi i od razu się łączy
	if #self.koty >= self.limit and self:doPary(w.id, 0) < self.naMega - 1 then
		if not self:rzucKota(w, uid) then return false, "pelno" end
		self.rzucone += 1
	else
		j = self:wstawKota(w, nil, nil, true)
		if not j then return false, "pelno" end
		self:statyst(w.id).ile += 1
		local x = self:boiSie(j.d.klasa, uid)
		j = self:lacz(w.id) or j
		if x and j.d.rola ~= "bomber" then self:perfekt(j, x) end
	end
	self.energia -= koszt
	self.wyslane += 1
	return true, j
end
function B:szalStart()
	if self.szal < 100 or self.szalT > 0 or self.koniec then return false end
	self.szal, self.szalT = 0, 6
	self.szalow += 1
	for _, k in self.koty do
		k.ogl, k.strach = 0, 0
		if k.banka then self:pekaBanka(k) end
	end
	self:zdarz("szal")
	return true
end

------------------------------------------------------------------ seria: im dłużej coś ciągle pęka, tym więcej rybek
function B:seriaPlus(n: number)
	self.seria = (if self.seriaT > 0 then self.seria else 0) + n
	self.seriaT = D.SERIA.czas
	if self.seria > self.seriaMaks then self.seriaMaks = self.seria end
end
-- rozbija graty w kole; zwraca, ile pękło
function B:zbij(p: number, bok: number, r: number): number
	local n = 0
	for i, g in self.graty do
		if not g.padl then
			local x, y = g.p - p, g.b - bok
			if x * x + y * y < r * r then
				g.padl = true
				n += 1
				self.gratow -= 1
				self.rozbite += 1
				self.rybki += self.sk.rybki * 0.1 / #self.graty
				self.szal = min(100, self.szal + 0.7)
				self:seriaPlus(1)
				if not self.pekly then self.pekly = {} end
				table.insert(self.pekly, i)
			end
		end
	end
	if n > 0 and self.gratow == 0 then
		self.rybki += self.sk.rybki * 0.15
		self:zdarz("chaos")
	end
	return n
end

------------------------------------------------------------------ obrażenia
-- slab = trafił kot klasy, której wieża się boi; klasa = kto bije (tarczę rozbija SMASHER)
function B:rani(x, ile, kryt, slab, klasa)
	if x.hp <= 0 or self.koniec then return 0 end
	local t = self.traf[x.id]
	if not t then t = { 0, 0 }; self.traf[x.id] = t end
	if kryt then t[2] = bit32.bor(t[2], 1) end
	if slab then t[2] = bit32.bor(t[2], 2) end
	if x.jak == "krol" and x.faza == "kaszel" then ile *= 2 end
	if x.tarcza and x.tarcza > 0 then
		local q = min(x.tarcza, ile * (if klasa == "bomba" then 3 elseif slab then 1.5 else 0.7))
		x.tarcza -= q
		t[1] += q
		t[2] = bit32.bor(t[2], 4)
		if x.tarcza <= 0 then x.tarcza = 0; x.ogl = max(x.ogl, 2.5); self:seriaPlus(5); self:zdarz("tarcza", x.id) end
		return q
	end
	ile = min(ile, x.hp)
	x.hp -= ile
	t[1] += ile
	if x.bud then
		self.zadane += ile
		self.rybki += self.sk.rybki * 0.5 * ile / self.razemHp
		self.szal = min(100, self.szal + 190 * ile / self.razemHp)
	end
	if x.hp <= 0 then
		if x.bud then self:padl(x) else
			self.rybki += self.sk.rybki * 0.012
			self.szal = min(100, self.szal + 2)
			self:seriaPlus(1)
			self:zdarz("potwor", x.id)
		end
	end
	return ile
end
function B:padl(x)
	self:zdarz("runelo", x.id)
	self.zbite += 1
	self:seriaPlus(5)
	self:zbij(x.p, x.b, 17)
	self.energia = min(D.ENERGIA.max, self.energia + D.ENERGIA.zaWieze)
	if self.cel == x then self.cel = nil end
	local zywe = false
	for _, y in self.budynki do
		if y.rzad == self.rzad and y.hp > 0 then zywe = true end
		if x.jak == "blizniak" and y ~= x and y.jak == "blizniak" and y.hp > 0 then
			y.co *= 0.55
			y.faza = "zly"
			self:zdarz("zly", y.id)
		end
	end
	if x.cecha == "wybuch" then -- wybucha razem z kawałkiem klatki
		self:zdarz("wielkiBum", x.id, x.p, x.b)
		self:blisko(self.koty, x.p, x.b, 14, function(k) self:raniKota(k, x.sila * 1.5, "kurz") end)
		for _, y in self.budynki do if y.jak == "baza" and y.hp > 0 then self:rani(y, y.max * 0.45, true) end end
		if self.koniec then return end
	end
	while not zywe and self.rzad <= self.ostatni do
		self.rzad += 1
		self:zdarz("rzad", self.rzad)
		for _, y in self.budynki do if y.rzad == self.rzad and y.hp > 0 then zywe = true end end
	end
	if self.rzad > self.ostatni then
		self.koniec = "wygrana"
		self.rybki = (self.rybki + self.sk.rybki * 0.32) * (1 + B.premiaSerii(self.seriaMaks)) * (1 + (self.paraRybki or 0))
		self:zdarz("koniec", true)
	end
end
-- każdy cios kota: wzmacniacz obok, para, słabość wieży; tu też liczy się raport po walce
function B:bije(k, x, ile, kryt)
	if x.hp <= 0 or self.koniec then return 0 end
	local m, slab, kl = k.paraM or 1, false, k.d.klasa
	local boost = k.aura and k.aura > self.t
	if k.faraon and k.faraon > self.t then m *= 2 end
	if boost then m *= 1 + D.AURA.moc + (self.mn.aura or 0) end
	if x.bud then
		if x.slaby == kl then m *= D.SLABOSC.x + (self.mn.slabosc or 0); slab = true end
	elseif kl == "walka" then m *= 2 end
	local ile2 = self:rani(x, ile * m, kryt, slab, kl)
	local s = self:statyst(k.kot)
	s.dmg += ile2
	self.kotyDmg += ile2
	if slab then s.slabe += ile2; self.slabeDmg += ile2 end
	if boost and k.auraOd then self:statyst(k.auraOd).boost += ile2 * D.AURA.moc / (1 + D.AURA.moc) end
	if x.cecha == "medyk" and (kryt or slab) then x.bezNaprawy = 2.5 end
	return ile2
end
function B:lecz(k, o, ile)
	local q = min(o.max - o.hp, ile * (self.mn.lecz or 1))
	if q <= 0 then return 0 end
	o.hp += q
	self:statyst(k.kot).leczy += q
	return q
end
function B:oslona(k)
	for _, u in self.koty do
		if u.kot == "umbrella" and u.hp > 0 and abs(u.p - k.p) < 13 and abs(u.b - k.b) < 13 then return true end
	end
	return false
end
-- bańka: kot wisi w niej i nic nie robi, ale nic też go nie rani; pęka po czasie, od strzału albo od ciosu gracza
function B:wBanke(k, czas)
	if k.banka or k.lotT or k.hp <= 0 or self.szalT > 0 or k.kot == "snorkel" then return end
	k.banka = czas
	self:zdarz("banka", k.id, czas)
end
function B:pekaBanka(k, gracz)
	k.banka, k.stan = nil, S.bieg
	self:zdarz("pekla", k.id, gracz)
	if gracz then
		self:seriaPlus(2)
		self.rybki += self.sk.rybki * 0.008
		self.szal = min(100, self.szal + 1.5)
		self:blisko(self.wrogowie, k.p, k.b, 8, function(w) w.ogl = 1; self:rani(w, k.dmg * 3) end)
	end
end
-- rodzaj: "woda", "tost", "ogorek", "para", "kurz", "rolka", "pasta" (z daleka) albo "lapa" (z bliska)
local MOKRE = { woda = true, para = true, pasta = true }
function B:raniKota(k, ile, rodzaj, od)
	if k.hp <= 0 then return end
	if k.banka then self:pekaBanka(k); return end
	if k.tarcza and k.tarcza > 0 then
		local q = min(k.tarcza, ile)
		k.tarcza -= q
		ile -= q
		if ile <= 0 then return end
	end
	if rodzaj ~= "lapa" then
		if (k.kot == "ghost" and self.los() < 0.5) or (k.kot == "donut" and self.los() < 0.4) then self:zdarz("unik", k.id); return end
		if k.kot == "snorkel" and MOKRE[rodzaj] then return end
		if k.kot == "box" then ile *= 0.6 end
		if k.kot == "cone" and od and od.hp > 0 then self:bije(k, od, ile * 0.3 + k.dmg * 0.4) end
		if (rodzaj == "woda" or rodzaj == "para") and self:oslona(k) then ile *= 0.35 end
	elseif k.kot == "cactus" and od then
		self:bije(k, od, k.dmg * 1.5)
	end
	self:statyst(k.kot).bierze += min(ile, k.hp)
	k.hp -= ile
	if k.hp <= 0 then
		-- taco: raz na bitwę wstaje jak gdyby nigdy nic
		if k.kot == "taco" and not k.wrocil then
			k.wrocil, k.hp, k.p = true, k.max * 0.6, max(self.start, k.p - 6)
			self:zdarz("taco", k.id)
			return
		end
		for _, a in self.koty do
			if a.kot == "angel" and a.hp > 0 and (a.zycia or 3) > 0 and k ~= a then
				a.zycia = (a.zycia or 3) - 1
				k.hp = k.max * 0.5
				self:zdarz("aniol", a.id, k.id)
				return
			end
		end
		if self.mn.wstaje and not k.drugi and self.los() < self.mn.wstaje then
			k.drugi, k.hp = true, k.max * 0.5
			self:zdarz("wstaje", k.id)
			return
		end
		self.polegle += 1
		-- lekarz przywraca najsilniejszego z ostatnich poległych
		table.insert(self.padli, { id = k.kot, gw = k.gw, war = k.war, lvl = k.lvl, max = k.max })
		if #self.padli > 12 then table.remove(self.padli, 1) end
	end
end
function B:pchnij(k, dp, db)
	if self.szalT > 0 or k.kot == "snorkel" then return end
	local w = if k.d.ciezki then 0.25 else 1
	k.p = max(0, k.p + dp * w)
	k.b = min(T.bok, max(-T.bok, k.b + (db or 0) * w))
end
function B:pocisk(po, fn)
	table.insert(self.pociski, { t = po, fn = fn })
end
function B:blisko(lista, p, bok, r, fn)
	local r2 = r * r
	for _, k in lista do
		if k.hp > 0 then
			local x, y = k.p - p, k.b - bok
			if x * x + y * y <= r2 then fn(k, sqrt(x * x + y * y)) end
		end
	end
end

------------------------------------------------------------------ bohater gracza (pozycję podaje serwer)
function B:bohater(uid, p, bok)
	local h = self.bohaterowie[uid]
	if not h then
		h = { uid = uid, hp = 0, max = 1, ko = 0, cd = 0, dmg = 0, tempo = 0.4, jest = false, p = 0, b = 0, licz = 0 }
		self.bohaterowie[uid] = h
	end
	if p then h.p, h.b, h.jest = p, bok, true end
	return h
end
function B:raniBohatera(h, ile)
	if h.ko > 0 or h.hp <= 0 then return end
	h.hp -= ile
	h.bol = self.t
	if h.hp <= 0 then
		h.hp, h.ko = 0, D.BOHATER.ko
		self:zdarz("ko", h.uid)
	end
end
-- przedmiot w łapie: co któryś celny cios robi coś po swojemu (b, bohater, trafiony cel, obrażenia)
local function wDol(y, ile: number) y.ogl = max(y.ogl, if y.jak == "krol" then ile * 0.35 else ile) end
local RZECZ = {
	spoon = { 4, function(b, _, x, ile) b:rani(x, ile * 2, true); return x.p, x.b end },
	-- kapeć odbija się do następnego celu
	slipper = { 2, function(b, h, x, ile)
		local naj, o = nil, 36
		for _, y in b.budynki do
			if y ~= x and y.hp > 0 and y.rzad <= b.rzad then local q = b:doBudynku(h, y); if q < o then naj, o = y, q end end
		end
		for _, w in b.wrogowie do
			if w ~= x and w.hp > 0 then local q = sqrt((w.p - h.p) ^ 2 + (w.b - h.b) ^ 2); if q < o then naj, o = w, q end end
		end
		if not naj then return nil end
		b:rani(naj, ile * 0.8)
		return naj.p, naj.b
	end },
	duck = { 5, function(b, h)
		local n = 0
		for _, y in b.budynki do if y.hp > 0 and y.rzad <= b.rzad + 1 and b:doBudynku(h, y) < 32 then wDol(y, 1.2); n += 1 end end
		return if n > 0 then h.p else nil, h.b
	end },
	fish = { 3, function(b, h, x)
		wDol(x, 1)
		b:blisko(b.wrogowie, h.p, h.b, 14, function(w) w.ogl = 1; w.p = min(T.baza, w.p + 5) end)
		return x.p, x.b
	end },
	laser = { 6, function(b, h, _, ile)
		for _, y in b.budynki do if y.hp > 0 and y.rzad <= b.rzad and y.p > h.p - 4 and abs(y.b - h.b) < 11 then b:rani(y, ile * 2) end end
		for _, w in b.wrogowie do if w.hp > 0 and w.p > h.p - 4 and abs(w.b - h.b) < 6 then b:rani(w, ile * 2) end end
		return h.p + 60, h.b
	end },
	opener = { 12, function(b, h)
		if #b.talia == 0 then return nil end
		local k = b:wstawKota(b.talia[floor(b.los() * #b.talia) + 1], max(0, h.p - 3), h.b + 3)
		if not k then return nil end
		return k.p, k.b
	end },
	dot = { 8, function(b, h)
		for _, y in b.budynki do if y.hp > 0 and y.rzad <= b.rzad + 1 then wDol(y, 2.5) end end
		return h.p + 14, h.b
	end },
}
-- cios bohatera: wszystko, co stoi blisko; zwraca liczbę trafionych
function B:cios(uid, mnoznik)
	local h = self.bohaterowie[uid]
	if not h or h.ko > 0 or self.koniec then return 0 end
	local ile, n, naj, najO = h.dmg * (mnoznik or 1), 0, nil, math.huge
	local ostW
	for _, k in self.koty do
		if k.banka and (k.p - h.p) ^ 2 + (k.b - h.b) ^ 2 < 150 then self:pekaBanka(k, true); n += 1 end
	end
	for _, w in self.wrogowie do
		if w.hp > 0 and (w.p - h.p) ^ 2 + (w.b - h.b) ^ 2 < (D.BOHATER.zasieg + w.r) ^ 2 then
			self:rani(w, ile)
			w.p = min(T.baza, w.p + 2.2)
			ostW = w
			n += 1
		end
	end
	for _, x in self.budynki do
		if x.hp > 0 and x.rzad <= self.rzad then
			local o = self:doBudynku(h, x)
			if o < D.BOHATER.zasieg and o < najO then naj, najO = x, o end
		end
	end
	if naj then
		local kryt = self.los() < 0.12
		self:rani(naj, ile * (if kryt then 2.5 else 1), kryt)
		self.cel, self.celT = naj, 5
		n += 1
	end
	if n > 0 then self:seriaPlus(1) end
	local rz, cel = h.rzecz and RZECZ[h.rzecz], naj or ostW
	if rz and cel and not self.koniec then
		h.licz += 1
		if h.licz % (D.probaRzeczy or rz[1]) == 0 then
			local p, bok = rz[2](self, h, cel, ile)
			if p then self:zdarz("rzecz", uid, h.rzecz, p, bok) end
		end
	end
	n += self:zbij(h.p, h.b, 7.5)
	local z = self.zloty
	if z and not z.padl and (z.p - h.p) ^ 2 + (z.b - h.b) ^ 2 < 100 then
		z.padl = true
		z.rybki = self.sk.rybki * D.ZLOTY.ile
		self.rybki += z.rybki
		self:seriaPlus(5)
		self:zdarz("jackpot", z.rybki)
		n += 1
	end
	return n
end
-- pełna armia: kot z karty leci jak kula w wieżę, którą gracz właśnie bije (albo w najbliższą)
function B:rzucKota(w, uid)
	local h = uid and self.bohaterowie[uid]
	local d, _, dmg = self:staty(w)
	local x = self:boiSie(d.klasa, uid) or self:celBudynek(if h and h.jest then h else { p = self:startP(), b = 0 })
	if not x then return false end
	if x.slaby == d.klasa then self.perfekty += 1 end
	local k = { kot = w.id, d = d } -- rzucony kot też ma klasę: właściwy bije wieżę podwójnie
	local R = D.RZUT
	self:zdarz("armata", w.id, w.war or 1, x.id, R.czas, uid, d.koszt)
	self:pocisk(R.czas, function()
		if x.hp > 0 then
			self:bije(k, x, dmg / d.tempo * (if d.rola == "bomber" then R.bomba else R.sekund), true)
			if x.hp > 0 then wDol(x, 0.5) end
		end
		if self.koniec then return end
		self:blisko(self.wrogowie, x.p, x.b, R.r, function(o) o.ogl = 0.8; self:bije(k, o, dmg * 2) end)
		self:zbij(x.p, x.b, R.r)
		self:seriaPlus(3)
	end)
	return true
end
function B:doBudynku(k, x)
	if x.jak == "baza" or x.jak == "krol" then
		local bok = max(0, abs(k.b - x.b) - (if x.jak == "baza" then 13 else 8))
		return max(0, sqrt((k.p - x.p) ^ 2 + bok * bok) - x.r)
	end
	return max(0, sqrt((k.p - x.p) ^ 2 + (k.b - x.b) ^ 2) - x.r)
end

------------------------------------------------------------------ umiejętności kotów co jakiś czas
local MOCE = {}
-- leczący: najbardziej ranny kot w pobliżu dostaje część swojego życia (MEGA leczy więcej)
local function opatrz(b, k, r, czesc, moc)
	local naj, u = nil, 0.98
	b:blisko(b.koty, k.p, k.b, r, function(o) if o.hp / o.max < u then naj, u = o, o.hp / o.max end end)
	if naj then
		b:lecz(k, naj, naj.max * czesc * (1 + 0.5 * k.lvl) + k.dmg * moc)
		naj.strach, naj.ogl = 0, 0
		b:zdarz("leczy", k.id, naj.id)
		return 2
	end
	return 0.5
end
MOCE.chef = function(b, k) return opatrz(b, k, 24, 0.16, 7) end
MOCE.nurse = function(b, k) return opatrz(b, k, 28, 0.2, 4) end
-- para ze spa: leczy wszystkich dookoła i zdejmuje strach, sen i bańki
MOCE.spa = function(b, k)
	local n = 0
	b:blisko(b.koty, k.p, k.b, 18 + 4 * k.lvl, function(o)
		if o.hp < o.max or o.strach > 0 or o.ogl > 0 or o.banka then
			b:lecz(k, o, o.max * 0.09 * (1 + 0.5 * k.lvl) + k.dmg * 1.5)
			o.strach, o.ogl = 0, 0
			if o.banka then b:pekaBanka(o) end
			n += 1
		end
	end)
	if n > 0 then b:zdarz("spa", k.id); return 2.2 end
	return 0.5
end
MOCE.banana = function(b, k)
	local n = 0
	b:blisko(b.wrogowie, k.p, k.b, 11, function(w) w.ogl = 2.2; b:bije(k, w, k.dmg * 1.5); n += 1 end)
	if n > 0 then b:zdarz("banan", k.id, k.p, k.b); return 5 end
	return 0.5
end
MOCE.astro = function(b, k)
	local x = b:celBudynek(k)
	if x and b:doBudynku(k, x) < 34 then
		k.stan, k.lotT, k.lotCel = S.lot, 0.9, { p = x.p - x.r - 3, b = x.b + b.los() * 6 - 3 }
		b:zdarz("skok", k.id, k.lotCel.p, k.lotCel.b, 0.9)
		b:pocisk(0.9, function()
			if k.hp <= 0 then return end
			k.p, k.b = k.lotCel.p, k.lotCel.b
			b:zdarz("tupniecie", k.id, k.p, k.b)
			for _, y in b.budynki do if y.hp > 0 and y.rzad <= b.rzad and b:doBudynku(k, y) < 9 then b:bije(k, y, k.dmg * 4, true); y.ogl = max(y.ogl, if y.jak == "krol" then 0.35 else 1) end end
			b:blisko(b.wrogowie, k.p, k.b, 12, function(w) b:bije(k, w, k.dmg * 3); w.ogl = 1 end)
		end)
		return 5
	end
	return 0.6
end
MOCE.volcano = function(b, k)
	local n = 0
	for _, y in b.budynki do if y.hp > 0 and y.rzad <= b.rzad and b:doBudynku(k, y) < 22 then n += 1 end end
	if n == 0 then return 0.6 end
	b:zdarz("erupcja", k.id, k.p, k.b)
	b:pocisk(0.7, function()
		for _, y in b.budynki do if y.hp > 0 and y.rzad <= b.rzad and b:doBudynku(k, y) < 24 then b:bije(k, y, k.dmg * 6, true) end end
		b:blisko(b.wrogowie, k.p, k.b, 26, function(w) b:bije(k, w, k.dmg * 6) end)
	end)
	return 6
end
MOCE.galaxy = function(b, k)
	if #b.koty < 2 then return 1 end
	b.stop = max(b.stop, 3)
	b:zdarz("stop", k.id, 3)
	return 11
end
MOCE.blackhole = function(b, k)
	local x = b:celBudynek(k)
	if not x or b:doBudynku(k, x) > 30 then return 0.6 end
	b:zdarz("dziura", k.id, x.p, x.b)
	b:pocisk(1, function()
		b:rani(x, x.max * (if x.jak == "krol" then 0.05 elseif x.mini then 0.1 else 0.22), true)
		b:bije(k, x, k.dmg * 3, true)
		b:blisko(b.wrogowie, x.p, x.b, 40, function(w) b:bije(k, w, w.max) end)
	end)
	return 8
end
MOCE.angel = function(b, k)
	local n = 0
	b:blisko(b.koty, k.p, k.b, 30, function(o) if o.hp < o.max then b:lecz(k, o, o.max * 0.08 * (1 + 0.5 * k.lvl) + k.dmg); n += 1 end end)
	if n > 0 then b:zdarz("swiatlo", k.id); return 2 end
	return 0.6
end
MOCE.dragon = function(b, k)
	local n = 0
	for _, y in b.budynki do if y.hp > 0 and y.rzad <= b.rzad and b:doBudynku(k, y) < 20 then b:bije(k, y, k.dmg * 2.2); n += 1 end end
	b:blisko(b.wrogowie, k.p + 9, k.b, 14, function(w) b:bije(k, w, k.dmg * 2.2); n += 1 end)
	if n > 0 then b:zdarz("ogien", k.id); return 3 end
	return 0.4
end

-- syrena: najbliższa wieża zasypia; bossów usypia tylko na chwilę
MOCE.mermaid = function(b, k)
	local x = b:celBudynek(k)
	if not x or b:doBudynku(k, x) > 30 or x.jak == "baza" or x.faza == "ssie" or x.faza == "wdech" then return 0.5 end
	local czas = if x.jak == "krol" then 1 elseif x.jak == "blizniak" then 1.8 else 3
	x.sen = max(x.sen or 0, czas)
	b:zdarz("spiew", k.id, x.id, czas)
	return 5
end
-- rekin: połyka najbliższego potwora w całości i trochę się leczy
MOCE.shark = function(b, k)
	local naj, o = nil, 15
	for _, w in b.wrogowie do
		if w.hp > 0 then
			local q = sqrt((w.p - k.p) ^ 2 + (w.b - k.b) ^ 2)
			if q < o then naj, o = w, q end
		end
	end
	if not naj then return 0.3 end
	b:zdarz("chaps", k.id, naj.id)
	b:bije(k, naj, naj.hp)
	b:lecz(k, k, k.max * 0.12)
	return 2.2
end
-- tryton: fala idzie przez tor w stronę bazy, bije wieże po kolei i zmiata potwory oraz pastę
MOCE.triton = function(b, k)
	local x = b:celBudynek(k)
	if not x or b:doBudynku(k, x) > 46 then return 0.6 end
	local p0, czas = k.p + 5, 1.3
	b:zdarz("fala", k.id, p0, czas)
	local byly = {}
	for i = 1, 13 do
		b:pocisk(0.35 + i * 0.1, function()
			local front = p0 + i * 6
			for _, y in b.budynki do
				if y.hp > 0 and y.rzad <= b.rzad + 1 and not byly[y] and y.p - y.r < front then byly[y] = true; b:bije(k, y, k.dmg * 4.5, true) end
			end
			for _, w in b.wrogowie do
				if w.hp > 0 and not byly[w] and w.p > p0 - 4 and w.p < front + 3 then byly[w] = true; w.p = min(T.baza, w.p + 14); w.ogl = 1.2; b:bije(k, w, k.dmg * 4) end
			end
			for j = #b.kaluze, 1, -1 do if b.kaluze[j].p < front then b.kaluze[j].t = 0 end end
		end)
	end
	return 7
end
-- tort: przyjęcie dla wszystkich dookoła
MOCE.cake = function(b, k)
	local n = 0
	b:blisko(b.koty, k.p, k.b, 30, function(o)
		o.impreza = 4
		o.strach, o.ogl = 0, 0
		b:lecz(k, o, o.max * 0.1)
		if o.banka then b:pekaBanka(o) end
		n += 1
	end)
	if n < 2 then k.impreza = 0; return 1 end
	b:zdarz("impreza", k.id, k.p, k.b)
	return 6.5
end

-- żaba: skacze prosto na potwora albo na wieżę
MOCE.frog = function(b, k)
	local naj, o = nil, 26
	for _, w in b.wrogowie do
		if w.hp > 0 then local q = sqrt((w.p - k.p) ^ 2 + (w.b - k.b) ^ 2); if q < o then naj, o = w, q end end
	end
	local p, bok
	if naj then p, bok = naj.p, naj.b else
		local x = b:celBudynek(k)
		if not x or b:doBudynku(k, x) > 34 then return 0.4 end
		p, bok = x.p - x.r - 2, min(T.bok, max(-T.bok, x.b + b.los() * 6 - 3))
	end
	k.stan, k.lotT, k.lotCel = S.lot, 0.55, { p = p, b = bok }
	b:zdarz("skok", k.id, p, bok, 0.55)
	b:pocisk(0.55, function()
		if k.hp <= 0 then return end
		b:zdarz("zaba", k.id, p, bok)
		for _, y in b.budynki do if y.hp > 0 and y.rzad <= b.rzad and b:doBudynku(k, y) < 6 then b:bije(k, y, k.dmg * 3.2, true); y.ogl = max(y.ogl, if y.jak == "krol" then 0.15 else 0.5) end end
		b:blisko(b.wrogowie, p, bok, 9, function(w) w.ogl = 0.9; b:bije(k, w, k.dmg * 2.6) end)
	end)
	return 3.2
end
-- grzyb: zarodniki leczą koty i usypiają potwory
MOCE.mush = function(b, k)
	local n, r = 0, 17 + 4 * k.lvl
	b:blisko(b.koty, k.p, k.b, r, function(o)
		if o.hp < o.max or o.strach > 0 then
			b:lecz(k, o, o.max * 0.08 * (1 + 0.5 * k.lvl) + k.dmg * 1.4)
			o.strach = 0
			n += 1
		end
	end)
	b:blisko(b.wrogowie, k.p + 4, k.b, r + 3, function(w) w.ogl = max(w.ogl, 1.8); n += 1 end)
	if n > 0 then b:zdarz("zarodniki", k.id); return 2.7 end
	return 0.5
end
-- jednorożec: tęcza przelatuje przez cały tor i bije wieże po kolei
MOCE.unicorn = function(b, k)
	local x = b:celBudynek(k)
	if not x or b:doBudynku(k, x) > 50 then return 0.6 end
	local p0, byly = k.p + 4, {}
	b:zdarz("tecza", k.id, p0, 0.9)
	for i = 1, 11 do
		b:pocisk(0.3 + i * 0.08, function()
			local front = p0 + i * 8
			for _, y in b.budynki do
				if y.hp > 0 and y.rzad <= b.rzad + 1 and not byly[y] and y.p - y.r < front then byly[y] = true; b:bije(k, y, k.dmg * 7, true); y.ogl = max(y.ogl, if y.jak == "krol" then 0.35 else 1) end
			end
			for _, w in b.wrogowie do
				if w.hp > 0 and not byly[w] and w.p > p0 - 6 and w.p < front + 3 then byly[w] = true; w.p = min(T.baza, w.p + 12); w.ogl = 1; b:bije(k, w, k.dmg * 7) end
			end
		end)
	end
	return 7
end
-- mumia: owija najbliższą wieżę papierem i ta przestaje strzelać; bossa tylko na chwilę
MOCE.mummy = function(b, k)
	local naj, o = nil, 17
	for _, y in b.budynki do
		if y.hp > 0 and y.rzad <= b.rzad and y.jak ~= "baza" and y.faza ~= "ssie" and y.faza ~= "wdech" and (y.bandaz or 0) <= 0 then
			local q = b:doBudynku(k, y)
			if q < o then naj, o = y, q end
		end
	end
	if not naj then return 0.4 end
	local czas = if naj.jak == "krol" then 1 elseif naj.jak == "blizniak" then 1.8 else 2.8
	naj.bandaz = czas
	b:zdarz("bandaz", k.id, naj.id, czas)
	b:bije(k, naj, k.dmg * 2)
	return 5
end
-- lekarz: co kilka sekund stawia na łapy najsilniejszego poległego, a poza tym opatruje rannych
MOCE.doctor = function(b, k)
	if #b.padli > 0 and (k.ratuje or 0) <= b.t and #b.koty < b.limit + 4 then
		local nr = 1
		for i, q in b.padli do if q.max > b.padli[nr].max then nr = i end end
		local q = table.remove(b.padli, nr)
		local j = b:wstawKota(q, max(b.start, k.p - 3), min(T.bok, max(-T.bok, k.b + b.los() * 8 - 4)), true)
		if j then
			local x = D.MEGA.x ^ q.lvl
			j.lvl, j.max, j.dmg = q.lvl, j.max * x, j.dmg * x
			j.hp = j.max * min(1, 0.55 + 0.15 * k.lvl)
			k.ratuje = b.t + 8 / (1 + 0.4 * k.lvl)
			b:statyst(k.kot).leczy += j.hp
			b:zdarz("reanim", k.id, j.id)
			return 1.5
		end
	end
	return opatrz(b, k, 24, 0.14, 4)
end
-- faraon: słońce nad armią przypomina, że wszyscy obok biją dwa razy
MOCE.pharaoh = function(b, k)
	local n = 0
	b:blisko(b.koty, k.p, k.b, D.AURA.r + 8, function(o) if o ~= k then n += 1 end end)
	if n == 0 then return 1 end
	b:zdarz("faraon", k.id)
	return 5
end

function B:celBudynek(k)
	local c = self.cel
	if c and c.hp > 0 and c.rzad <= self.rzad then return c end
	local naj, o = nil, math.huge
	for _, x in self.budynki do
		if x.hp > 0 and x.rzad <= self.rzad then
			local q = self:doBudynku(k, x)
			if k.d and x.slaby == k.d.klasa then q -= 14 end
			if q < o then naj, o = x, q end
		end
	end
	return naj, o
end

------------------------------------------------------------------ krok: koty
function B:krokKota(k, dt, szybciej)
	local d = k.d
	if k.lotT then
		local c = k.lotCel
		if c and k.lotT > 0 then
			local u = min(1, dt / k.lotT)
			k.p += (c.p - k.p) * u
			k.b += (c.b - k.b) * u
		end
		k.lotT -= dt
		if k.lotT <= 0 then k.lotT = nil; k.stan = S.bieg end
		return
	end
	if k.banka then
		k.banka -= dt
		k.stan = S.ogluszony
		if k.banka <= 0 then self:pekaBanka(k) end
		return
	end
	if k.niesie then -- fala Króla Sedesa niesie kota w stronę startu
		k.niesie -= dt
		k.stan = S.ogluszony
		k.p = max(0, k.p - (if d.ciezki then 9 else 36) * dt)
		if k.niesie <= 0 then k.niesie = nil end
		return
	end
	if k.ogl > 0 then k.ogl -= dt; k.stan = S.ogluszony; return end
	if k.strach > 0 then
		k.strach -= dt
		k.stan = S.strach
		k.p = max(0, k.p - d.pred * 0.9 * dt)
		return
	end
	if k.impreza and k.impreza > 0 then k.impreza -= dt; szybciej *= 1.5 end
	local pred = d.pred * szybciej * (if self.szalT > 0 then 1.7 else 1)
	if self.kaluze[1] and not d.lata and self.szalT <= 0 and k.kot ~= "snorkel" then
		for _, q in self.kaluze do
			if (q.p - k.p) ^ 2 + (q.b - k.b) ^ 2 < q.r * q.r then pred *= if d.ciezki then 0.55 else 0.2; break end
		end
	end
	if k.kropkaT and k.kropkaT > 0 and self.kropka then
		k.kropkaT -= dt
		k.stan = S.kropka
		local x, y = self.kropka.p - k.p, self.kropka.b - k.b
		local o = sqrt(x * x + y * y)
		if o > 1.5 then k.p += x / o * pred * dt; k.b += y / o * pred * dt end
		return
	end
	-- umiejętność
	local moc = MOCE[k.kot]
	if moc then
		k.um -= dt * (if self.szalT > 0 then 2 else 1)
		if k.um <= 0 then k.um = moc(self, k) end
		if k.lotT then return end
	end
	-- cel: potwór tuż obok (nie dla latających i długich), inaczej budynek
	local cel, odl = nil, math.huge
	if not d.lata and k.kot ~= "long" then
		local zas = if d.zasieg > 12 then d.zasieg else 10
		for _, w in self.wrogowie do
			if w.hp > 0 then
				local o = sqrt((w.p - k.p) ^ 2 + (w.b - k.b) ^ 2) - w.r
				if o < zas and o < odl then cel, odl = w, o end
			end
		end
	end
	if not cel then
		cel = self:celBudynek(k)
		if cel then odl = self:doBudynku(k, cel) end
	end
	if not cel then k.stan = S.stoi; return end
	if odl <= d.zasieg then
		k.stan = S.cios
		k.cd -= dt * szybciej * (if self.szalT > 0 then 2 else 1) * (if k.disco and k.disco > self.t then 1.35 else 1) * self.paraTempo * (self.mn.tempo or 1)
		if k.cd <= 0 then
			k.cd += d.tempo
			if k.cd < 0 then k.cd = 0 end
			k.ciosy = (k.ciosy + 1) % 4
			local ile, kryt = k.dmg, false
			k.nr += 1
			-- krytyki: klasa CRIT z siebie, inni tylko przy królowej, w parze albo z premii snu
			local swoj = d.klasa == "kryt"
			local szansa = (if swoj then (if k.kot == "ninja" then 0.34 else D.KRYT.szansa) else 0) + (if k.krol and k.krol > self.t then 0.16 else 0) + self.paraKryt + (self.mn.kryt or 0)
			if k.kot == "alien" then szansa = if k.nr % 3 == 0 then 1 else 0 end
			if k.kot == "bucket" and k.pierwszy then ile *= 6; kryt = true
			elseif k.kot == "boxer" and k.nr % 4 == 0 then
				ile *= 6; kryt = true
				cel.ogl = max(cel.ogl, if cel.jak == "krol" then 0.3 else 1)
				self:zdarz("nokaut", k.id, cel.id)
			elseif szansa > 0 and self.los() < szansa then
				ile *= if swoj then D.KRYT.x else 3
				kryt = true
				if k.kot == "chili" and cel.bud then cel.ogien, cel.ogienK = 3, k elseif k.kot == "bee" and cel.bud then cel.jad, cel.jadK = 5, k end
			end
			k.pierwszy = false
			if d.rola == "shooter" or k.kot == "alien" or k.kot == "skeleton" then
				local lot = 0.18 + odl / 70
				if k.kot == "sunflower" then -- promień grzeje coraz mocniej, dopóki świeci w to samo
					k.grzeje = if k.grzany == cel then min(10, (k.grzeje or 0) + 1) else 0
					k.grzany = cel
					ile *= 1 + 0.15 * k.grzeje
					lot = 0.1
				elseif k.kot == "robot" then
					lot = 0.1
					local drugi = self:drugiCel(k, cel)
					if drugi then
						self:zdarz("rzut", k.id, drugi.id, lot, 1)
						self:pocisk(lot, function() self:bije(k, drugi, ile * (if drugi == cel then 0.6 else 1), kryt) end)
					end
				elseif k.kot == "skeleton" then -- kość wraca i bije jeszcze raz
					self:pocisk(lot + 0.3, function() self:bije(k, cel, ile * 0.6, kryt) end)
				end
				self:zdarz("rzut", k.id, cel.id, lot)
				self:pocisk(lot, function()
					self:bije(k, cel, ile, kryt)
					if k.kot == "wizard" or k.kot == "galaxy" then
						self:blisko(self.wrogowie, cel.p, cel.b, 10, function(w) if w ~= cel then self:bije(k, w, ile * 0.7) end end)
						for _, y in self.budynki do if y ~= cel and y.hp > 0 and y.rzad <= self.rzad and abs(y.p - cel.p) < 14 then self:bije(k, y, ile * 0.5) end end
					elseif k.kot == "splash" then -- strumień wody idzie dalej, przez cały tor
						for _, y in self.budynki do if y ~= cel and y.hp > 0 and y.p > k.p and abs(y.b - cel.b) < 9 and y.p - cel.p < 50 then self:bije(k, y, ile * 0.5) end end
						for _, w in self.wrogowie do if w ~= cel and w.hp > 0 and w.p > k.p and abs(w.b - cel.b) < 5 then self:bije(k, w, ile * 0.6) end end
					end
				end)
			elseif d.rola == "bomber" then
				self:zdarz("wybuch", k.id, k.p, k.b)
				self:bije(k, cel, ile * 6, true)
				for _, y in self.budynki do if y ~= cel and y.hp > 0 and y.rzad <= self.rzad and abs(y.p - cel.p) < 14 then self:bije(k, y, ile * 3) end end
				k.hp = 0
			else
				local zadal = self:bije(k, cel, ile, kryt)
				if k.kot == "vampire" and zadal > 0 then self:wysysa(k, zadal) end
				if cel.cecha == "kolce" and cel.hp > 0 then self:raniKota(k, cel.sila * 0.3, "lapa") end
				if k.kot == "towel" and not cel.bud and cel.hp > 0 then cel.p = min(T.baza, cel.p + 8); cel.ogl = max(cel.ogl, 0.5)
				elseif k.kot == "pizza" and cel.bud then cel.ser = 4
				elseif k.kot == "tuna" then self:placi(k) end
				if d.rola == "giant" then
					self:blisko(self.wrogowie, k.p, k.b, 9, function(w) if w ~= cel then self:bije(k, w, ile * 0.7) end end)
					for _, y in self.budynki do if y ~= cel and y.hp > 0 and y.rzad <= self.rzad and abs(y.p - cel.p) < 9 and self:doBudynku(k, y) < 14 then self:bije(k, y, ile * 0.4) end end
				end
			end
		end
	else
		k.stan = S.bieg
		local x, y = cel.p - k.p, cel.b - k.b
		if cel.jak == "baza" or cel.jak == "krol" then y *= 0.25 end
		local o = max(0.01, sqrt(x * x + y * y))
		k.p += x / o * pred * dt
		k.b += y / o * pred * dt
	end
	if d.id == "loaf" and k.stan == S.cios then k.hp = min(k.max, k.hp + k.max * 0.02 * dt) end
end
-- robot strzela w dwa cele naraz: drugi to inna wieża z tego rzędu albo potwór, a gdy ich nie ma, ten sam
function B:drugiCel(k, cel)
	local naj, o = nil, k.d.zasieg + 4
	for _, y in self.budynki do
		if y ~= cel and y.hp > 0 and y.rzad <= self.rzad then local q = self:doBudynku(k, y); if q < o then naj, o = y, q end end
	end
	for _, w in self.wrogowie do
		if w ~= cel and w.hp > 0 then local q = sqrt((w.p - k.p) ^ 2 + (w.b - k.b) ^ 2); if q < o then naj, o = w, q end end
	end
	return naj or cel
end
-- wampir: część zadanych obrażeń leczy najbardziej ranne koty obok
function B:wysysa(k, ile: number)
	local l = {}
	self:blisko(self.koty, k.p, k.b, 17 + 4 * k.lvl, function(o) if o.hp < o.max then table.insert(l, o) end end)
	table.sort(l, function(a, c) return a.hp / a.max < c.hp / c.max end)
	local n = 0
	for i = 1, min(4, #l) do n += self:lecz(k, l[i], ile * 0.35) end
	if n > 0 and (k.pije or 0) <= self.t then k.pije = self.t + 1; self:zdarz("wampir", k.id, l[1].id) end
end
-- złoty tuńczyk: każdy cios to rybki, razem najwyżej tyle, ile daje cała baza
function B:placi(k)
	local reszta = self.sk.rybki - (self.tunczyk or 0)
	if reszta <= 0 then return end
	local ile = min(reszta, self.sk.rybki * 0.03)
	self.tunczyk = (self.tunczyk or 0) + ile
	self.rybki += ile
	self:zdarz("placi", k.id, ile)
end
-- wzmacniacze: znak na kotach obok nich trwa chwilę dłużej niż krok, więc nie miga
function B:krokAury()
	local do_ = self.t + 0.35
	for _, u in self.koty do
		if u.d.klasa == "wzmacnia" and u.hp > 0 and not u.banka then
			local r = D.AURA.r + 4 * u.lvl + (if u.kot == "pharaoh" then 8 else 0)
			for _, k in self.koty do
				if k ~= u and k.hp > 0 and abs(u.p - k.p) < r and abs(u.b - k.b) < r then
					k.aura, k.auraOd = do_, u.kot
					if u.kot == "disco" then k.disco = do_ elseif u.kot == "queen" then k.krol = do_ elseif u.kot == "pharaoh" then k.faraon = do_ end
				end
			end
		elseif u.kot == "scarecrow" and u.hp > 0 and not u.banka then -- strach na wróble: potwory uciekają do bazy
			for _, w in self.wrogowie do
				if w.hp > 0 and abs(u.p - w.p) < 20 and abs(u.b - w.b) < 20 then
					if not w.ucieka or w.ucieka < self.t then self:zdarz("strachy", u.id, w.id) end
					w.ucieka = self.t + 0.6
				end
			end
		end
	end
end

------------------------------------------------------------------ pary: dwa koty naraz na torze
local PARY = {}
function PARY.lecz(b, a, c, e)
	for _, k in b.koty do if k.hp > 0 then b:lecz(a, k, k.max * e.x * (b.mn.para or 1)) end end
end
function PARY.tarcza(b, a, c, e)
	for _, k in b.koty do if k.hp > 0 then k.tarcza = max(k.tarcza or 0, k.max * e.x * (b.mn.para or 1)) end end
end
function PARY.bum(b, a, c, e)
	local x = b:celBudynek(a)
	if not x or b:doBudynku(a, x) > 40 then return false end
	b:zdarz("paraBum", a.id, c.id, x.id, 0.5)
	b:pocisk(0.5, function()
		if x.hp <= 0 then return end
		b:bije(a, x, a.dmg / a.d.tempo * e.x * (b.mn.para or 1), true)
		b:bije(c, x, c.dmg / c.d.tempo * e.x * (b.mn.para or 1), true)
		if x.hp > 0 then x.ogl = max(x.ogl, if x.jak == "krol" then 0.3 else 0.9) end
		b:blisko(b.wrogowie, x.p, x.b, 14, function(w) w.ogl = 1; b:bije(a, w, a.dmg * 4) end)
	end)
	return true
end
function PARY.usypia(b, a, c, e)
	local n = 0
	for _, x in b.budynki do
		if x.hp > 0 and x.rzad <= b.rzad and b:doBudynku(a, x) < 46 and x.faza ~= "ssie" and x.faza ~= "wdech" then x.ogl = max(x.ogl, if x.jak == "krol" then 0.7 else e.x); n += 1 end
	end
	return n > 0
end
function B:krokPar(dt)
	local jest = {}
	for _, k in self.koty do
		if k.hp > 0 then
			local q = jest[k.kot]
			if not q or k.lvl > q.lvl then jest[k.kot] = k end
			k.paraM = nil
		end
	end
	local tempo, kryt, pm = 1, 0, self.mn.para or 1
	for i, p in D.pary do
		local a, c, s = jest[p.a], jest[p.b], self.pary[i]
		if a and c then
			local e = D.PARA[p.co]
			if not s then s = { t = 1.5 }; self.pary[i] = s; self:zdarz("para", i, a.id, c.id) end
			if p.co == "tempo" then tempo = 1 + (e.x - 1) * pm elseif p.co == "kryt" then kryt = e.x * pm
			elseif p.co == "rybki" then self.paraRybki = e.x * pm -- liczy się przy wygranej
			elseif p.co == "moc" then for _, k in self.koty do if k.kot == p.a or k.kot == p.b then k.paraM = 1 + (e.x - 1) * pm end end
			elseif e.co then
				s.t -= dt
				if s.t <= 0 then
					local ok = PARY[p.co](self, a, c, e)
					s.t = if ok == false then 0.5 else e.co
					if ok ~= false and p.co ~= "bum" then self:zdarz("paraMoc", i, a.id, c.id) end
				end
			end
		end
	end
	self.paraTempo, self.paraKryt = tempo, kryt
end

------------------------------------------------------------------ krok: potwory
function B:krokPotwora(w, dt)
	if w.ogl > 0 then w.ogl -= dt; w.stan = S.ogluszony; return end
	if w.ucieka and w.ucieka > self.t then
		w.stan = S.strach
		w.p = min(T.baza - 4, w.p + w.d.pred * 1.3 * dt)
		return
	end
	local cel, odl = nil, 16
	for _, k in self.koty do
		if k.hp > 0 and not k.d.lata and not k.banka then
			local o = sqrt((w.p - k.p) ^ 2 + (w.b - k.b) ^ 2)
			if o < odl then cel, odl = k, o end
		end
	end
	for _, h in self.bohaterowie do
		if h.jest and h.ko <= 0 then
			local o = sqrt((w.p - h.p) ^ 2 + (w.b - h.b) ^ 2)
			if o < odl then cel, odl = h, o end
		end
	end
	if cel and odl <= w.d.zasieg + 1 then
		w.stan = S.cios
		w.cd -= dt
		if w.cd <= 0 then
			w.cd = w.d.tempo
			w.ciosy = (w.ciosy + 1) % 4
			if cel.uid then self:raniBohatera(cel, w.sila) else self:raniKota(cel, w.sila, "lapa", w) end
		end
	else
		w.stan = S.bieg
		local x, y = (if cel then cel.p else w.p - 10) - w.p, (if cel then cel.b else w.b) - w.b
		local o = max(0.01, sqrt(x * x + y * y))
		w.p = max(8, w.p + x / o * w.d.pred * dt)
		w.b = min(T.bok, max(-T.bok, w.b + y / o * w.d.pred * dt))
	end
end
function B:wstawPotwora(co, p, bok)
	if #self.wrogowie >= 20 then return nil end -- więcej nie mieści migawka
	local d = D.potwory[co]
	local hp = d.hp * self.sk.hp
	local w = { id = self:nr(), co = co, d = d, r = d.r, p = p, b = bok, hp = hp, max = hp, sila = d.sila * self.sk.sila, cd = 0.4, stan = 0, ciosy = 0, ogl = 0 }
	table.insert(self.wrogowie, w)
	return w
end

------------------------------------------------------------------ krok: budynki
function B:celStrzalu(x)
	local naj, ocena = nil, math.huge
	for _, k in self.koty do
		if k.hp > 0 and not k.banka then
			local o = sqrt((x.p - k.p) ^ 2 + (x.b - k.b) ^ 2)
			if o < x.zasieg then
				-- czołg ściąga strzały na siebie, rycerz wszystkie
				if k.kot == "knight" then o -= 1000 elseif k.d.klasa == "tank" then o -= 18 end
				if o < ocena then naj, ocena = k, o end
			end
		end
	end
	for _, h in self.bohaterowie do
		if h.jest and h.ko <= 0 then
			local o = sqrt((x.p - h.p) ^ 2 + (x.b - h.b) ^ 2)
			if o < x.zasieg and o * 1.15 + 8 < ocena then naj, ocena = h, o * 1.15 + 8 end
		end
	end
	return naj
end
function B:obszar(p, bok, r, ile, rodzaj, od, dalej)
	self:blisko(self.koty, p, bok, r, function(k) self:raniKota(k, ile, rodzaj, od); if dalej then dalej(k) end end)
	for _, h in self.bohaterowie do
		if h.jest and h.ko <= 0 and (h.p - p) ^ 2 + (h.b - bok) ^ 2 < r * r then self:raniBohatera(h, ile) end
	end
end
local STRZAL = {}
STRZAL.butelka = function(b, x)
	local c = b:celStrzalu(x)
	if not c then return false end
	local lot = 0.12 + sqrt((x.p - c.p) ^ 2 + (x.b - c.b) ^ 2) / 85
	b:zdarz("strzal", x.id, "woda", c.p, c.b, lot, c.id or -c.uid)
	b:pocisk(lot, function()
		if c.uid then b:raniBohatera(c, x.sila) elseif c.hp > 0 then
			b:raniKota(c, x.sila, "woda", x)
			if not b:oslona(c) then b:pchnij(c, -3.2, 0) end
		end
	end)
	return true
end
STRZAL.toster = function(b, x)
	local c = b:celStrzalu(x)
	if not c then return false end
	for i = 1, (if x.jak == "blizniak" or x.mini then 2 else 1) do
		local p, bok = c.p + b.los() * 6 - 3, c.b + b.los() * 8 - 4
		b:zdarz("strzal", x.id, if x.typ == "pralka" then "skarpeta" elseif x.typ == "krasnal" then "grzyb" elseif x.typ == "pigularka" then "pigula" else "tost", p, bok, 0.95 + i * 0.12)
		b:pocisk(0.95 + i * 0.12, function() b:obszar(p, bok, 7, x.sila, "tost", x) end)
	end
	return true
end
STRZAL.blizniak = STRZAL.toster
STRZAL.laser = function(b, x)
	local c = b:celStrzalu(x)
	if not c then return false end
	if x.mini and b.kropka then return false end
	local bok = if c.b > 0 then -T.bok + 2 else T.bok - 2
	b.kropka = { p = max(4, c.p - 12), b = bok, t = 2.2 }
	b:zdarz("strzal", x.id, "kropka", b.kropka.p, bok, 2.2)
	local n = 0
	table.sort(b.koty, function(q, w) return q.p > w.p end)
	for _, k in b.koty do
		if n < 4 and k.kot ~= "bucket" and k.hp > 0 and abs(k.p - x.p) < x.zasieg and b.szalT <= 0 then
			k.kropkaT = 2.2
			n += 1
		end
	end
	b:obszar(c.p, c.b, 4, x.sila, "para", x)
	return true
end
STRZAL.ogorek = function(b, x)
	local c = b:celStrzalu(x)
	if not c then return false end
	local p, bok = c.p, c.b
	b:zdarz("strzal", x.id, if x.typ == "dyniarka" then "dynia" elseif x.typ == "termometr" then "termometr" else "ogorek", p, bok, 0.9)
	b:pocisk(0.9, function()
		b:obszar(p, bok, 9, x.sila, "ogorek", x, function(k) if k.kot ~= "loaf" and b.szalT <= 0 then k.strach = 1.5 end end)
	end)
	return true
end
STRZAL.wiatrak = function(b, x)
	local jest = false
	b:blisko(b.koty, x.p, x.b, x.zasieg, function() jest = true end)
	if not jest then return false end
	b:zdarz("strzal", x.id, "wiatr", x.p, x.b, 1.4)
	for i = 1, 7 do
		b:pocisk(0.45 + i * 0.13, function()
			if x.hp <= 0 then return end
			for _, k in b.koty do
				if k.hp > 0 and not k.banka and k.p < x.p + 4 and x.p - k.p < x.zasieg and not b:oslona(k) then
					b:pchnij(k, -2.7, 0)
					if x.typ == "suszarka" then b:raniKota(k, x.sila * 0.35, "para", x) end
				end
			end
		end)
	end
	return true
end
STRZAL.czajnik = function(b, x)
	local jest = false
	b:blisko(b.koty, x.p, x.b, x.zasieg, function() jest = true end)
	for _, h in b.bohaterowie do if h.jest and h.ko <= 0 and (h.p - x.p) ^ 2 + (h.b - x.b) ^ 2 < x.zasieg ^ 2 then jest = true end end
	if not jest then return false end
	b:zdarz("strzal", x.id, if x.typ == "prysznic" then "deszcz" else "para", x.p, x.b, 1.6)
	for i = 1, 4 do
		b:pocisk(0.5 + i * 0.27, function() if x.hp > 0 then b:obszar(x.p - 4, x.b, x.zasieg - 3, x.sila, "para", x) end end)
	end
	return true
end
-- maszyna do baniek: do trzech kotów naraz; ciężkie przebijają bańkę samym ciężarem, kaktus kolcami
-- (maszyna do kołnierzy robi to samo kołnierzem)
STRZAL.banki = function(b, x)
	local co = if x.typ == "stozkarka" then "stozek" else "banka"
	local l = {}
	for _, k in b.koty do
		if k.hp > 0 and not k.banka and not k.lotT and x.p - k.p < x.zasieg and x.p - k.p > -8 then table.insert(l, k) end
	end
	if #l == 0 or b.szalT > 0 then
		local c = b:celStrzalu(x)
		if not c or not c.uid then return false end
		b:zdarz("strzal", x.id, co, c.p, c.b, 0.7, -c.uid)
		b:pocisk(0.7, function() b:raniBohatera(c, x.sila) end)
		return true
	end
	for i = 1, min(3, #l) do
		local k = table.remove(l, floor(b.los() * #l) + 1)
		local lot = 0.45 + i * 0.16 + abs(x.p - k.p) / 75
		b:zdarz("strzal", x.id, co, k.p, k.b, lot, k.id)
		b:pocisk(lot, function()
			if k.hp <= 0 or k.banka then return end
			if k.d.ciezki or k.kot == "cactus" then b:zdarz("pekla", k.id); b:raniKota(k, x.sila, "woda", x) else b:wBanke(k, 3.2) end
		end)
	end
	return true
end
STRZAL.stozkarka = STRZAL.banki
-- rolka papieru: toczy się przez cały tor jak kula do kręgli
STRZAL.rolka = function(b, x)
	local c = b:celStrzalu(x)
	if not c then return false end
	local droga, czas = min(x.p - 2, 64), 1.7
	local bok, byly = min(T.bok - 3, max(3 - T.bok, c.b)), {}
	b:zdarz("strzal", x.id, "rolka", x.p - droga, bok, czas)
	for i = 1, 16 do
		b:pocisk(0.3 + (czas - 0.3) * i / 16, function()
			b:obszar(x.p - 4 - (droga - 4) * i / 16, bok, 5.4, 0, "rolka", x, function(k)
				if byly[k] then return end
				byly[k] = true
				b:raniKota(k, x.sila, "rolka", x)
				if not k.d.lata and b.szalT <= 0 then k.ogl = max(k.ogl, if k.d.ciezki then 0.35 else 1.1) end
			end)
			for _, h in b.bohaterowie do
				if h.jest and not byly[h] and (h.p - (x.p - 4 - (droga - 4) * i / 16)) ^ 2 + (h.b - bok) ^ 2 < 30 then byly[h] = true; b:raniBohatera(h, x.sila) end
			end
		end)
	end
	return true
end
-- pasta do zębów: kleks zostaje na podłodze i kotom kleją się łapy
STRZAL.pasta = function(b, x)
	local c = b:celStrzalu(x)
	if not c then return false end
	local p, bok = min(x.p - 8, c.p + 3), c.b
	b:zdarz("strzal", x.id, "pasta", p, bok, 0.85)
	b:pocisk(0.85, function()
		b:obszar(p, bok, 8, x.sila, "pasta", x)
		table.insert(b.kaluze, { p = p, b = bok, r = 8.5, t = 4.2 })
	end)
	return true
end
-- Król: pluje kurzem (Król Sedes kaczkami), co jakiś czas wciąga wszystko przed sobą, a potem kaszle i wtedy boli go podwójnie
STRZAL.krol = function(b, x)
	local c = b:celStrzalu(x)
	if not c then return false end
	for i = -1, 1 do
		local p, bok = c.p + b.los() * 6 - 3, min(T.bok, max(-T.bok, c.b + i * 9))
		b:zdarz("strzal", x.id, D.BOSS[x.typ].pocisk, p, bok, 0.8)
		b:pocisk(0.8, function() b:obszar(p, bok, 5.5, x.sila, "kurz", x) end)
	end
	return true
end
-- powódź po zapchaniu: fala idzie przez tor i niesie koty z powrotem; parasol chroni
function B:powodz(x)
	self:zdarz("powodz", x.id, 1.7)
	local byly = {}
	for i = 1, 17 do
		self:pocisk(i * 0.1, function()
			local front = x.p - 6 - i * 6
			for _, k in self.koty do
				if k.hp > 0 and not byly[k] and not k.banka and not k.d.lata and k.p > front - 2 and k.p < front + 10 then
					byly[k] = true
					if self.szalT <= 0 and k.kot ~= "snorkel" and not self:oslona(k) then k.niesie = 0.75 end
				end
			end
		end)
	end
end
-- gdzie jest największy tłok przed bossem: tam celują jego wielkie ataki
function B:tlum(x, zasieg)
	local naj, ile = nil, 0
	for _, k in self.koty do
		if k.hp > 0 and x.p - k.p < zasieg then
			local n = 0
			for _, o in self.koty do if abs(o.p - k.p) < 9 and abs(o.b - k.b) < 9 then n += 1 + o.lvl end end
			if n > ile then naj, ile = k, n end
		end
	end
	if naj then return naj.p, naj.b end
	for _, h in self.bohaterowie do if h.jest and h.ko <= 0 and x.p - h.p < zasieg then return h.p, h.b end end
	return x.p - 26, x.b
end
-- wielkie ataki nowych bossów. Każdy zwraca, ile sekund trwa; potem boss jest wykończony i dostaje podwójnie
local ATAK = {}
-- mikrofala: DING! trzy wybuchy popcornu tam, gdzie jest najwięcej kotów
function ATAK.ding(b, x)
	for i = 0, 2 do
		b:pocisk(0.15 + i * 0.7, function()
			if x.hp <= 0 then return end
			local p, bok = b:tlum(x, 80)
			b:zdarz("strzal", x.id, "popcorn", p, bok, 0.75, 0, 2.2)
			b:pocisk(0.75, function() b:obszar(p, bok, 10, x.sila * 1.5, "popcorn", x) end)
			for _ = 1, 3 do
				local p2, b2 = min(x.p - 10, p + b.los() * 44 - 22), b.los() * 24 - 12
				b:zdarz("strzal", x.id, "popcorn", p2, b2, 0.85)
				b:pocisk(0.85, function() b:obszar(p2, b2, 5, x.sila * 0.6, "popcorn", x) end)
			end
		end)
	end
	return 2.6
end
-- lodówka: fala mrozu zamyka koty w lodzie; lód rozbija własny kot gracza, ZOOMIES albo strzał
function ATAK.mroz(b, x)
	b:zdarz("mroz", x.id, 1.5)
	local byly = {}
	for i = 1, 15 do
		b:pocisk(0.1 + i * 0.1, function()
			if x.hp <= 0 then return end
			local front = x.p - 6 - i * 5.2
			for _, k in b.koty do
				if k.hp > 0 and not byly[k] and k.p > front - 3 and k.p < front + 9 then
					byly[k] = true
					if k.d.klasa ~= "tank" then b:wBanke(k, 3.4) end
				end
			end
		end)
	end
	return 2.2
end
-- kosiarka: szarża środkiem toru tam i z powrotem; pozycję liczy krokKrola, klient ten sam wzór
function ATAK.szarza(b, x)
	x.szarza, x.byly = { t = 0, czas = 2.6, b = 0 }, {}
	return 2.6
end
function B.szarzaP(u: number): number return 60 * sin(math.pi * min(1, max(0, u))) end
-- pies: trzy szczeknięcia, od każdego koty uciekają; czołgi się nie boją
function ATAK.szczek(b, x)
	for i = 0, 2 do
		b:pocisk(0.2 + i * 0.7, function()
			if x.hp <= 0 then return end
			b:zdarz("szczek", x.id)
			for _, k in b.koty do
				if k.hp > 0 and not k.banka and x.p - k.p < 78 and b.szalT <= 0 then
					b:raniKota(k, x.sila * 0.45, "szczek")
					if k.d.klasa ~= "tank" and k.hp > 0 then k.strach = max(k.strach, 0.75) end
				end
			end
		end)
	end
	return 2.4
end
-- transporter: wciąga koty do środka; kto dobrze przyłoży w czasie zadyszki, ten je uwalnia
function ATAK.lapie(b, x)
	x.zlapane = {}
	return 2.6
end
-- ręka weterynarza: trzy klapsy, najpierw cień na podłodze
function ATAK.klaps(b, x)
	for i = 0, 2 do
		b:pocisk(0.05 + i * 0.85, function()
			if x.hp <= 0 then return end
			local p, bok = b:tlum(x, 80)
			b:zdarz("klaps", x.id, p, bok, 0.8)
			b:pocisk(0.8, function()
				b:obszar(p, bok, 11, x.sila * 1.8, "klaps", x, function(k) if b.szalT <= 0 then k.ogl = max(k.ogl, if k.d.ciezki then 0.4 else 1.2) end end)
				b:zbij(p, bok, 11)
			end)
		end)
	end
	return 2.9
end
function B:uwolnij(x)
	local l, idy = x.zlapane or {}, {}
	x.zlapane, x.prog = nil, nil
	for i, k in l do
		k.p, k.b, k.hp, k.ogl, k.stan = max(self.start, x.p - 18 - i * 2), (i % 5 - 2) * 5, max(k.hp, k.max * 0.5), 0, S.bieg
		table.insert(self.koty, k)
		table.insert(idy, k.id)
	end
	if #idy > 0 then self:zdarz("uwolnione", x.id, idy); self:seriaPlus(#idy * 2) end
end
function B:krokKrola(x, dt)
	local tron, boss = x.typ == "tron", D.BOSS[x.typ]
	x.ft -= dt
	if x.zlapane and x.prog and x.hp <= x.prog then self:uwolnij(x) end
	if not x.faza then
		if not x.start then x.start = true; x.ft = 7 end
		if x.ft <= 0 and self.rzad >= x.rzad then
			x.faza, x.ft = "wdech", 1.6
			self:zdarz("krol", "wdech", 1.6)
		end
	elseif x.faza == "wdech" and x.ft <= 0 then
		local a = ATAK[boss.atak]
		x.faza, x.ft = "ssie", if a then a(self, x) else 2.6
		self:zdarz("krol", "ssie", x.ft)
	elseif x.faza == "ssie" then
		if x.szarza then
			local q = x.szarza
			q.t += dt
			x.p = x.p0 - B.szarzaP(q.t / q.czas)
			for _, k in self.koty do
				if k.hp > 0 and not x.byly[k] and not k.d.lata and abs(k.b - x.b) < 10 and abs(k.p - x.p) < 13 then
					x.byly[k] = true
					self:raniKota(k, x.sila * 2, "kosa", x)
					if self.szalT <= 0 then self:pchnij(k, -6, if k.b >= x.b then 9 else -9); k.ogl = max(k.ogl, 0.5) end
				end
			end
			for _, h in self.bohaterowie do
				if h.jest and h.ko <= 0 and not x.byly[h] and abs(h.b - x.b) < 9 and abs(h.p - x.p) < 12 then x.byly[h] = true; self:raniBohatera(h, x.sila * 1.5) end
			end
			self:zbij(x.p - 8, x.b, 11)
		elseif boss.atak == "ssie" or x.zlapane then
			for i = #self.koty, 1, -1 do
				local k = self.koty[i]
				if k.hp > 0 and not k.banka and x.p - k.p < 70 and self.szalT <= 0 then
					k.stan = S.wciagany
					k.p += (if k.d.ciezki or k.lvl > 0 then 3 else 21) * dt
					k.b += (x.b - k.b) * 0.9 * dt
					-- wir Króla Sedesa: koty krążą, zanim wpadną
					if tron and not k.d.ciezki then k.b = min(T.bok, max(-T.bok, k.b + cos(self.t * 6 + k.id) * 34 * dt)) end
					if x.p - k.p < x.r + 1.5 and not k.d.ciezki and k.lvl == 0 then
						self:zdarz("polkniety", k.id)
						if x.zlapane then
							table.insert(x.zlapane, k)
							table.remove(self.koty, i)
						else
							k.hp = 0
							self.polegle += 1
						end
					end
				end
			end
		end
		if x.ft <= 0 then
			x.faza, x.ft = "kaszel", 3.6
			if x.szarza then x.szarza, x.p = nil, x.p0 end
			if x.zlapane then x.prog = x.hp - x.max * 0.04 end
			self:zdarz("krol", "kaszel", 3.6)
		end
	elseif x.faza == "kaszel" and x.ft <= 0 then
		x.faza, x.ft = nil, 8
		if x.zlapane then self.polegle += #x.zlapane; x.zlapane, x.prog = nil, nil end
		self:zdarz("krol", "wraca", 8)
		for i = 1, 3 do self:wstawPotwora(boss.wola, x.p - 12, (i - 2) * 8) end
		if tron then self:powodz(x) end
	end
end
-- cechy mini-bossa, naprawa, ogień i zmiana słabości
function B:krokCech(x, dt)
	if x.slT then
		x.slT -= dt
		if x.slT <= 0 and x.rzad <= self.rzad then self:zmienSlabosc(x) end
	end
	if x.ogien and x.ogien > 0 then
		x.ogien -= dt
		if x.ogienK then self:bije(x.ogienK, x, x.ogienK.dmg * 1.4 * dt) end
		if x.hp <= 0 then return end
	end
	if x.jad and x.jad > 0 then
		x.jad -= dt
		if x.jadK then self:bije(x.jadK, x, x.jadK.dmg * 1.8 * dt) end
		if x.hp <= 0 then return end
	end
	local c = x.cecha
	if not c or x.rzad > self.rzad then return end
	if c == "medyk" then
		x.bezNaprawy = max(0, (x.bezNaprawy or 0) - dt)
		if x.bezNaprawy <= 0 and x.hp < x.max then
			local q = min(x.max - x.hp, x.max * 0.02 * dt)
			x.hp += q
			self.zadane -= q
		end
	elseif c == "matka" then
		x.matkaT -= dt
		if x.matkaT <= 0 and #self.wrogowie < 14 then
			x.matkaT = 6.5
			local co = if self.opis.potwory[1] then self.opis.potwory[1].co else "kurz"
			for i = 1, 3 do self:wstawPotwora(co, x.p - 9, (i - 2) * 6) end
			self:zdarz("rodzi", x.id)
		end
	elseif c == "zly" and not x.wkurzony and x.hp < x.max * 0.5 then
		x.wkurzony = true
		x.co *= 0.5
		x.sila *= 1.25
		self:zdarz("zly", x.id)
	end
end

------------------------------------------------------------------ krok całej bitwy
function B:krok(dt)
	if self.koniec then return end
	self.t += dt
	self.energia = min(D.ENERGIA.max, self.energia + self.regen * dt)
	self.szal = min(100, self.szal + (0.6 + (self.mn.szalT or 0)) * dt)
	if self.szalT > 0 then self.szalT = max(0, self.szalT - dt) end
	if self.seriaT > 0 then self.seriaT = max(0, self.seriaT - dt); if self.seriaT <= 0 then self.seria = 0 end end
	if self.stop > 0 then self.stop = max(0, self.stop - dt) end
	if self.celT > 0 then self.celT -= dt; if self.celT <= 0 then self.cel = nil end end
	if self.kropka then
		self.kropka.t -= dt
		self.kropka.b += (if self.kropka.b > 0 then -1 else 1) * 0
		if self.kropka.t <= 0 then self.kropka = nil end
	end
	for i = #self.kaluze, 1, -1 do
		local q = self.kaluze[i]
		q.t -= dt
		if q.t <= 0 then table.remove(self.kaluze, i) end
	end
	-- pociski w drodze
	for i = #self.pociski, 1, -1 do
		local q = self.pociski[i]
		q.t -= dt
		if q.t <= 0 then
			table.remove(self.pociski, i)
			q.fn()
			if self.koniec then return end
		end
	end
	-- fale potworów wychodzą zza ostatniego żywego rzędu
	for _, f in self.fala do
		f.t -= dt
		if f.t <= 0 and #self.wrogowie < 14 then
			f.t = f.odstep
			local p = min(T.baza - 8, self.rzedyP[min(self.rzad, self.ostatni)] + 10)
			for i = 1, f.ile do self:wstawPotwora(f.co, p + self.los() * 6, (i - (f.ile + 1) / 2) * 5 + self.los() * 2) end
		end
	end
	-- budynki
	if self.stop <= 0 then
		for _, x in self.budynki do
			if x.hp > 0 and x.rzad <= self.rzad + 1 then
				local strzal = STRZAL[x.typ] or STRZAL[x.jak]
				if x.jak == "krol" then self:krokKrola(x, dt) end
				self:krokCech(x, dt)
				if self.koniec then return end
				if x.hp <= 0 then continue end
				if x.ser and x.ser > 0 then x.ser -= dt end
				if x.sen and x.sen > 0 then x.sen -= dt
				elseif x.bandaz and x.bandaz > 0 then x.bandaz -= dt
				elseif x.ogl > 0 then x.ogl -= dt
				elseif strzal and x.faza ~= "wdech" and x.faza ~= "ssie" and x.faza ~= "kaszel" then
					x.cd -= dt * (if x.ser and x.ser > 0 then 0.5 else 1)
					if x.cd <= 0 then x.cd = if strzal(self, x) then x.co else 0.3 end
				end
			end
			if self.koniec then return end
		end
	end
	for _, w in self.wrogowie do if w.hp > 0 then self:krokPotwora(w, dt) end end
	self:krokAury()
	self:krokPar(dt)
	for _, k in self.koty do
		if k.hp > 0 and k.stan ~= S.wciagany then self:krokKota(k, dt, 1) end
		if k.stan == S.wciagany then k.stan = S.bieg end
		if self.koniec then return end
	end
	-- graty pękają pod łapami biegnących kotów
	if self.gratow > 0 then
		for _, k in self.koty do
			if k.hp > 0 and (k.stan == S.bieg or k.stan == S.cios) and not k.d.lata then self:zbij(k.p, k.b, 2.6 + 1.2 * (k.d.skala or 1)) end
		end
		for _, h in self.bohaterowie do if h.jest and h.ko <= 0 then self:zbij(h.p, h.b, 3.6) end end
	end
	if self.pekly then self:zdarz("graty", self.pekly); self.pekly = nil end
	-- koty nie stoją jeden w drugim
	local n = #self.koty
	for i = 1, n do
		local a = self.koty[i]
		for j = i + 1, n do
			local c = self.koty[j]
			local x, y = a.p - c.p, a.b - c.b
			if x < 2.6 and x > -2.6 and y < 2.6 and y > -2.6 then
				local o = sqrt(x * x + y * y)
				if o < 2.6 then
					local f = if o < 0.05 then 0.5 else (2.6 - o) * 0.28 / o
					if o < 0.05 then y = if i % 2 == 0 then 1 else -1 end
					a.p += x * f; a.b += y * f
					c.p -= x * f; c.b -= y * f
				end
			end
		end
		a.b = min(T.bok, max(-T.bok, a.b))
		a.p = min(T.baza + 10, max(0, a.p))
	end
	for _, h in self.bohaterowie do
		if h.ko > 0 then
			h.ko -= dt
			if h.ko <= 0 then h.hp = h.max; self:zdarz("wstal", h.uid) end
		elseif h.hp < h.max and self.t - (h.bol or 0) > 3 then
			h.hp = min(h.max, h.hp + h.max * 0.12 * dt)
		end
	end
	-- sprzątanie poległych
	for i = #self.koty, 1, -1 do if self.koty[i].hp <= 0 then table.remove(self.koty, i) end end
	for i = #self.wrogowie, 1, -1 do if self.wrogowie[i].hp <= 0 then table.remove(self.wrogowie, i) end end
	if self.t >= self.czas and not self.koniec then
		self.koniec = "przegrana"
		self:zdarz("koniec", false)
	end
end
-- ile bazy już padło (0..1)
function B:postep()
	return self.zadane / self.razemHp
end

return B
